
from django import forms
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse, Http404

from .models import Cliente, Proveedor, Producto, Documento


# ============================================================
# FORMULARIOS
# ============================================================

# Formulario para crear y editar clientes.
class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["nombre", "empresa", "email", "telefono"]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "empresa": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
        }


# Formulario para crear y editar proveedores.
class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ["nombre", "empresa", "email", "telefono"]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "empresa": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
        }


# Formulario para crear y editar productos.
class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            "nombre",
            "referencia",
            "categoria",
            "marca",
            "precio",
            "precio_compra",
            "stock",
        ]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "referencia": forms.TextInput(attrs={"class": "form-control"}),
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "marca": forms.Select(attrs={"class": "form-select"}),
            "precio": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01"
            }),
            "precio_compra": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01"
            }),
            "stock": forms.NumberInput(attrs={"class": "form-control"}),
        }



# ============================================================
# FORMULARIO DE DOCUMENTOS
# ============================================================

class DocumentoForm(forms.ModelForm):

    class Meta:
        model = Documento

        fields = [
            "nombre",
            "tipo",
            "estado",
            "archivo",
            "notas",
        ]

        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control"
            }),
            "tipo": forms.Select(attrs={
                "class": "form-select"
            }),
            "estado": forms.Select(attrs={
                "class": "form-select"
            }),
            "archivo": forms.ClearableFileInput(attrs={
                "class": "form-control"
            }),
            "notas": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
        }



# ============================================================
# CLIENTES
# ============================================================

# Mostramos todos los clientes registrados.
@login_required
@permission_required("gestion.view_cliente", raise_exception=True)
def clientes(request):
    lista_clientes = Cliente.objects.order_by("-creado")

    return render(
        request,
        "gestion/clientes.html",
        {"clientes": lista_clientes},
    )


# Creamos un cliente nuevo.
@login_required
@permission_required("gestion.add_cliente", raise_exception=True)
def cliente_nuevo(request):
    if request.method == "POST":
        formulario = ClienteForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:clientes")
    else:
        formulario = ClienteForm()

    return render(
        request,
        "gestion/cliente_formulario.html",
        {"formulario": formulario, "titulo": "Nuevo cliente"},
    )


# Editamos un cliente existente.
@login_required
@permission_required("gestion.change_cliente", raise_exception=True)
def cliente_editar(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)

    if request.method == "POST":
        formulario = ClienteForm(request.POST, instance=cliente)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:clientes")
    else:
        formulario = ClienteForm(instance=cliente)

    return render(
        request,
        "gestion/cliente_formulario.html",
        {"formulario": formulario, "titulo": "Editar cliente"},
    )


# Eliminamos un cliente después de confirmar.
@login_required
@permission_required("gestion.delete_cliente", raise_exception=True)
def cliente_eliminar(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)

    if request.method == "POST":
        cliente.delete()
        return redirect("gestion:clientes")

    return render(
        request,
        "gestion/cliente_eliminar.html",
        {"cliente": cliente},
    )


# ============================================================
# PROVEEDORES
# ============================================================

# Mostramos todos los proveedores registrados.
@login_required
@permission_required("gestion.view_proveedor", raise_exception=True)
def proveedores(request):
    lista_proveedores = Proveedor.objects.order_by("-creado")

    return render(
        request,
        "gestion/proveedores.html",
        {"proveedores": lista_proveedores},
    )


# Creamos un proveedor nuevo.
@login_required
@permission_required("gestion.add_proveedor", raise_exception=True)
def proveedor_nuevo(request):
    if request.method == "POST":
        formulario = ProveedorForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:proveedores")
    else:
        formulario = ProveedorForm()

    return render(
        request,
        "gestion/proveedor_formulario.html",
        {"formulario": formulario, "titulo": "Nuevo proveedor"},
    )


# Editamos un proveedor existente.
@login_required
@permission_required("gestion.change_proveedor", raise_exception=True)
def proveedor_editar(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, pk=proveedor_id)

    if request.method == "POST":
        formulario = ProveedorForm(request.POST, instance=proveedor)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:proveedores")
    else:
        formulario = ProveedorForm(instance=proveedor)

    return render(
        request,
        "gestion/proveedor_formulario.html",
        {"formulario": formulario, "titulo": "Editar proveedor"},
    )


