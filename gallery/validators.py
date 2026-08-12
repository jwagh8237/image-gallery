from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp", "bmp", "heic", "heif"}


def validate_is_real_image(file):
    """
    Rejects anything that isn't a genuine, openable image - blocks disguised
    files (e.g. a .exe renamed to .jpg) as well as corrupt uploads.
    """
    ext = file.name.rsplit(".", 1)[-1].lower() if "." in file.name else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"'{file.name}' isn't an accepted image type.")

    try:
        file.seek(0)
        Image.open(file).verify()
    except (UnidentifiedImageError, OSError):
        raise ValidationError(f"'{file.name}' isn't a valid image file.")
    finally:
        file.seek(0)
