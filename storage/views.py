import os
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from .models import UploadedFile
from .s3_service import (
    upload_file_to_s3,
    generate_presigned_url,
    delete_file_from_s3,
)


class UploadFileView(APIView):
    """
    POST /api/upload/
    Upload a file → saves to S3, stores metadata in DB
    """
    parser_classes = [MultiPartParser, FormParser]
    # MultiPartParser handles file uploads (multipart/form-data)

    def post(self, request):
        file = request.FILES.get('file')

        if not file:
            return Response(
                {'error': 'No file provided. Send file in form-data with key "file"'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check file size
        if file.size > settings.MAX_UPLOAD_SIZE:
            return Response(
                {'error': f'File too large. Maximum size is 50MB.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Build S3 key — like a file path inside the bucket
        # e.g. "uploads/resume.pdf" or "uploads/photo.jpg"
        file_extension = os.path.splitext(file.name)[1]
        s3_key = f"uploads/{file.name}"

        # Upload to S3
        success, error = upload_file_to_s3(file, s3_key, file.content_type)

        if not success:
            return Response(
                {'error': f'Failed to upload to S3: {error}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Save metadata to database
        uploaded_file = UploadedFile.objects.create(
            original_name=file.name,
            s3_key=s3_key,
            file_size=file.size,
            content_type=file.content_type,
        )

        return Response({
            'message': 'File uploaded successfully',
            'file_id': str(uploaded_file.id),
            'file_name': uploaded_file.original_name,
            'file_size': uploaded_file.file_size_display,
            'uploaded_at': uploaded_file.uploaded_at,
        }, status=status.HTTP_201_CREATED)


class ListFilesView(APIView):
    """
    GET /api/files/
    List all uploaded files with metadata
    """
    def get(self, request):
        files = UploadedFile.objects.all().order_by('-uploaded_at')

        data = [{
            'file_id': str(f.id),
            'file_name': f.original_name,
            'file_size': f.file_size_display,
            'content_type': f.content_type,
            'uploaded_at': f.uploaded_at,
        } for f in files]

        return Response({
            'total_files': len(data),
            'files': data
        })


class DownloadFileView(APIView):
    """
    GET /api/download/<file_id>/
    Returns a presigned S3 URL valid for 1 hour.
    User clicks the link to download directly from S3.
    """
    def get(self, request, file_id):
        try:
            file_obj = UploadedFile.objects.get(id=file_id)
        except UploadedFile.DoesNotExist:
            return Response(
                {'error': 'File not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Generate a presigned URL — expires in 1 hour
        url, error = generate_presigned_url(
            file_obj.s3_key,
            expiry=settings.AWS_PRESIGNED_URL_EXPIRY
        )

        if not url:
            return Response(
                {'error': f'Could not generate download URL: {error}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response({
            'file_name': file_obj.original_name,
            'download_url': url,
            'expires_in': '1 hour',
            'message': 'Click download_url to download the file directly from S3'
        })


class ShareFileView(APIView):
    """
    GET /api/share/<file_id>/
    Returns a presigned URL valid for 24 hours — for sharing with others.
    Same as download but longer expiry and meant for sharing.
    """
    def get(self, request, file_id):
        try:
            file_obj = UploadedFile.objects.get(id=file_id)
        except UploadedFile.DoesNotExist:
            return Response(
                {'error': 'File not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # 24 hour presigned URL
        url, error = generate_presigned_url(
            file_obj.s3_key,
            expiry=settings.AWS_SHARE_URL_EXPIRY
        )

        if not url:
            return Response(
                {'error': f'Could not generate share URL: {error}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response({
            'file_name': file_obj.original_name,
            'share_url': url,
            'expires_in': '24 hours',
            'message': 'Share this link. It will expire in 24 hours.'
        })


class DeleteFileView(APIView):
    """
    DELETE /api/delete/<file_id>/
    Deletes file from S3 AND removes record from database.
    """
    def delete(self, request, file_id):
        try:
            file_obj = UploadedFile.objects.get(id=file_id)
        except UploadedFile.DoesNotExist:
            return Response(
                {'error': 'File not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Step 1: Delete from S3
        success, error = delete_file_from_s3(file_obj.s3_key)

        if not success:
            return Response(
                {'error': f'Failed to delete from S3: {error}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Step 2: Delete from database
        file_name = file_obj.original_name
        file_obj.delete()

        return Response({
            'message': f'"{file_name}" deleted successfully from S3 and database.'
        })
