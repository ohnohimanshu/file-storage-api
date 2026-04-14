import boto3
from botocore.exceptions import ClientError
from django.conf import settings


def get_s3_client():
    """
    Creates and returns a boto3 S3 client.
    boto3 is the official AWS SDK for Python.
    It reads credentials from settings (which reads from .env).
    """
    # Validate that required credentials are configured
    if not settings.AWS_ACCESS_KEY_ID:
        raise ValueError("AWS_ACCESS_KEY_ID is not configured. Check your .env file.")
    if not settings.AWS_SECRET_ACCESS_KEY:
        raise ValueError("AWS_SECRET_ACCESS_KEY is not configured. Check your .env file.")
    if not settings.AWS_BUCKET_NAME:
        raise ValueError("AWS_BUCKET_NAME is not configured. Check your .env file.")
    
    return boto3.client(
        's3',
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_REGION,
    )


def upload_file_to_s3(file_obj, s3_key, content_type):
    """
    Uploads a file to S3.

    s3_key = the path/name inside the bucket
    e.g. "uploads/himanshu/resume.pdf"

    content_type = MIME type of the file
    e.g. "application/pdf", "image/jpeg"
    """
    try:
        client = get_s3_client()
        client.upload_fileobj(
            file_obj,
            settings.AWS_BUCKET_NAME,
            s3_key,
            ExtraArgs={'ContentType': content_type}
        )
        return True, None
    except (ClientError, ValueError) as e:
        # ValueError if credentials are missing, ClientError if S3 operation fails
        return False, str(e)
    except Exception as e:
        # Catch any other unexpected errors
        return False, f"Unexpected error during S3 upload: {str(e)}"


def generate_presigned_url(s3_key, expiry=None):
    """
    Generates a presigned URL for downloading a file.

    Presigned URL = a temporary signed URL that gives access
    to a private S3 file without making it public.
    It expires after `expiry` seconds.
    """
    if expiry is None:
        expiry = settings.AWS_PRESIGNED_URL_EXPIRY

    try:
        client = get_s3_client()
        url = client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': settings.AWS_BUCKET_NAME,
                'Key': s3_key,
            },
            ExpiresIn=expiry
        )
        return url, None
    except (ClientError, ValueError) as e:
        return None, str(e)
    except Exception as e:
        return None, f"Unexpected error generating presigned URL: {str(e)}"


def delete_file_from_s3(s3_key):
    """
    Permanently deletes a file from S3.
    """
    try:
        client = get_s3_client()
        client.delete_object(
            Bucket=settings.AWS_BUCKET_NAME,
            Key=s3_key
        )
        return True, None
    except (ClientError, ValueError) as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error deleting from S3: {str(e)}"


def list_files_in_s3(prefix=''):
    """
    Lists all files in the S3 bucket under a given prefix (like a folder).
    e.g. prefix='uploads/himanshu/' lists only that user's files.
    """
    try:
        client = get_s3_client()
        response = client.list_objects_v2(
            Bucket=settings.AWS_BUCKET_NAME,
            Prefix=prefix
        )
        files = response.get('Contents', [])
        return files, None
    except (ClientError, ValueError) as e:
        return [], str(e)
    except Exception as e:
        return [], f"Unexpected error listing S3 files: {str(e)}"
