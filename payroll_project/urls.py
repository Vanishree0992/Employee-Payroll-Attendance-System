from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static
from payroll import views as payroll_views

def home(request):
    return render(request, "home.html")

urlpatterns = [
    path("", payroll_views.home, name="home"),  # Homepage
    path("admin/", admin.site.urls),
    path("payroll/", include("payroll.urls", namespace="payroll")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
