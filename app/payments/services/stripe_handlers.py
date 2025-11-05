import stripe
from app.payments.models import (
    StripeCustomer,
    StripeProduct,
    StripePrice,
    StripeSubscription,
)

from django.utils import timezone


def handle_checkout_completed(data):
    """
    When a checkout session is completed, create/update the customer and subscription.
    """
    customer_id = data.get("customer")
    subscription_id = data.get("subscription")
    email = data.get("customer_details", {}).get("email")

    if not customer_id or not email:
        return

    # Create or update StripeCustomer
    customer, _ = StripeCustomer.objects.get_or_create(
        stripe_id=customer_id,
        defaults={"email": email},
    )

    # If this checkout is linked to a user in your app, you can attach it manually later
    # e.g., via metadata in your Checkout Session

    # Get subscription from Stripe
    if subscription_id:
        subscription = stripe.Subscription.retrieve(subscription_id)
        _update_or_create_subscription(customer, subscription)


def handle_subscription_updated(data):
    """
    When an existing subscription changes (renewal, plan change, etc.)
    """
    customer_id = data.get("customer")
    if not customer_id:
        return

    try:
        customer = StripeCustomer.objects.get(stripe_id=customer_id)
    except StripeCustomer.DoesNotExist:
        return

    _update_or_create_subscription(customer, data)


def handle_subscription_deleted(data):
    """
    When a subscription is canceled.
    """
    stripe_id = data.get("id")
    try:
        sub = StripeSubscription.objects.get(stripe_id=stripe_id)
        sub.status = "canceled"
        sub.cancel_at_period_end = True
        sub.save()
    except StripeSubscription.DoesNotExist:
        pass


def _update_or_create_subscription(customer, subscription_data):
    """
    Helper for creating or updating a StripeSubscription instance.
    """
    stripe_id = subscription_data["id"]
    status = subscription_data["status"]
    current_period_end = timezone.datetime.fromtimestamp(
        subscription_data["current_period_end"], tz=timezone.utc
    )
    cancel_at_period_end = subscription_data.get("cancel_at_period_end", False)

    # Get product and price from Stripe
    items = subscription_data.get("items", {}).get("data", [])
    if items:
        price_info = items[0]["price"]
        product_info = price_info["product"]

        product, _ = StripeProduct.objects.get_or_create(
            stripe_id=product_info if isinstance(product_info, str) else product_info["id"],
            defaults={
                "name": getattr(product_info, "name", "Unnamed Product"),
                "active": True,
            },
        )

        price, _ = StripePrice.objects.get_or_create(
            stripe_id=price_info["id"],
            defaults={
                "product": product,
                "unit_amount": price_info.get("unit_amount", 0) / 100,
                "currency": price_info.get("currency", "usd"),
                "interval": price_info.get("recurring", {}).get("interval"),
                "active": True,
            },
        )
    else:
        price = None

    StripeSubscription.objects.update_or_create(
        stripe_id=stripe_id,
        defaults={
            "customer": customer,
            "price": price,
            "status": status,
            "current_period_end": current_period_end,
            "cancel_at_period_end": cancel_at_period_end,
        },
    )
