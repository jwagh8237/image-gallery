"""
Scans MEDIA_ROOT for image files that were pasted in manually (outside the
website) and creates gallery entries for them, so they show up on the site.

Run:  python manage.py import_existing_photos
"""
import shutil
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from gallery.models import Photo
from gallery.validators import ALLOWED_EXTENSIONS, validate_is_real_image


class Command(BaseCommand):
    help = "Import images that were manually copied into the media folder"

    def add_arguments(self, parser):
        parser.add_argument(
            "--user",
            type=str,
            help="Username to credit these photos to (defaults to the first "
                 "superuser, or the first account found).",
        )

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        media_root.mkdir(parents=True, exist_ok=True)

        # Pick who these imported photos are attributed to.
        if options["user"]:
            try:
                user = User.objects.get(username=options["user"])
            except User.DoesNotExist:
                raise CommandError(f"No user named '{options['user']}'. Run manage.py add_family first.")
        else:
            user = User.objects.filter(is_superuser=True).first() or User.objects.first()
            if not user:
                raise CommandError("No accounts exist yet. Run 'python manage.py add_family' first.")

        # Files Django already knows about (already-uploaded, tracked photos)
        known_paths = {p.image.name for p in Photo.objects.all()}

        imported, skipped, rejected = 0, 0, []
        uploads_dir = (media_root / "uploads").resolve()

        # Snapshot the file list BEFORE writing anything - otherwise the new
        # files we create below (inside uploads/) would get picked up by
        # this same scan and double-imported.
        candidate_paths = [p for p in media_root.rglob("*") if p.is_file()]

        for path in candidate_paths:
            # Skip files already inside the managed uploads/ folder - those
            # were uploaded through the site already and are tracked in the DB.
            if uploads_dir in path.resolve().parents:
                continue
            ext = path.suffix.lower().lstrip(".")
            if ext not in ALLOWED_EXTENSIONS:
                continue

            rel_path = str(path.relative_to(media_root)).replace("\\", "/")
            if rel_path in known_paths:
                skipped += 1
                continue

            # Validate it's really an image, and import it in place under
            # uploads/, matching what the site normally does.
            with open(path, "rb") as fh:
                django_file = File(fh, name=path.name)
                try:
                    validate_is_real_image(django_file)
                except ValidationError as e:
                    rejected.append(f"{path.name}: {e}")
                    continue

                photo = Photo(caption="", uploaded_by=user)
                photo.image.save(path.name, django_file, save=True)
                imported += 1

            # Remove the original loose file now that it's safely stored
            # under uploads/ with a tracked DB record (avoids duplicates).
            try:
                if path.resolve() != (media_root / photo.image.name).resolve():
                    path.unlink()
            except OSError:
                pass

        self.stdout.write(self.style.SUCCESS(f"Imported {imported} photo(s) as '{user.username}'."))
        if skipped:
            self.stdout.write(f"Skipped {skipped} file(s) already in the gallery.")
        for reason in rejected:
            self.stdout.write(self.style.WARNING(f"Rejected: {reason}"))
