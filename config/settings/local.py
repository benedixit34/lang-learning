import os
from .base import *  # noqa F401
from dotenv import load_dotenv

load_dotenv(os.path.join(BASE_DIR, '.env.local'))
DEBUG = os.getenv("DEBUG")

print("Loaded DB name:", os.getenv("TEST_DB_NAME"))

DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",
        "NAME": os.getenv("TEST_DB_NAME"),
        "USER": os.getenv("TEST_DB_USER"),
        "PASSWORD": os.getenv("TEST_DB_PASS"),
        "HOST": os.getenv("TEST_DB_HOST"),
        "PORT":  os.getenv("TEST_DB_PORT"),
    }
}





TENANT_APPS = (
    'app.schools',
)

TENANT_MODEL = "schools.Client"

TENANT_DOMAIN_MODEL = "schools.Domain"


INSTALLED_APPS = list(SHARED_APPS) + [app for app in TENANT_APPS if app not in SHARED_APPS]

DATABASE_ROUTERS = (
    'django_tenants.routers.TenantSyncRouter',
)

MIDDLEWARE += (
    'django_tenants.middleware.main.TenantMainMiddleware',
)



TEMPLATES[0]["OPTIONS"]["context_processors"] += [
    "django.template.context_processors.request",
]


EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST=os.getenv('EMAIL_HOST')
EMAIL_PORT=587
EMAIL_HOST_USER=os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD=os.getenv('EMAIL_HOST_PASSWORD')
EMAIL_USE_TLS =True
EMAIL_USE_SSL=False
DEFAULT_FROM_EMAIL=os.getenv('DEFAULT_FROM_ EMAIL')

# celery
CELERY_BROKER_URL = os.getenv("CELERY_BROKER", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_BACKEND", "redis://redis:6379/0")
