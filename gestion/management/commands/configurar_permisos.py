
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Group, Permission
from django.db import transaction


# Modelos que tendrán permisos completos para Administrador.
MODELOS_COMPLETOS = [
    "cliente",
    "proveedor",
    "producto",
    "documento",
    "categoria",
    "marca",
    "productoimagen",
    "productoproveedor",
]

# Modelos principales que podrá gestionar Empleado.
MODELOS_EMPLEADO = [
    "cliente",
    "proveedor",
    "producto",
    "documento",
]

# Todos los modelos que podrá consultar el grupo Consulta.
MODELOS_CONSULTA = [
    "cliente",
    "proveedor",
    "producto",
    "documento",
    "categoria",
    "marca",
    "productoimagen",
    "productoproveedor",
]


def obtener_permisos(modelos, acciones):
    """
    Obtiene los permisos de Django correspondientes
    a los modelos y acciones indicados.
    """
    permisos = []

    for modelo in modelos:
        for accion in acciones:
            codename = f"{accion}_{modelo}"

            try:
                permiso = Permission.objects.get(
                    content_type__app_label="gestion",
                    codename=codename
                )
                permisos.append(permiso)

            except Permission.DoesNotExist:
                raise CommandError(
                    f"No se ha encontrado el permiso: {codename}. "
                    "Comprueba que las migraciones estén aplicadas."
                )

    return permisos


class Command(BaseCommand):
    help = "Crea y configura los grupos y permisos de OneNova."

    @transaction.atomic
    def handle(self, *args, **options):

        configuracion = {
            "Administrador": (
                MODELOS_COMPLETOS,
                ["add", "view", "change", "delete"]
            ),
            "Empleado": (
                MODELOS_EMPLEADO,
                ["add", "view", "change"]
            ),
            "Consulta": (
                MODELOS_CONSULTA,
                ["view"]
            ),
        }

        for nombre_grupo, (modelos, acciones) in configuracion.items():

            grupo, creado = Group.objects.get_or_create(
                name=nombre_grupo
            )

            permisos = obtener_permisos(modelos, acciones)

            # Actualiza los permisos sin duplicar asignaciones.
            grupo.permissions.set(permisos)

            estado = "creado" if creado else "actualizado"

            self.stdout.write(
                self.style.SUCCESS(
                    f"Grupo {nombre_grupo}: {estado} "
                    f"({len(permisos)} permisos)"
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Configuración de permisos de OneNova completada."
            )
        )
