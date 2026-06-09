from django.shortcuts import render

from .models import TablaBase


def limbo_home(request):
    total_registros = TablaBase.objects.count()
    return render(
        request,
        "limbo/home.html",
        {"total_registros": total_registros},
    )
