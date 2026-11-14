from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.generic import DetailView, ListView
import uuid
from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from .models import (
    CATEGORY_CHOICES,
    Item,
    Order,
    OrderItem,
    BillingAddress,
)
from django.views.decorators.http import require_POST

class HomeView(ListView):
    """Shop listing with optional category and search filters."""

    model = Item
    paginate_by = 8
    template_name = "home.html"
    context_object_name = "items"
    ordering = ["-id"]

    def get_queryset(self):
        queryset = super().get_queryset()

        category = self.request.GET.get("category", "")
        query = self.request.GET.get("q", "").strip()

        if category in dict(CATEGORY_CHOICES):
            queryset = queryset.filter(category=category)

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        category = self.request.GET.get("category", "")

        if category not in dict(CATEGORY_CHOICES):
            category = ""

        query = self.request.GET.get("q", "").strip()

        # Preserve filters while navigating pagination.
        params = self.request.GET.copy()
        params.pop("page", None)

        # Show featured products only on the unfiltered first page.
        show_featured = (
            not category
            and not query
            and context["page_obj"].number == 1
        )

        context.update(
            categories=CATEGORY_CHOICES,
            active_category=category,
            query=query,
            querystring=params.urlencode(),
            featured_items=(
                Item.objects.exclude(
                    discount_price__isnull=True
                ).order_by("-id")[:3]
                if show_featured
                else []
            ),
        )

        return context


class ItemDetailView(DetailView):
    model = Item
    template_name = "product.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["related_items"] = Item.objects.filter(
            category=self.object.category
        ).exclude(
            pk=self.object.pk
        )[:4]

        return context

@login_required
@require_POST
def add_to_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)

    order, created = Order.objects.get_or_create(
        user=request.user,
        ordered=False,
        defaults={"ordered_date": timezone.now()}
    )

    order_item, item_created = OrderItem.objects.get_or_create(
        user=request.user,
        item=item,
        ordered=False
    )

    if order.items.filter(item=item).exists():
        order_item.quantity += 1
        order_item.save()
        message = "Product quantity updated."
    else:
        order.items.add(order_item)
        message = "Product added to cart."

    # Calculate total cart quantity
    cart_count = sum(
        cart_item.quantity
        for cart_item in order.items.all()
    )

    # AJAX request: return JSON without redirecting
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "message": message,
            "cart_count": cart_count,
        })

    messages.success(request, message)
    return redirect("core:product", slug=slug)

@login_required
@require_POST
def remove_from_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)

    order = Order.objects.filter(
        user=request.user,
        ordered=False
    ).first()

    if not order:
        return JsonResponse({
            "success": False,
            "message": "Your cart is empty."
        }, status=400) if request.headers.get(
            "X-Requested-With"
        ) == "XMLHttpRequest" else redirect("core:cart")

    order_item = order.items.filter(item=item).first()

    if not order_item:
        return JsonResponse({
            "success": False,
            "message": "Product was not found in your cart."
        }, status=404) if request.headers.get(
            "X-Requested-With"
        ) == "XMLHttpRequest" else redirect("core:cart")

    order.items.remove(order_item)
    order_item.delete()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        cart_items = order.items.all()

        cart_count = sum(
            cart_item.quantity for cart_item in cart_items
        )

        return JsonResponse({
            "success": True,
            "message": "Product removed from your cart.",
            "item_removed": True,
            "cart_empty": not cart_items.exists(),
            "cart_count": cart_count,
            "product_count": cart_items.count(),
            "subtotal": f"{order.get_total():.2f}",
        })

    messages.success(request, "Product removed from your cart.")
    return redirect("core:cart")


