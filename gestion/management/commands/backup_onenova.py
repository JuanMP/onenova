
import hashlib
import shutil
import sqlite3

from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):

    help = "Realiza y verifica una copia de seguridad de OneNova."

    def handle(self, *args, **options):

        # -------------------------------------------------
        # 1. PREPARAR LA UBICACIÓN DE LA COPIA
        # -------------------------------------------------

        backup_root = settings.BACKUP_ROOT

        fecha = datetime.now().strftime("%Y-%m-%d_%H%M%S")

        backup_dir = backup_root / fecha

        database_dir = backup_dir / "database"
        media_dir = backup_dir / "media"

        try:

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

            self.stdout.write(
                "Base de datos copiada correctamente."
            )

            # -------------------------------------------------
            # 5. VERIFICAR LA INTEGRIDAD DE SQLITE
            # -------------------------------------------------

            verification_connection = sqlite3.connect(
                str(database_backup)
            )

            try:
                result = verification_connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone()

                if result[0] != "ok":
                    raise CommandError(
                        f"Error de integridad SQLite: {result[0]}"
                    )

            finally:
                verification_connection.close()

            self.stdout.write(
                self.style.SUCCESS(
                    "Integridad de la base de datos verificada."
                )
            )

            # -------------------------------------------------
            # 6. COPIAR LOS ARCHIVOS MULTIMEDIA
            # -------------------------------------------------

            media_source = Path(settings.MEDIA_ROOT)

            if media_source.exists():

                shutil.copytree(
                    media_source,
                    media_dir,
                    dirs_exist_ok=True
                )

            # -------------------------------------------------
            # 7. VERIFICAR LOS ARCHIVOS MULTIMEDIA
            # -------------------------------------------------

            archivos_originales = sorted(
                archivo.relative_to(media_source)
                for archivo in media_source.rglob("*")
                if archivo.is_file()
            ) if media_source.exists() else []

            archivos_copiados = sorted(
                archivo.relative_to(media_dir)
                for archivo in media_dir.rglob("*")
                if archivo.is_file()
            )

            if archivos_originales != archivos_copiados:
                raise CommandError(
                    "La estructura de archivos multimedia no coincide."
                )

            def calcular_hash(ruta):

                sha256 = hashlib.sha256()

                with open(ruta, "rb") as archivo:
                    for bloque in iter(
                        lambda: archivo.read(1024 * 1024),
                        b""
                    ):
                        sha256.update(bloque)

                return sha256.hexdigest()

            for archivo_relativo in archivos_originales:

                original = media_source / archivo_relativo
                copia = media_dir / archivo_relativo

                if calcular_hash(original) != calcular_hash(copia):
                    raise CommandError(
                        f"El archivo no coincide: {archivo_relativo}"
                    )

            self.stdout.write(
                self.style.SUCCESS(
                    f"Archivos multimedia verificados: {len(archivos_copiados)}."
                )
            )

            # -------------------------------------------------
            # 8. MOSTRAR EL RESULTADO FINAL
            # -------------------------------------------------

            self.stdout.write("")
            self.stdout.write(
                self.style.SUCCESS(
                    "Copia de seguridad completada y verificada correctamente."
                )
            )

            self.stdout.write(
                f"Ubicación: {backup_dir}"
            )

        except Exception as error:

            # -------------------------------------------------
            # 9. ELIMINAR LA COPIA SI SE PRODUCE ALGÚN ERROR
            # -------------------------------------------------

            shutil.rmtree(
                backup_dir,
                ignore_errors=True
            )

            if isinstance(error, CommandError):
                raise

            raise CommandError(
                f"No se pudo completar la copia: {error}"
            )
