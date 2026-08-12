from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render, get_object_or_404

from .models import Photo
from .validators import validate_is_real_image


@login_required
def gallery_view(request):
    photos = Photo.objects.select_related("uploaded_by").all()
    return render(request, "gallery/gallery.html", {"photos": photos})


@login_required
def upload_view(request):
    if request.method == "POST":
        files = request.FILES.getlist("images")

        if not files:
            messages.error(request, "Please choose at least one image.")
            return render(request, "gallery/upload.html")

        caption = request.POST.get("caption", "").strip()
        added, rejected = 0, []

        for f in files:
            try:
                validate_is_real_image(f)
            except ValidationError as e:
                rejected.append(" ".join(e.messages))
                continue
            Photo.objects.create(image=f, caption=caption, uploaded_by=request.user)
            added += 1

        if added:
            messages.success(request, f"Uploaded {added} photo{'s' if added != 1 else ''}.")
        for reason in rejected:
            messages.error(request, reason)

        if added and not rejected:
            return redirect("gallery")
        return render(request, "gallery/upload.html")

    return render(request, "gallery/upload.html")


@login_required
def delete_view(request, pk):
    photo = get_object_or_404(Photo, pk=pk)
    if request.method == "POST":
        photo.image.delete(save=False)
        photo.delete()
    return redirect("gallery")
