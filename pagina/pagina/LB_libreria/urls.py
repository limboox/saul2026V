from django.urls import path

from .views import dashboard_view, home_view, logout_view, validador

urlpatterns = [
    path("", home_view, name="login"),
    path("validador/", validador, name="validador"),
    path("dashboard/", dashboard_view, name="dashboard"),
    path("logout/", logout_view, name="logout")
]
