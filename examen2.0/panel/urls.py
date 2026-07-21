from django.urls import path

from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("configuracion/", views.configuracion, name="configuracion"),
    path("vista-publica/", views.vista_publica, name="vista_publica"),
    path("gestor-3d/", views.gestor_3d, name="gestor_3d"),
    path("categorias/", views.categoria_list, name="categoria"),
    path("categorias/nueva/", views.categoria_nueva, name="categoria_nueva"),
    path("categorias/<int:pk>/editar/", views.categoria_editar, name="categoria_editar"),
    path("categorias/<int:pk>/eliminar/", views.categoria_eliminar, name="categoria_eliminar"),
    path("colecciones/", views.coleccion_list, name="coleccion"),
    path("colecciones/nueva/", views.coleccion_nueva, name="coleccion_nueva"),
    path("colecciones/<int:pk>/editar/", views.coleccion_editar, name="coleccion_editar"),
    path("colecciones/<int:pk>/eliminar/", views.coleccion_eliminar, name="coleccion_eliminar"),
    path("funkos/", views.funko_list, name="funko"),
    path("funkos/nuevo/", views.funko_nuevo, name="funko_nuevo"),
    path("funkos/<int:pk>/editar/", views.funko_editar, name="funko_editar"),
    path("funkos/<int:pk>/eliminar/", views.funko_eliminar, name="funko_eliminar"),
]
