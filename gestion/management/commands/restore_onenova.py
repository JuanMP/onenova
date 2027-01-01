
import hashlib
import shutil
import sqlite3
import tempfile
import uuid

from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections


class Command(BaseCommand):
    help = "Valida y restaura una copia de seguridad de OneNova."

    def add_arguments(self, parser):
        parser.add_argument(
            "backup_path",
            type=str,
            help="Ruta de la carpeta de la copia de seguridad."
        )
        parser.add_argument(
            "--yes",
            action="store_true",
            help="Confirma la restauración sin solicitar confirmación."
        )

    def handle(self, *args, **options):
        backup_dir = Path(options["backup_path"]).resolve()

        database_path = Path(
            settings.DATABASES["default"]["NAME"]
        ).resolve()

        media_path = Path(settings.MEDIA_ROOT).resolve()
        backup_root = Path(settings.BACKUP_ROOT).resolve()

        source_database = backup_dir / "database" / "db.sqlite3"
        source_media = backup_dir / "media"

        # 1. Validar la copia seleccionada.
        if not backup_dir.is_dir():
            raise CommandError("No se encuentra la copia seleccionada.")

        if not source_database.is_file():
            raise CommandError("La copia no contiene db.sqlite3.")

        if not source_media.is_dir():
            raise CommandError("La copia no contiene la carpeta media.")

        if not database_path.parent.is_dir():
            raise CommandError("No existe la carpeta de la base de datos.")

        if backup_dir == database_path.parent:
            raise CommandError("La ruta de la copia no es válida.")

        if backup_dir == media_path:
            raise CommandError("La copia no puede estar dentro de media.")

        # 2. Comprobar la integridad de la base de datos de origen.
        self.verify_database(source_database)

        # 3. Solicitar confirmación.
        self.stdout.write("")
        self.stdout.write(
            self.style.WARNING(
                "ATENCIÓN: esta operación sustituirá la base de datos "
                "y los archivos multimedia actuales."
            )
        )
        self.stdout.write(f"Base de datos: {database_path}")
        self.stdout.write(f"Multimedia: {media_path}")
        self.stdout.write(f"Copia seleccionada: {backup_dir}")
        self.stdout.write("")

        if not options["yes"]:
            try:
                confirmation = input(
                    "¿Quieres continuar? Escribe RESTAURAR para confirmar: "
                )
            except EOFError:
                raise CommandError("No se pudo obtener la confirmación.")

            if confirmation != "RESTAURAR":
                self.stdout.write("Restauración cancelada.")
                return

        # 4. Preparar nombres temporales únicos.
        token = uuid.uuid4().hex
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")

        pre_restore = backup_root / f"pre_restore_{timestamp}_{token[:8]}"

        staging_dir = None
        staged_database = None
        staged_media = None

        rollback_database = database_path.with_name(
            f"{database_path.name}.rollback_{token}"
        )

        rollback_media = media_path.with_name(
            f"{media_path.name}.rollback_{token}"
        )

        database_moved = False
        media_moved = False
        new_database_installed = False
        new_media_installed = False

        try:
            # 5. Cerrar conexiones Django.
            connections.close_all()

            # Evitar sustituir una base de datos con archivos WAL activos.
            wal_path = Path(str(database_path) + "-wal")
            shm_path = Path(str(database_path) + "-shm")

            if wal_path.exists() or shm_path.exists():
                raise CommandError(
                    "Se han encontrado archivos auxiliares WAL/SHM. "
                    "No se realizará la restauración para evitar "
                    "daños en la base de datos."
                )

            if not database_path.is_file():
                raise CommandError(
                    "No se encuentra la base de datos actual."
                )

            # 6. Crear una copia de seguridad de la instalación actual.
            pre_restore.mkdir(parents=True, exist_ok=False)

            (pre_restore / "database").mkdir()
            (pre_restore / "media").mkdir()

            self.copy_database(
                database_path,
                pre_restore / "database" / "db.sqlite3"
            )

            if media_path.is_dir():
                shutil.copytree(
                    media_path,
                    pre_restore / "media",
                    dirs_exist_ok=True
                )

            self.verify_database(
                pre_restore / "database" / "db.sqlite3"
            )

            self.verify_media(
                media_path if media_path.is_dir() else None,
                pre_restore / "media"
            )

            # 7. Preparar los archivos nuevos en el mismo volumen
            # que sus destinos para facilitar los cambios de nombre.
            staging_dir = Path(
                tempfile.mkdtemp(
                    prefix=f".onenova_restore_{token}_",
                    dir=str(database_path.parent)
                )
            )

            staged_database = staging_dir / "db.sqlite3"
            staged_media = staging_dir / "media"

            self.copy_database(source_database, staged_database)

            self.verify_database(staged_database)

            shutil.copytree(source_media, staged_media)

            self.verify_media(source_media, staged_media)

            # 8. Sustituir primero los archivos multimedia.
            if media_path.exists():
                media_path.rename(rollback_media)
                media_moved = True

            staged_media.rename(media_path)
            new_media_installed = True

            # 9. Sustituir la base de datos.
            database_path.replace(rollback_database)
            database_moved = True

            staged_database.replace(database_path)
            new_database_installed = True

            # 10. Comprobación final.
            self.verify_database(database_path)
            self.verify_media(source_media, media_path)

            self.stdout.write("")
            self.stdout.write(
                self.style.SUCCESS(
                    "Restauración completada y verificada correctamente."
                )
            )
            self.stdout.write(f"Base de datos: {database_path}")
            self.stdout.write(f"Multimedia: {media_path}")
            self.stdout.write(
                f"Copia previa a la restauración: {pre_restore}"
            )

        except Exception as error:
            self.stderr.write("")
            self.stderr.write(
                self.style.ERROR(
                    f"Ha ocurrido un error durante la restauración: {error}"
                )
            )

            # 11. Intentar recuperar los archivos anteriores.
            try:
                connections.close_all()

                if new_database_installed and database_path.exists():
                    database_path.unlink()

                if database_moved and rollback_database.exists():
                    rollback_database.replace(database_path)

                if new_media_installed and media_path.exists():
                    shutil.rmtree(media_path)

                if media_moved and rollback_media.exists():
                    rollback_media.rename(media_path)

                self.stderr.write(
                    self.style.SUCCESS(
                        "Se ha intentado recuperar la instalación anterior."
                    )
                )

            except Exception as rollback_error:
                raise CommandError(
                    "ATENCIÓN: también ha fallado la recuperación "
                    f"automática: {rollback_error}. "
                    f"Conserva la copia previa: {pre_restore}"
                ) from rollback_error

            raise CommandError(
                "Restauración cancelada. Revisa la instalación y "
                f"conserva la copia previa: {pre_restore}"
            ) from error

        finally:
            if staging_dir and staging_dir.exists():
                shutil.rmtree(staging_dir, ignore_errors=True)

        # La copia previa se conserva deliberadamente.
        # No se eliminan los datos anteriores al proceso.

    def copy_database(self, source, destination):
        source_connection = sqlite3.connect(str(source))
        destination_connection = sqlite3.connect(str(destination))

        try:
            source_connection.backup(destination_connection)
        finally:
            destination_connection.close()
            source_connection.close()

    def verify_database(self, database):
        connection = sqlite3.connect(str(database))

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()

            if not result or result[0] != "ok":
                raise CommandError(
                    f"Base de datos no válida: {result}"
                )
        finally:
            connection.close()

    def hash_file(self, path):
        digest = hashlib.sha256()

        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)

        return digest.hexdigest()

    def verify_media(self, source, destination):
        source_files = {}

        if source and source.is_dir():
            source_files = {
                str(file.relative_to(source)): self.hash_file(file)
                for file in source.rglob("*")
                if file.is_file()
            }

        destination_files = {
            str(file.relative_to(destination)): self.hash_file(file)
            for file in destination.rglob("*")
            if file.is_file()
        }

        if source_files != destination_files:
            raise CommandError(
                "La comprobación de archivos multimedia no ha coincidido."
            )