@login_required
@require_POST
def update_cart_quantity(request, slug, action):
    item = get_object_or_404(Item, slug=slug)

    is_ajax = (
        request.headers.get("X-Requested-With")
        == "XMLHttpRequest"
    )

    if action not in ["increase", "decrease"]:
        if is_ajax:
            return JsonResponse({
                "success": False,
                "message": "Invalid quantity action."
            }, status=400)

        messages.error(request, "Invalid quantity action.")
        return redirect("core:cart")

    order = Order.objects.filter(
        user=request.user,
        ordered=False
    ).first()

    if not order:
        if is_ajax:
            return JsonResponse({
                "success": False,
                "message": "Your cart is empty."
            }, status=400)

        messages.warning(request, "Your cart is empty.")
        return redirect("core:cart")

    order_item = order.items.filter(item=item).first()

    if not order_item:
        if is_ajax:
            return JsonResponse({
                "success": False,
                "message": "Product was not found in your cart."
            }, status=404)

        messages.warning(
            request,
            "Product was not found in your cart."
        )
        return redirect("core:cart")

    item_removed = False

    if action == "increase":
        order_item.quantity += 1
        order_item.save(update_fields=["quantity"])
        message = "Product quantity increased."

    else:
        if order_item.quantity > 1:
            order_item.quantity -= 1
            order_item.save(update_fields=["quantity"])
            message = "Product quantity decreased."
        else:
            order.items.remove(order_item)
            order_item.delete()
            item_removed = True
            message = "Product removed from your cart."

    if is_ajax:
        cart_items = order.items.all()

        cart_count = sum(
            cart_item.quantity for cart_item in cart_items
        )

        response_data = {
            "success": True,
            "message": message,
            "item_removed": item_removed,
            "cart_empty": not cart_items.exists(),
            "cart_count": cart_count,
            "product_count": cart_items.count(),
            "subtotal": f"{order.get_total():.2f}",
        }

        if not item_removed:
            response_data.update({
                "quantity": order_item.quantity,
                "item_total": (
                    f"{order_item.get_final_price():.2f}"
                ),
            })

        return JsonResponse(response_data)

    messages.success(request, message)
    return redirect("core:cart")


@login_required
def cart(request):
    order = Order.objects.filter(
        user=request.user,
        ordered=False
    ).first()

    order_items = (
        order.items.select_related("item").all()
        if order else []
    )

    cart_count = sum(
        order_item.quantity for order_item in order_items
    )

    return render(
        request,
        "cart.html",
        {
            "order": order,
            "order_items": order_items,
            "cart_count": cart_count,
        }
    )


@login_required
def checkout(request):
    order = Order.objects.filter(
        user=request.user,
        ordered=False
    ).prefetch_related("items__item").first()

    if not order or not order.items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect("core:cart")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone_number = request.POST.get("phone_number", "").strip()
        street_address = request.POST.get("street_address", "").strip()
        apartment_address = request.POST.get("apartment_address", "").strip()
        city = request.POST.get("city", "").strip()
        country = request.POST.get("country", "").strip().upper()
        zip_code = request.POST.get("zip", "").strip()

        if not all([
            full_name, phone_number, street_address,
            city, country, zip_code
        ]):
            messages.error(request, "Please complete all required fields.")
            return render(request, "checkout.html", {"order": order})

        address = BillingAddress.objects.create(
            user=request.user,
            full_name=full_name,
            phone_number=phone_number,
            street_address=street_address,
            apartment_address=apartment_address,
            city=city,
            country=country,
            zip=zip_code,
        )

        order.billing_address = address
        order.ordered = True
        order.ordered_date = timezone.now()
        order.ref_code = uuid.uuid4().hex[:10].upper()
        order.save()

        order.items.update(ordered=True)
        recipient_email = (request.user.email or "").strip()

        if recipient_email:
            items_text = "\n".join(
                f"- {order_item.item.title} x {order_item.quantity}: "
                f"${order_item.get_final_price():.2f}"
                for order_item in order.items.select_related("item").all()
            )

            email_body = f"""Hello {address.full_name},

Thank you for your order from Urban Store.

Order reference: {order.ref_code}
Order date: {order.ordered_date:%Y-%m-%d %H:%M}

Items:
{items_text}

Total: ${order.get_total():.2f}
Payment method: Cash on Delivery

We have received your order.
"""

            try:
                send_mail(
                    subject=f"Urban Store order receipt — {order.ref_code}",
                    message=email_body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient_email],
                    fail_silently=False,
                )
                messages.success(
                    request,
                    f"Your receipt was sent to {recipient_email}."
                )
            except Exception as error:
                print(f"Order receipt email failed: {error}")
                messages.warning(
                    request,
                    "Your order was placed, but the receipt email "
                    "could not be sent. Check the VS Code terminal."
                )
        else:
            messages.warning(
                request,
                "Your order was placed, but your account has no email address."
            )
        return redirect(
            "core:order-confirmation",
            ref_code=order.ref_code
        )

    return render(request, "checkout.html", {"order": order})


@login_required
def order_confirmation(request, ref_code):
    order = get_object_or_404(
        Order,
        user=request.user,
        ref_code=ref_code,
        ordered=True
    )

    return render(
        request,
        "order_confirmation.html",
        {"order": order}
    )


@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user,
        ordered=True
    ).order_by("-ordered_date")

    return render(
        request,
        "my_orders.html",
        {"orders": orders}
    )

