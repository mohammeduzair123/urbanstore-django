
from django.urls import path

from .views import (
    HomeView,
    ItemDetailView,
    add_to_cart,
    remove_from_cart,
    cart,
    update_cart_quantity,
    checkout,
    order_confirmation,
    my_orders,
)

app_name = "core"

urlpatterns = [
    # Home and products
    path("", HomeView.as_view(), name="home"),
    path(
        "product/<slug:slug>/",
        ItemDetailView.as_view(),
        name="product"
    ),

    # Shopping cart
    path("cart/", cart, name="cart"),
    path(
        "add-to-cart/<slug:slug>/",
        add_to_cart,
        name="add-to-cart"
    ),
    path(
        "remove-from-cart/<slug:slug>/",
        remove_from_cart,
        name="remove-from-cart"
    ),
    path(
        "cart/quantity/<slug:slug>/<str:action>/",
        update_cart_quantity,
        name="update-cart-quantity"
    ),

    # Checkout and orders
    path("checkout/", checkout, name="checkout"),
    path(
        "order-confirmation/<str:ref_code>/",
        order_confirmation,
        name="order-confirmation"
    ),
    path("my-orders/", my_orders, name="my-orders"),
]
