from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.cerrar_sesion, name='logout'),

    path('productos/', views.moto_list, name='productos'),
    path('productos/nuevo/', views.moto_nueva, name='producto_nueva'),
    path('productos/<int:pk>/editar/', views.moto_editar, name='producto_editar'),
    path('productos/<int:pk>/eliminar/', views.moto_eliminar, name='producto_eliminar'),

    path('marca/', views.marca_list, name='marca'),
    path('marca/nueva/', views.marca_nueva, name='marca_nueva'),
    path('marca/<int:pk>/editar/', views.marca_editar, name='marca_editar'),
    path('marca/<int:pk>/eliminar/', views.marca_eliminar, name='marca_eliminar'),

    path('moto/', views.moto_list, name='moto'),
    path('moto/nueva/', views.moto_nueva, name='moto_nueva'),
    path('moto/<int:pk>/editar/', views.moto_editar, name='moto_editar'),
    path('moto/<int:pk>/eliminar/', views.moto_eliminar, name='moto_eliminar'),

    path('categoria/', views.categoria_list, name='categoria'),
    path('categoria/nueva/', views.categoria_nueva, name='categoria_nueva'),
    path('categoria/<int:pk>/editar/', views.categoria_editar, name='categoria_editar'),
    path('categoria/<int:pk>/eliminar/', views.categoria_eliminar, name='categoria_eliminar'),

    path('configuracion/', views.configuracion, name='configuracion'),
]
