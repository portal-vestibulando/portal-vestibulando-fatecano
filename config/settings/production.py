from .base import *

DEBUG = False

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True

# Configurações de Hospedagem (Render)
ALLOWED_HOSTS = [
    "portal-vestibulando-fatecano.onrender.com",
    ".onrender.com",
    "localhost",
    "127.0.0.1",
]

# Necessário para Django 4.0+ em produção com HTTPS
CSRF_TRUSTED_ORIGINS = [
    "https://portal-vestibulando-fatecano.onrender.com",
    "https://*.onrender.com",
]

MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Evita erros 500 se um arquivo estático for esquecido
WHITENOISE_MANIFEST_STRICT = False
