from decimal import Decimal

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoriaForm, MarcaForm, MotoForm
from .models import Categoria as CategoriaModel
from .models import Marca as MarcaModel
from .models import Moto as MotoModel


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')

    return render(request, 'login.html')


@login_required
def cerrar_sesion(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    productos = MotoModel.objects.select_related('marca', 'categoria').all().order_by('-id')
    recientes = productos[:5]
    alerta_stock = productos.filter(stock__lte=5)[:5]
    inventario_total = sum((producto.precio * producto.stock for producto in productos), Decimal('0'))
    productos_activos = productos.filter(stock__gt=0).count()

    contexto = {
        'page_title': 'FUNKOS | Panel administrativo',
        'brand_name': 'FUNKOS',
        'brand_tagline': 'Control de catalogo, inventario y contenido 3D',
        'total_productos': productos.count(),
        'productos_activos': productos_activos,
        'total_marcas': MarcaModel.objects.count(),
        'total_categorias': CategoriaModel.objects.count(),
        'inventario_total': inventario_total,
        'alerta_stock': alerta_stock,
        'recientes': recientes,
        'proximos': [
            'Subir video 3D promocional',
            'Activar landing publica',
            'Conectar panel con ventas',
        ],
    }
    return render(request, 'dashboard.html', contexto)


@login_required
def configuracion(request):
    return render(request, 'configuracion.html', {'page_title': 'FUNKOS | Configuracion'})


@login_required
def marca_list(request):
    marcas = MarcaModel.objects.all().order_by('nombre')
    rows = [[marca.nombre] for marca in marcas]
    contexto = {
        'page_title': 'FUNKOS | Marcas',
        'title': 'Marcas',
        'subtitle': 'Gestiona las marcas del catalogo FUNKOS.',
        'items': marcas,
        'rows': rows,
        'headers': ['Nombre'],
        'create_url': 'marca_nueva',
        'edit_url': 'marca_editar',
        'delete_url': 'marca_eliminar',
        'empty_message': 'Todavia no has creado marcas.',
    }
    return render(request, 'crud/list.html', contexto)


@login_required
def marca_nueva(request):
    form = MarcaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('marca')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Nueva marca', 'title': 'Nueva Marca', 'form': form, 'back_url': 'marca'},
    )


@login_required
def marca_editar(request, pk):
    marca = get_object_or_404(MarcaModel, pk=pk)
    form = MarcaForm(request.POST or None, instance=marca)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('marca')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Editar marca', 'title': 'Editar Marca', 'form': form, 'back_url': 'marca'},
    )


@login_required
def marca_eliminar(request, pk):
    marca = get_object_or_404(MarcaModel, pk=pk)
    if request.method == 'POST':
        marca.delete()
        return redirect('marca')
    return render(
        request,
        'crud/delete.html',
        {'page_title': 'FUNKOS | Eliminar marca', 'title': 'Eliminar Marca', 'object': marca, 'back_url': 'marca'},
    )


@login_required
def moto_list(request):
    productos = MotoModel.objects.select_related('marca', 'categoria').all().order_by('nombre')
    rows = [
        [
            producto.nombre,
            f"{producto.precio:,.2f}",
            producto.stock,
            producto.marca.nombre,
            producto.categoria.nombre,
        ]
        for producto in productos
    ]
    contexto = {
        'page_title': 'FUNKOS | Productos',
        'title': 'Productos',
        'subtitle': 'Administra los funko pops y figuras del catalogo.',
        'items': productos,
        'rows': rows,
        'headers': ['Nombre', 'Precio', 'Stock', 'Marca', 'Categoria'],
        'create_url': 'moto_nueva',
        'edit_url': 'moto_editar',
        'delete_url': 'moto_eliminar',
        'empty_message': 'Todavia no has agregado productos.',
    }
    return render(request, 'crud/list.html', contexto)


@login_required
def moto_nueva(request):
    form = MotoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('moto')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Nuevo producto', 'title': 'Nuevo Producto', 'form': form, 'back_url': 'moto'},
    )


@login_required
def moto_editar(request, pk):
    moto = get_object_or_404(MotoModel, pk=pk)
    form = MotoForm(request.POST or None, instance=moto)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('moto')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Editar producto', 'title': 'Editar Producto', 'form': form, 'back_url': 'moto'},
    )


@login_required
def moto_eliminar(request, pk):
    moto = get_object_or_404(MotoModel, pk=pk)
    if request.method == 'POST':
        moto.delete()
        return redirect('moto')
    return render(
        request,
        'crud/delete.html',
        {'page_title': 'FUNKOS | Eliminar producto', 'title': 'Eliminar Producto', 'object': moto, 'back_url': 'moto'},
    )


@login_required
def categoria_list(request):
    categorias = CategoriaModel.objects.all().order_by('nombre')
    rows = [[categoria.nombre] for categoria in categorias]
    contexto = {
        'page_title': 'FUNKOS | Categorias',
        'title': 'Categorias',
        'subtitle': 'Organiza el catalogo por colecciones.',
        'items': categorias,
        'rows': rows,
        'headers': ['Nombre'],
        'create_url': 'categoria_nueva',
        'edit_url': 'categoria_editar',
        'delete_url': 'categoria_eliminar',
        'empty_message': 'Todavia no has creado categorias.',
    }
    return render(request, 'crud/list.html', contexto)


@login_required
def categoria_nueva(request):
    form = CategoriaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('categoria')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Nueva categoria', 'title': 'Nueva Categoria', 'form': form, 'back_url': 'categoria'},
    )


@login_required
def categoria_editar(request, pk):
    categoria = get_object_or_404(CategoriaModel, pk=pk)
    form = CategoriaForm(request.POST or None, instance=categoria)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('categoria')
    return render(
        request,
        'crud/form.html',
        {'page_title': 'FUNKOS | Editar categoria', 'title': 'Editar Categoria', 'form': form, 'back_url': 'categoria'},
    )


@login_required
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(CategoriaModel, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        return redirect('categoria')
    return render(
        request,
        'crud/delete.html',
        {'page_title': 'FUNKOS | Eliminar categoria', 'title': 'Eliminar Categoria', 'object': categoria, 'back_url': 'categoria'},
    )
