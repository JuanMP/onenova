
import shutil
import sqlite3

from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):

    help = "Realiza una copia de seguridad de OneNova."

    def handle(self, *args, **options):

        # -------------------------------------------------
        # 1. PREPARAR LA UBICACIÓN DE LA COPIA
        # -------------------------------------------------

        backup_root = settings.BACKUP_ROOT

        fecha = datetime.now().strftime("%Y-%m-%d_%H%M%S")

        backup_dir = backup_root / fecha

        database_dir = backup_dir / "database"
        media_dir = backup_dir / "media"

        # -------------------------------------------------
        # 2. COMPROBAR QUE EXISTE LA BASE DE DATOS
        # -------------------------------------------------

        database_path = Path(
            settings.DATABASES["default"]["NAME"]
        )

        if not database_path.exists():
            raise CommandError(
                "No se encuentra la base de datos de OneNova."
            )

        # -------------------------------------------------
        # 3. CREAR LAS CARPETAS DE LA COPIA
        # -------------------------------------------------

        try:

            backup_dir.mkdir(parents=True, exist_ok=False)

            database_dir.mkdir()
            media_dir.mkdir()

            # -------------------------------------------------
            # 4. COPIAR LA BASE DE DATOS SQLITE
            # -------------------------------------------------

            database_backup = database_dir / "db.sqlite3"

            source_connection = sqlite3.connect(
                str(database_path)
            )

            destination_connection = sqlite3.connect(
                str(database_backup)
            )

            try:
                source_connection.backup(
                    destination_connection
                )
            finally:
                destination_connection.close()
                source_connection.close()

            # -------------------------------------------------
            # 5. COPIAR LOS ARCHIVOS MULTIMEDIA
            # -------------------------------------------------

            media_source = Path(settings.MEDIA_ROOT)

            if media_source.exists():

                shutil.copytree(
                    media_source,
                    media_dir,
                    dirs_exist_ok=True
                )

            # -------------------------------------------------
            # 6. MOSTRAR EL RESULTADO
            # -------------------------------------------------

            self.stdout.write(
                self.style.SUCCESS(
                    "Copia de seguridad completada correctamente."
                )
            )

            self.stdout.write(
                f"Ubicación: {backup_dir}"
            )

        except Exception as error:

            # Si algo falla, eliminamos la copia incompleta.
            shutil.rmtree(
                backup_dir,
                ignore_errors=True
            )

            raise CommandError(
                f"No se pudo completar la copia: {error}"
            )