# Eliminamos un proveedor después de confirmar.
@login_required
@permission_required("gestion.delete_proveedor", raise_exception=True)
def proveedor_eliminar(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, pk=proveedor_id)

    if request.method == "POST":
        proveedor.delete()
        return redirect("gestion:proveedores")

    return render(
        request,
        "gestion/proveedor_eliminar.html",
        {"proveedor": proveedor},
    )


# ============================================================
# PRODUCTOS
# ============================================================

# Mostramos todos los productos registrados.
@login_required
@permission_required("gestion.view_producto", raise_exception=True)
def productos(request):
    lista_productos = Producto.objects.order_by("nombre")

    return render(
        request,
        "gestion/productos.html",
        {"productos": lista_productos},
    )


# Creamos un producto nuevo.
@login_required
@permission_required("gestion.add_producto", raise_exception=True)
def producto_nuevo(request):
    if request.method == "POST":
        formulario = ProductoForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:productos")
    else:
        formulario = ProductoForm()

    return render(
        request,
        "gestion/producto_formulario.html",
        {"formulario": formulario, "titulo": "Nuevo producto"},
    )


# Editamos un producto existente.
@login_required
@permission_required("gestion.change_producto", raise_exception=True)
def producto_editar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == "POST":
        formulario = ProductoForm(request.POST, instance=producto)

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:productos")
    else:
        formulario = ProductoForm(instance=producto)

    return render(
        request,
        "gestion/producto_formulario.html",
        {"formulario": formulario, "titulo": "Editar producto"},
    )


# Eliminamos un producto después de confirmar.
@login_required
@permission_required("gestion.delete_producto", raise_exception=True)
def producto_eliminar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == "POST":
        producto.delete()
        return redirect("gestion:productos")

    return render(
        request,
        "gestion/producto_eliminar.html",
        {"producto": producto},
    )



# ============================================================
# DOCUMENTOS
# ============================================================

# Mostramos todos los documentos registrados.
@login_required
@permission_required("gestion.view_documento", raise_exception=True)
def documentos(request):
    lista_documentos = Documento.objects.order_by("-creado")

    return render(
        request,
        "gestion/documentos.html",
        {"documentos": lista_documentos},
    )


# Creamos un documento nuevo.
@login_required
@permission_required("gestion.add_documento", raise_exception=True)
def documento_nuevo(request):
    if request.method == "POST":
        formulario = DocumentoForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:documentos")
    else:
        formulario = DocumentoForm()

    return render(
        request,
        "gestion/documento_formulario.html",
        {"formulario": formulario, "titulo": "Nuevo documento"},
    )


# Editamos un documento existente.
@login_required
@permission_required("gestion.change_documento", raise_exception=True)
def documento_editar(request, documento_id):
    documento = get_object_or_404(Documento, pk=documento_id)

    if request.method == "POST":
        formulario = DocumentoForm(
            request.POST,
            request.FILES,
            instance=documento
        )

        if formulario.is_valid():
            formulario.save()
            return redirect("gestion:documentos")
    else:
        formulario = DocumentoForm(instance=documento)

    return render(
        request,
        "gestion/documento_formulario.html",
        {"formulario": formulario, "titulo": "Editar documento"},
    )


# Eliminamos un documento después de confirmar.
@login_required
@permission_required("gestion.delete_documento", raise_exception=True)
def documento_eliminar(request, documento_id):
    documento = get_object_or_404(Documento, pk=documento_id)

    if request.method == "POST":
        documento.delete()
        return redirect("gestion:documentos")

    return render(
        request,
        "gestion/documento_eliminar.html",
        {"documento": documento},
    )



# Permitimos acceder a un documento únicamente a usuarios autorizados.
@login_required
@permission_required("gestion.view_documento", raise_exception=True)
def documento_archivo(request, documento_id):

    documento = get_object_or_404(Documento, pk=documento_id)

    # Comprobamos que el documento tenga un archivo asociado.
    if not documento.archivo:
        raise Http404("Este documento no tiene ningún archivo.")

    # Abrimos el archivo y lo enviamos como descarga.
    return FileResponse(
        documento.archivo.open("rb"),
        as_attachment=True,
        filename=documento.archivo.name.split("/")[-1],
        content_type="application/octet-stream"
    )
