import uuid
from django.db import models


class UploadedFile(models.Model):
    """
    Stores metadata about each uploaded file.
    The actual file lives in S3 — we only store info about it here.
    This is the correct pattern: DB for metadata, S3 for files.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # UUID = unique ID that's hard to guess (safer than 1, 2, 3...)

    original_name = models.CharField(max_length=255)   # original filename user uploaded
    s3_key = models.CharField(max_length=500)           # path inside the S3 bucket
    file_size = models.BigIntegerField()                # size in bytes
    content_type = models.CharField(max_length=100)     # MIME type e.g. "image/jpeg"
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.original_name} ({self.file_size_display})"

    @property
    def file_size_display(self):
        """Human-readable file size e.g. '2.4 MB'"""
        size = self.file_size
        if size < 1024:
            return f"{size} B"
        elif size < 1024 ** 2:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 ** 3:
            return f"{size / (1024 ** 2):.1f} MB"
        return f"{size / (1024 ** 3):.1f} GB"
