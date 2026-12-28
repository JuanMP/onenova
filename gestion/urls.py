
from django.urls import path
from . import views

app_name = "gestion"

urlpatterns = [
    # CLIENTES
    path("clientes/", views.clientes, name="clientes"),
    path("clientes/nuevo/", views.cliente_nuevo, name="cliente_nuevo"),
    path(
        "clientes/<int:cliente_id>/editar/",
        views.cliente_editar,
        name="cliente_editar",
    ),
    path(
        "clientes/<int:cliente_id>/eliminar/",
        views.cliente_eliminar,
        name="cliente_eliminar",
    ),

    # PROVEEDORES
    path("proveedores/", views.proveedores, name="proveedores"),
    path("proveedores/nuevo/", views.proveedor_nuevo, name="proveedor_nuevo"),
    path(
        "proveedores/<int:proveedor_id>/editar/",
        views.proveedor_editar,
        name="proveedor_editar",
    ),
    path(
        "proveedores/<int:proveedor_id>/eliminar/",
        views.proveedor_eliminar,
        name="proveedor_eliminar",
    ),

    # PRODUCTOS
    path("productos/", views.productos, name="productos"),
    path("productos/nuevo/", views.producto_nuevo, name="producto_nuevo"),
    path(
        "productos/<int:producto_id>/editar/",
        views.producto_editar,
        name="producto_editar",
    ),
    path(
        "productos/<int:producto_id>/eliminar/",
        views.producto_eliminar,
        name="producto_eliminar",
    ),

    # DOCUMENTOS
    path("documentos/", views.documentos, name="documentos"),
    path("documentos/nuevo/", views.documento_nuevo, name="documento_nuevo"),
    path(
        "documentos/<int:documento_id>/editar/",
        views.documento_editar,
        name="documento_editar",
    ),
    path(
        "documentos/<int:documento_id>/eliminar/",
        views.documento_eliminar,
        name="documento_eliminar",
    ),
        # DOCUMENTOS
    path("documentos/", views.documentos, name="documentos"),
    path("documentos/nuevo/", views.documento_nuevo, name="documento_nuevo"),
    path(
        "documentos/<int:documento_id>/editar/",
        views.documento_editar,
        name="documento_editar",
    ),
    path(
        "documentos/<int:documento_id>/eliminar/",
        views.documento_eliminar,
        name="documento_eliminar",
    ),
    path(
        "documentos/<int:documento_id>/archivo/",
        views.documento_archivo,
        name="documento_archivo",
    ),
]
