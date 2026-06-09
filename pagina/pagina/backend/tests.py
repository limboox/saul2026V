from decimal import Decimal
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from backend.models import (
    Categoria,
    Descuento,
    DetalleCarrito,
    DetallePedido,
    Marca,
    Pago,
    Pedido,
    Producto,
    Proveedor,
)
from limbo.models import Persona


class BackendModelValidationTests(TestCase):
    def setUp(self):
        self.persona = Persona.objects.create(
            nombre="Ana",
            apellido="Lopez",
            correo="ana@example.com",
        )
        self.categoria = Categoria.objects.create(nombre="Libros")
        self.marca = Marca.objects.create(nombre="Editorial Central")
        self.proveedor = Proveedor.objects.create(
            persona=self.persona,
            ruc="12345678901",
        )
        self.producto = Producto.objects.create(
            nombre="Libro Base",
            descripcion="Texto de prueba",
            precio=Decimal("50.00"),
            stock=10,
            categoria=self.categoria,
            marca=self.marca,
            proveedor=self.proveedor,
        )

    def test_descuento_rechaza_fecha_fin_anterior(self):
        descuento = Descuento(
            porcentaje=Decimal("10.00"),
            fecha_inicio=timezone.now(),
            fecha_fin=timezone.now(),
            limite_uso=1,
        )

        with self.assertRaises(ValidationError):
            descuento.full_clean()

    def test_proveedor_rechaza_ruc_invalido(self):
        proveedor = Proveedor(
            persona=self.persona,
            ruc="ABC",
        )

        with self.assertRaises(ValidationError):
            proveedor.full_clean()

    def test_detalle_carrito_rechaza_cantidad_mayor_al_stock(self):
        from backend.models import Carrito

        carrito = Carrito.objects.create(persona=self.persona)
        detalle = DetalleCarrito(
            carrito=carrito,
            producto=self.producto,
            cantidad=11,
        )

        with self.assertRaises(ValidationError):
            detalle.full_clean()

    def test_pedido_rechaza_total_incoherente(self):
        pedido = Pedido(
            persona=self.persona,
            total=Decimal("80.00"),
            estado="pendiente",
            numer_pedido="PED-001",
            subtotal=Decimal("100.00"),
            descuento=Decimal("10.00"),
            impuesto=Decimal("5.00"),
            costo_envio=Decimal("5.00"),
        )

        with self.assertRaises(ValidationError):
            pedido.full_clean()

    def test_detalle_pedido_rechaza_subtotal_incoherente(self):
        pedido = Pedido.objects.create(
            persona=self.persona,
            total=Decimal("100.00"),
            estado="pendiente",
            numer_pedido="PED-002",
            subtotal=Decimal("100.00"),
            descuento=Decimal("0.00"),
            impuesto=Decimal("0.00"),
            costo_envio=Decimal("0.00"),
        )
        detalle = DetallePedido(
            pedido=pedido,
            producto=self.producto,
            cantidad=2,
            precio=Decimal("20.00"),
            subtotal=Decimal("30.00"),
            precio_final=Decimal("20.00"),
        )

        with self.assertRaises(ValidationError):
            detalle.full_clean()

    def test_pago_rechaza_monto_mayor_que_el_total_del_pedido(self):
        pedido = Pedido.objects.create(
            persona=self.persona,
            total=Decimal("100.00"),
            estado="pendiente",
            numer_pedido="PED-003",
            subtotal=Decimal("100.00"),
            descuento=Decimal("0.00"),
            impuesto=Decimal("0.00"),
            costo_envio=Decimal("0.00"),
        )
        pago = Pago(
            pedido=pedido,
            monto=Decimal("120.00"),
            metodo="tarjeta",
        )

        with self.assertRaises(ValidationError):
            pago.full_clean()


class MarcaCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester", password="clave12345")
        self.client.login(username="tester", password="clave12345")

    def test_marca_page_loads(self):
        response = self.client.get(reverse("marca"))

        self.assertEqual(response.status_code, 200)

    def test_marca_can_be_created(self):
        response = self.client.post(
            reverse("marca"),
            {
                "nombre": "Marca Demo",
                "pais_origen": "Peru",
                "sitio_web": "https://marca.demo",
                "destacados": "on",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("marca"))
        self.assertTrue(Marca.objects.filter(nombre="Marca Demo").exists())

    def test_marca_can_be_updated(self):
        marca = Marca.objects.create(nombre="Marca Inicial")

        response = self.client.post(
            reverse("marca_edit", args=[marca.id]),
            {
                "nombre": "Marca Editada",
                "pais_origen": "Chile",
                "sitio_web": "",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("marca"))
        marca.refresh_from_db()
        self.assertEqual(marca.nombre, "Marca Editada")

    def test_marca_can_be_deleted(self):
        marca = Marca.objects.create(nombre="Marca Eliminar")

        response = self.client.post(reverse("marca_delete", args=[marca.id]))

        self.assertRedirects(response, reverse("marca"))
        self.assertFalse(Marca.objects.filter(id=marca.id).exists())


class CategoriaCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester2", password="clave12345")
        self.client.login(username="tester2", password="clave12345")

    def test_categoria_page_loads(self):
        response = self.client.get(reverse("categoria"))

        self.assertEqual(response.status_code, 200)

    def test_categoria_can_be_created(self):
        response = self.client.post(
            reverse("categoria"),
            {
                "nombre": "Lectura",
                "descripcion": "Categoria general",
                "imagen": "lectura.png",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("categoria"))
        self.assertTrue(Categoria.objects.filter(nombre="Lectura").exists())

    def test_categoria_can_be_updated(self):
        categoria = Categoria.objects.create(nombre="Inicial")

        response = self.client.post(
            reverse("categoria_edit", args=[categoria.id]),
            {
                "nombre": "Actualizada",
                "descripcion": "Nueva descripcion",
                "imagen": "",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("categoria"))
        categoria.refresh_from_db()
        self.assertEqual(categoria.nombre, "Actualizada")

    def test_categoria_can_be_deleted(self):
        categoria = Categoria.objects.create(nombre="Eliminar")

        response = self.client.post(reverse("categoria_delete", args=[categoria.id]))

        self.assertRedirects(response, reverse("categoria"))
        self.assertFalse(Categoria.objects.filter(id=categoria.id).exists())


class ProveedorCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester3", password="clave12345")
        self.client.login(username="tester3", password="clave12345")
        self.persona = Persona.objects.create(
            nombre="Luis",
            apellido="Perez",
            correo="luis@example.com",
        )

    def test_proveedor_page_loads(self):
        response = self.client.get(reverse("proveedor"))

        self.assertEqual(response.status_code, 200)

    def test_proveedor_can_be_created(self):
        response = self.client.post(
            reverse("proveedor"),
            {
                "persona": str(self.persona.id),
                "ruc": "10987654321",
                "telefono_empresa": "999999999",
                "direccion_empresa": "Av. Siempre Viva",
                "puntuacion": "4.50",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("proveedor"))
        self.assertTrue(Proveedor.objects.filter(ruc="10987654321").exists())

    def test_proveedor_can_be_updated(self):
        proveedor = Proveedor.objects.create(persona=self.persona, ruc="12345678901")

        response = self.client.post(
            reverse("proveedor_edit", args=[proveedor.id]),
            {
                "persona": str(self.persona.id),
                "ruc": "12345678901",
                "telefono_empresa": "988777666",
                "direccion_empresa": "Calle Nueva",
                "puntuacion": "5.00",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("proveedor"))
        proveedor.refresh_from_db()
        self.assertEqual(proveedor.telefono_empresa, "988777666")

    def test_proveedor_can_be_deleted(self):
        proveedor = Proveedor.objects.create(persona=self.persona, ruc="12345678901")

        response = self.client.post(reverse("proveedor_delete", args=[proveedor.id]))

        self.assertRedirects(response, reverse("proveedor"))
        self.assertFalse(Proveedor.objects.filter(id=proveedor.id).exists())


class ProductoCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester4", password="clave12345")
        self.client.login(username="tester4", password="clave12345")
        self.persona = Persona.objects.create(
            nombre="Maria",
            apellido="Ruiz",
            correo="maria@example.com",
        )
        self.categoria = Categoria.objects.create(nombre="Novelas")
        self.marca = Marca.objects.create(nombre="Marca Libro")
        self.proveedor = Proveedor.objects.create(persona=self.persona, ruc="12345678901")

    def test_producto_page_loads(self):
        response = self.client.get(reverse("producto"))
        self.assertEqual(response.status_code, 200)

    def test_producto_can_be_created(self):
        response = self.client.post(
            reverse("producto"),
            {
                "nombre": "Libro Uno",
                "descripcion": "Descripcion base",
                "precio": "25.50",
                "stock": "8",
                "imagen": "libro.png",
                "estado": "on",
                "categoria": str(self.categoria.id),
                "marca": str(self.marca.id),
                "proveedor": str(self.proveedor.id),
            },
        )

        self.assertRedirects(response, reverse("producto"))
        self.assertTrue(Producto.objects.filter(nombre="Libro Uno").exists())

    def test_producto_can_be_updated(self):
        producto = Producto.objects.create(
            nombre="Base",
            descripcion="Base",
            precio=Decimal("10.00"),
            stock=2,
            categoria=self.categoria,
            marca=self.marca,
            proveedor=self.proveedor,
        )

        response = self.client.post(
            reverse("producto_edit", args=[producto.id]),
            {
                "nombre": "Libro Editado",
                "descripcion": "Nueva descripcion",
                "precio": "30.00",
                "stock": "5",
                "imagen": "",
                "estado": "on",
                "categoria": str(self.categoria.id),
                "marca": str(self.marca.id),
                "proveedor": str(self.proveedor.id),
            },
        )

        self.assertRedirects(response, reverse("producto"))
        producto.refresh_from_db()
        self.assertEqual(producto.nombre, "Libro Editado")

    def test_producto_can_be_deleted(self):
        producto = Producto.objects.create(
            nombre="Eliminar",
            descripcion="Base",
            precio=Decimal("10.00"),
            stock=2,
            categoria=self.categoria,
            marca=self.marca,
            proveedor=self.proveedor,
        )

        response = self.client.post(reverse("producto_delete", args=[producto.id]))

        self.assertRedirects(response, reverse("producto"))
        self.assertFalse(Producto.objects.filter(id=producto.id).exists())


class PedidoCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester5", password="clave12345")
        self.client.login(username="tester5", password="clave12345")
        self.persona = Persona.objects.create(
            nombre="Carlos",
            apellido="Diaz",
            correo="carlos@example.com",
        )

    def test_pedido_page_loads(self):
        response = self.client.get(reverse("pedido"))
        self.assertEqual(response.status_code, 200)

    def test_pedido_can_be_created(self):
        response = self.client.post(
            reverse("pedido"),
            {
                "persona": str(self.persona.id),
                "numer_pedido": "PED-100",
                "subtotal": "100.00",
                "descuento": "10.00",
                "impuesto": "5.00",
                "costo_envio": "5.00",
                "total": "100.00",
                "estado": "pendiente",
                "metodo_pago": "tarjeta",
                "metodo_pago_detalle": "visa",
                "estado_pago": "on",
            },
        )

        self.assertRedirects(response, reverse("pedido"))
        self.assertTrue(Pedido.objects.filter(numer_pedido="PED-100").exists())

    def test_pedido_can_be_updated(self):
        pedido = Pedido.objects.create(
            persona=self.persona,
            numer_pedido="PED-101",
            subtotal=Decimal("50.00"),
            descuento=Decimal("0.00"),
            impuesto=Decimal("0.00"),
            costo_envio=Decimal("0.00"),
            total=Decimal("50.00"),
            estado="pendiente",
        )

        response = self.client.post(
            reverse("pedido_edit", args=[pedido.id]),
            {
                "persona": str(self.persona.id),
                "numer_pedido": "PED-101",
                "subtotal": "50.00",
                "descuento": "0.00",
                "impuesto": "0.00",
                "costo_envio": "10.00",
                "total": "60.00",
                "estado": "completado",
                "metodo_pago": "efectivo",
                "metodo_pago_detalle": "",
                "estado_pago": "on",
            },
        )

        self.assertRedirects(response, reverse("pedido"))
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, "completado")
        self.assertEqual(pedido.total, Decimal("60.00"))

    def test_pedido_can_be_deleted(self):
        pedido = Pedido.objects.create(
            persona=self.persona,
            numer_pedido="PED-102",
            subtotal=Decimal("20.00"),
            descuento=Decimal("0.00"),
            impuesto=Decimal("0.00"),
            costo_envio=Decimal("0.00"),
            total=Decimal("20.00"),
            estado="pendiente",
        )

        response = self.client.post(reverse("pedido_delete", args=[pedido.id]))

        self.assertRedirects(response, reverse("pedido"))
        self.assertFalse(Pedido.objects.filter(id=pedido.id).exists())


class PagoCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester6", password="clave12345")
        self.client.login(username="tester6", password="clave12345")
        self.persona = Persona.objects.create(
            nombre="Elena",
            apellido="Torres",
            correo="elena@example.com",
        )
        self.pedido = Pedido.objects.create(
            persona=self.persona,
            numer_pedido="PED-200",
            subtotal=Decimal("80.00"),
            descuento=Decimal("0.00"),
            impuesto=Decimal("0.00"),
            costo_envio=Decimal("0.00"),
            total=Decimal("80.00"),
            estado="pendiente",
        )

    def test_pago_page_loads(self):
        response = self.client.get(reverse("pago"))
        self.assertEqual(response.status_code, 200)

    def test_pago_can_be_created(self):
        response = self.client.post(
            reverse("pago"),
            {
                "pedido": str(self.pedido.id),
                "monto": "50.00",
                "metodo": "tarjeta",
                "estado": "completado",
                "referencia": "REF001",
                "moneda": "PEN",
            },
        )

        self.assertRedirects(response, reverse("pago"))
        self.assertTrue(Pago.objects.filter(referencia="REF001").exists())

    def test_pago_can_be_updated(self):
        pago = Pago.objects.create(
            pedido=self.pedido,
            monto=Decimal("20.00"),
            metodo="efectivo",
            estado="pendiente",
            moneda="PEN",
        )

        response = self.client.post(
            reverse("pago_edit", args=[pago.id]),
            {
                "pedido": str(self.pedido.id),
                "monto": "30.00",
                "metodo": "yape",
                "estado": "completado",
                "referencia": "REF002",
                "moneda": "PEN",
            },
        )

        self.assertRedirects(response, reverse("pago"))
        pago.refresh_from_db()
        self.assertEqual(pago.metodo, "yape")
        self.assertEqual(pago.monto, Decimal("30.00"))

    def test_pago_can_be_deleted(self):
        pago = Pago.objects.create(
            pedido=self.pedido,
            monto=Decimal("20.00"),
            metodo="efectivo",
            estado="pendiente",
            moneda="PEN",
        )

        response = self.client.post(reverse("pago_delete", args=[pago.id]))

        self.assertRedirects(response, reverse("pago"))
        self.assertFalse(Pago.objects.filter(id=pago.id).exists())


class DescuentoCrudViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User

        self.user = User.objects.create_user(username="tester7", password="clave12345")
        self.client.login(username="tester7", password="clave12345")

    def test_descuento_page_loads(self):
        response = self.client.get(reverse("descuento"))
        self.assertEqual(response.status_code, 200)

    def test_descuento_can_be_created(self):
        response = self.client.post(
            reverse("descuento"),
            {
                "porcentaje": "15.00",
                "fecha_inicio": "2026-05-20T10:00",
                "fecha_fin": "2026-05-25T10:00",
                "limite_uso": "3",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("descuento"))
        self.assertTrue(Descuento.objects.filter(porcentaje=Decimal("15.00")).exists())

    def test_descuento_can_be_updated(self):
        descuento = Descuento.objects.create(
            porcentaje=Decimal("10.00"),
            fecha_inicio=timezone.now(),
            fecha_fin=timezone.now() + timedelta(days=1),
            limite_uso=1,
            estado=True,
        )

        response = self.client.post(
            reverse("descuento_edit", args=[descuento.id]),
            {
                "porcentaje": "20.00",
                "fecha_inicio": "2026-05-20T10:00",
                "fecha_fin": "2026-05-30T10:00",
                "limite_uso": "5",
                "estado": "on",
            },
        )

        self.assertRedirects(response, reverse("descuento"))
        descuento.refresh_from_db()
        self.assertEqual(descuento.porcentaje, Decimal("20.00"))

    def test_descuento_can_be_deleted(self):
        descuento = Descuento.objects.create(
            porcentaje=Decimal("10.00"),
            fecha_inicio=timezone.now(),
            fecha_fin=timezone.now() + timedelta(days=1),
            limite_uso=1,
            estado=True,
        )

        response = self.client.post(reverse("descuento_delete", args=[descuento.id]))

        self.assertRedirects(response, reverse("descuento"))
        self.assertFalse(Descuento.objects.filter(id=descuento.id).exists())
