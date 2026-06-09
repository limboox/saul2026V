from django.urls import path

from .views import limbo_home

urlpatterns = [
    path('', limbo_home, name='limbo_home'),
]
