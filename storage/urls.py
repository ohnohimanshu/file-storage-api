from django.urls import path
from .views import (
    UploadFileView,
    ListFilesView,
    DownloadFileView,
    ShareFileView,
    DeleteFileView,
)

urlpatterns = [
    path('upload/',                    UploadFileView.as_view(),  name='upload'),    # POST - upload file
    path('files/',                     ListFilesView.as_view(),   name='list'),      # GET  - list all files
    path('download/<uuid:file_id>/',   DownloadFileView.as_view(),name='download'),  # GET  - get download link
    path('share/<uuid:file_id>/',      ShareFileView.as_view(),   name='share'),     # GET  - get 24hr share link
    path('delete/<uuid:file_id>/',     DeleteFileView.as_view(),  name='delete'),    # DELETE - delete file
]
