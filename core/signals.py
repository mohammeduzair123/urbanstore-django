
from django.contrib import messages
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from allauth.account.signals import user_signed_up


@receiver(user_signed_up)
def welcome_new_customer(request, user, **kwargs):
    request.session["urban_store_just_registered"] = True

    messages.success(
        request,
        "Welcome to the movement! Your Urban Store journey starts now."
    )


@receiver(user_logged_in)
def welcome_returning_customer(sender, request, user, **kwargs):

    # Avoid displaying two welcome messages during registration.
    if request.session.pop("urban_store_just_registered", False):
        return

    messages.success(
        request,
        f"Welcome back, {user.first_name or user.username}! "
        "Your next favourite look is waiting for you."
    )
