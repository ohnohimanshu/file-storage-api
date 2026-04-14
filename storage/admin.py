from django.contrib import admin
from .models import UploadedFile

@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ['original_name', 'file_size_display', 'content_type', 'uploaded_at']
    readonly_fields = ['id', 'uploaded_at']
