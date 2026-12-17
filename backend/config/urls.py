from django.contrib import admin
from django.urls import path, include
from operations.views import health
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/", include("operations.urls")),
]
