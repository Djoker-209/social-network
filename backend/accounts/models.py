import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


def profile_picture_path(instance, filename):
    """
    Keep uploaded images out of the codebase and namespaced per-user,
    e.g. media/profile_pictures/<user_id>/<uuid>.jpg
    This folder is the "images stored separately" piece — in production
    point MEDIA storage at S3 / GCS / Cloudinary instead of local disk.
    """
    ext = filename.split(".")[-1]
    return f"profile_pictures/{instance.id}/{uuid.uuid4().hex}.{ext}"


class User(AbstractUser):
    profile_picture = models.ImageField(
        upload_to=profile_picture_path, blank=True, null=True
    )
    bio = models.CharField(max_length=255, blank=True, default="")

    def __str__(self):
        return self.username
