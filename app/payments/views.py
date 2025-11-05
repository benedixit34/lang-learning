import stripe
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from .services.stripe_handlers import handle_checkout_completed, handle_subscription_deleted, handle_subscription_updated

stripe.api_key = settings.DRF_STRIPE["STRIPE_API_SECRET"]


@csrf_exempt
def stripe_webhook(request):
    """
    Handle incoming Stripe webhooks.
    """
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
    endpoint_secret = settings.DRF_STRIPE["STRIPE_WEBHOOK_SECRET"]

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        # Invalid signature
        return HttpResponse(status=400)

    event_type = event["type"]
    data = event["data"]["object"]

    # Handle checkout completion
    if event_type == "checkout.session.completed":
        handle_checkout_completed(data)

    # Handle subscription updates
    elif event_type == "customer.subscription.updated":
        handle_subscription_updated(data)

    # Handle subscription cancellations
    elif event_type == "customer.subscription.deleted":
        handle_subscription_deleted(data)

    return HttpResponse(status=200)
