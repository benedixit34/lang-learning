from django.db import models
from django.conf import settings


class StripeCustomer(models.Model):
   
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="stripe_customer",
    )
    stripe_id = models.CharField(max_length=100, unique=True)  # e.g. 'cus_ABC123'
    email = models.EmailField()
    default_payment_method = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.email} ({self.stripe_id})"


class StripeProduct(models.Model):
 
    stripe_id = models.CharField(max_length=100, unique=True)  # e.g. 'prod_ABC123'
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class StripePrice(models.Model):

    stripe_id = models.CharField(max_length=100, unique=True)  # e.g. 'price_ABC123'
    product = models.ForeignKey(
        StripeProduct,
        on_delete=models.CASCADE,
        related_name="prices",
    )
    nickname = models.CharField(max_length=255, blank=True, null=True)
    unit_amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10)
    interval = models.CharField(
        max_length=20, blank=True, null=True
    )  # e.g. 'month', 'year'
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product.name} - {self.unit_amount} {self.currency}/{self.interval or 'one-time'}"


class StripeSubscription(models.Model):
 
    stripe_id = models.CharField(max_length=100, unique=True)  # e.g. 'sub_ABC123'
    customer = models.ForeignKey(
        StripeCustomer,
        on_delete=models.CASCADE,
        related_name="subscriptions",
    )
    price = models.ForeignKey(
        StripePrice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subscriptions",
    )
    status = models.CharField(max_length=50)  # active, canceled, incomplete, trialing
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    created_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.customer.user.email} - {self.status}"

    @property
    def is_active(self):
        return self.status in ["active", "trialing"] and not self.cancel_at_period_end
