# Microservice Architecture

## Microservices

- todo:
	- title
  - items



## Initialization

```bash
mkdir -p <root>/backend
cd <root>/backend
uv init --python 3.14
uv add channels \
    channels-redis \
    django \
    django-cors-headers \
    django-ninja \
    django-ninja-jwt \
    django-rq \
    psycopg[binary] \
    pydantic \
    pyyaml \
    uvicorn[standard] \
    whitenoise
uv add pytest pytest-django --group dev
rm backend/wsgi.py
backend/settings.py
   + import os
   = ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
   = INSTALLED_APPS = [
   +     "corsheaders",
         ...
   +     "django.contrib.postgres",
   +     "channels",
   +     "channels_redis",
   +     "django_rq",
   = ]
   = MIDDLEWARE = [
   +     "corsheaders.middleware.CorsMiddleware",
         ...
   +     "whitenose.middleware.WhiteNoiseMiddleware",
         ...
   = ]
   + CORS_ALLOW_ALL_ORIGINS = True
   - WSGI_APPLICATION = "backend.wsgi.application"
   + ASGI_APPLICATION = "backend.asgi.application"
   
```

