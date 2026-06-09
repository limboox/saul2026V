from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard, name='dashboard'),

    path('personas/', views.listar_personas,
    name='listar_personas'),

    path('crear-persona/', views.crear_persona,
    name='crear_persona'),

    path('editar-persona/<int:id>/',
    views.editar_persona,
    name='editar_persona'),

    path('eliminar-persona/<int:id>/',
    views.eliminar_persona,
    name='eliminar_persona'),
]
