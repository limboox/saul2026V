# Guia de Estudio Django

## 1. Que es Django

Django es un framework de Python para crear aplicaciones web de forma ordenada y rapida. Trabaja con una arquitectura basada en proyectos y aplicativos.

- Proyecto: es la configuracion general.
- Aplicativo: es un modulo interno del proyecto con una responsabilidad especifica.

En este proyecto:

- `config` es el proyecto principal.
- `frontend` es el aplicativo de vistas principales.
- `backend` es el aplicativo donde esta la mayor parte de la arquitectura y modelos.
- `limbo` es el aplicativo donde se mantiene `Persona`.

## 2. Que es un entorno virtual o venv

Un entorno virtual sirve para instalar paquetes sin afectar todo el Python de la computadora.

Comandos importantes:

```powershell
cd C:\Users\User\Documents\FRONTEND\pagina
.\.venv\Scripts\python.exe -m django --version
.\.venv\Scripts\python.exe manage.py runserver
```

Si la activacion funciona:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

## 3. Estructura del proyecto

- `manage.py`: archivo principal para ejecutar comandos de Django.
- `config/settings.py`: configuracion general del proyecto.
- `config/urls.py`: rutas principales.
- `backend/models.py`: modelos principales del sistema.
- `limbo/models.py`: modelo `Persona`.
- `backend/admin.py` y `limbo/admin.py`: registro de modelos en el panel admin.

## 4. Que es un modelo

Un modelo es una clase de Python que representa una tabla en la base de datos.

Ejemplo:

```python
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre
```

Esto significa:

- `Categoria` sera una tabla.
- `nombre` sera una columna.
- `unique=True` significa que no se puede repetir.
- `__str__` sirve para mostrar el objeto con un nombre legible en admin.

## 5. Modelos que tienes ahora

### En `limbo`

- `Persona`
- `TablaBase`

### En `backend`

- `Categoria`
- `Marca`
- `Proveedor`
- `Producto`
- `Direccion`
- `Carrito`
- `DetalleCarrito`
- `Pedido`
- `DetallePedido`
- `Pago`

## 6. Como estan conectados tus modelos

### Relaciones importantes

- `Producto` se relaciona con `Categoria`, `Marca` y `Proveedor`.
- `Direccion` se relaciona con `limbo.Persona`.
- `Carrito` se relaciona con `limbo.Persona`.
- `Pedido` se relaciona con `limbo.Persona` y `Direccion`.
- `DetalleCarrito` se relaciona con `Carrito` y `Producto`.
- `DetallePedido` se relaciona con `Pedido` y `Producto`.
- `Pago` se relaciona con `Pedido`.

### Ejemplo de ForeignKey

```python
persona = models.ForeignKey("limbo.Persona", on_delete=models.CASCADE)
```

Esto significa:

- un registro se conecta con otro modelo
- `limbo.Persona` indica que el modelo `Persona` esta en otro aplicativo
- `on_delete=models.CASCADE` significa que si se elimina la persona, tambien se eliminan los registros dependientes

## 7. Lo mas importante que debes entender

Tu sistema quedo asi:

- La arquitectura principal esta en `backend`
- `Persona` se mantiene en `limbo`
- `backend` usa `Persona` mediante relacion entre aplicativos

Eso esta bien y es una forma valida de trabajar en Django.

## 8. Que hace `makemigrations`

`makemigrations` revisa los modelos y genera archivos de migracion.

Comando:

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations
```

Explicacion simple:

- Django compara tus modelos actuales
- detecta cambios
- crea archivos dentro de `migrations/`

No crea las tablas directamente. Solo prepara los cambios.

## 9. Que hace `migrate`

`migrate` aplica a la base de datos los cambios preparados por las migraciones.

Comando:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

Explicacion simple:

- crea tablas
- modifica columnas
- actualiza relaciones
- deja la base de datos igual a como esta definido en los modelos

## 10. Diferencia entre `makemigrations` y `migrate`

- `makemigrations`: crea el plan de cambios
- `migrate`: ejecuta esos cambios en la base de datos

Forma corta de recordarlo:

- primero pienso el cambio
- luego aplico el cambio

## 11. Que hace `admin.py`

El archivo `admin.py` sirve para registrar modelos y verlos en el panel de administracion de Django.

Ejemplo:

```python
admin.site.register(Categoria)
```

Eso permite administrar `Categoria` desde:

```text
http://127.0.0.1:8000/admin/
```

## 12. Que puede preguntar el profesor

### Pregunta: Que es un modelo en Django

Respuesta corta:

Un modelo es una clase que representa una tabla en la base de datos.

### Pregunta: Que hace `__str__`

Respuesta corta:

Sirve para mostrar un nombre legible del objeto en el admin y en consultas.

### Pregunta: Para que sirve `ForeignKey`

Respuesta corta:

Sirve para relacionar un modelo con otro.

### Pregunta: Que hace `on_delete=models.CASCADE`

Respuesta corta:

Si se elimina el registro principal, tambien se eliminan los registros relacionados.

### Pregunta: Cual es la diferencia entre proyecto y aplicativo

Respuesta corta:

El proyecto es la configuracion general y el aplicativo es un modulo con una funcion especifica.

### Pregunta: Que hace `makemigrations`

Respuesta corta:

Genera los archivos de migracion segun los cambios en los modelos.

### Pregunta: Que hace `migrate`

Respuesta corta:

Aplica las migraciones a la base de datos.

## 13. Comandos que debes memorizar

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py createsuperuser
```

Si no activa el entorno:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
```

## 14. Resumen de tu arquitectura actual

- `frontend` muestra vistas principales
- `backend` tiene la mayor parte de modelos del sistema
- `limbo` mantiene `Persona`
- `backend` se conecta con `limbo.Persona`
- ya generaste migraciones
- ya aplicaste migraciones
- ya tienes admin funcionando

## 15. Forma simple de explicarlo en un examen

Puedes decir algo como esto:

> En mi proyecto Django tengo un proyecto principal y varios aplicativos. La arquitectura principal de modelos esta en `backend`, pero el modelo `Persona` esta en `limbo`. Ambos aplicativos se conectan usando `ForeignKey`. Luego use `makemigrations` para generar los cambios y `migrate` para aplicarlos en la base de datos. Finalmente registre los modelos en `admin.py` para poder administrarlos desde el panel de Django.

## 16. Cosas que no debes olvidar

- escribir `__str__` con doble guion bajo al inicio y al final
- registrar modelos en `admin.py`
- ejecutar `makemigrations` antes de `migrate`
- revisar `settings.py` para que el aplicativo este en `INSTALLED_APPS`
- revisar `urls.py` para conectar rutas

## 17. Mini repaso rapido

### Si cambias un modelo

```powershell
python manage.py makemigrations
python manage.py migrate
```

### Si quieres revisar errores

```powershell
python manage.py check
```

### Si quieres entrar al admin

```powershell
python manage.py createsuperuser
python manage.py runserver
```

Luego entras a:

```text
http://127.0.0.1:8000/admin/
```

## 18. Conclusion

Ya estas bastante bien encaminado. Lo mas importante para tu examen es que entiendas:

- que es un modelo
- que es una relacion
- que hace `ForeignKey`
- que hacen `makemigrations` y `migrate`
- como se organizan proyecto y aplicativos
- como esta dividida tu arquitectura entre `backend` y `limbo`
