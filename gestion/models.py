
from django.db import models
from django.utils.text import slugify


# =====================================================
# CLIENTES
# =====================================================

class Cliente(models.Model):
    nombre = models.CharField(max_length=160)
    empresa = models.CharField(max_length=160, blank=True)
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.empresa or self.nombre


# =====================================================
# PROVEEDORES
# =====================================================

class Proveedor(models.Model):
    nombre = models.CharField(max_length=160)
    empresa = models.CharField(max_length=160, blank=True)
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.empresa or self.nombre


# =====================================================
# CATEGORIAS
# =====================================================

class Categoria(models.Model):
    nombre = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, blank=True)
    descripcion = models.TextField(blank=True)

    # Permite crear categorias dentro de otras categorias
    categoria_padre = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subcategorias"
    )

    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


# =====================================================
# MARCAS
# =====================================================

class Marca(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    web = models.URLField(blank=True)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


# =====================================================
# PRODUCTOS
# =====================================================

class Producto(models.Model):

    # Identificacion
    nombre = models.CharField(max_length=200)
    referencia = models.CharField(max_length=80, blank=True)
    codigo_barras = models.CharField(max_length=50, blank=True)

    # Clasificacion
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="productos"
    )

    marca = models.ForeignKey(
        Marca,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="productos"
    )

    # Descripcion
    descripcion_corta = models.CharField(
        max_length=300,
        blank=True
    )
    descripcion = models.TextField(blank=True)

    # Informacion economica
    # Conservamos precio para no perder compatibilidad
    # con los productos y formularios actuales.
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    precio_compra = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    # Conservamos stock hasta implementar Inventario
    stock = models.PositiveIntegerField(default=0)

    # Estado del producto
    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False)

    # Auditoria
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.referencia} - {self.nombre}" if self.referencia else self.nombre


# =====================================================
# IMAGENES DE PRODUCTOS
# =====================================================

class ProductoImagen(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="imagenes"
    )

    imagen = models.ImageField(upload_to="productos/")

    texto_alternativo = models.CharField(
        max_length=200,
        blank=True
    )

    orden = models.PositiveIntegerField(default=0)
    principal = models.BooleanField(default=False)

    def __str__(self):
        return f"Imagen de {self.producto.nombre}"


# =====================================================
# RELACION PRODUCTOS - PROVEEDORES
# =====================================================

class ProductoProveedor(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="proveedores"
    )

    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="productos"
    )

    referencia_proveedor = models.CharField(
        max_length=80,
        blank=True
    )

    precio_compra = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    proveedor_principal = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.producto.nombre} - {self.proveedor}"


# =====================================================
# DOCUMENTOS
# =====================================================

class Documento(models.Model):

    class Tipo(models.TextChoices):
        FACTURA = "factura", "Factura"
        ALBARAN = "albaran", "Albarán"
        PRESUPUESTO = "presupuesto", "Presupuesto"
        OTRO = "otro", "Otro"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente de revisar"
        REVISADO = "revisado", "Revisado"
        ARCHIVADO = "archivado", "Archivado"

    nombre = models.CharField(max_length=200)
    tipo = models.CharField(
        max_length=20,
        choices=Tipo.choices,
        default=Tipo.OTRO
    )
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE
    )
    archivo = models.FileField(
        upload_to="documentos/",
        blank=True
    )
    notas = models.TextField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre
