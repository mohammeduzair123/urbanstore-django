
from django.contrib import admin

from .models import BillingAddress, Coupon, Item, Order, OrderItem, Payment


def make_being_delivered(modeladmin, request, queryset):
    queryset.update(being_delivered=True)


make_being_delivered.short_description = "Update orders to being delivered"


def make_received(modeladmin, request, queryset):
    queryset.update(being_delivered=False, received=True)


make_received.short_description = "Update orders to received"


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["title", "price", "discount_price", "category", "label"]
    list_filter = ["category", "label"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "user", "ordered", "being_delivered", "received",
        "billing_address", "payment", "coupon"
    ]
    list_display_links = ["user", "billing_address", "payment", "coupon"]
    list_filter = ["ordered", "being_delivered", "received"]
    search_fields = ["user__username", "ref_code"]
    actions = [make_being_delivered, make_received]


@admin.register(BillingAddress)
class BillingAddressAdmin(admin.ModelAdmin):
    list_display = [
        "user", "street_address", "apartment_address", "country", "zip"
    ]
    list_filter = ["country"]
    search_fields = ["user__username", "street_address", "zip"]


admin.site.register(OrderItem)
admin.site.register(Payment)
admin.site.register(Coupon)
