from django.urls import path
from . import views

urlpatterns = [
    path("", views.gallery_view, name="gallery"),
    path("upload/", views.upload_view, name="upload"),
    path("delete/<int:pk>/", views.delete_view, name="delete"),
]
