import cloudinary
import cloudinary.uploader
from django.conf import settings

# Explicitly configure cloudinary (in case settings.py doesn't pick it up for manual uploads)
cloudinary.config(
    cloud_name=settings.CLOUDINARY_STORAGE['CLOUD_NAME'],
    api_key=settings.CLOUDINARY_STORAGE['API_KEY'],
    api_secret=settings.CLOUDINARY_STORAGE['API_SECRET'],
    secure=True
)

def upload_image(file, folder="properties/images"):
    """
    Uploads an image to Cloudinary and returns the URL.
    """
    try:
        response = cloudinary.uploader.upload(
            file,
            folder=folder,
            resource_type="image"
        )
        return response.get('secure_url')
    except Exception as e:
        print(f"Cloudinary Image Upload Error: {e}")
        return None

def upload_video(file, folder="properties/videos"):
    """
    Uploads a video to Cloudinary and returns the URL.
    """
    try:
        response = cloudinary.uploader.upload(
            file,
            folder=folder,
            resource_type="video"
        )
        return response.get('secure_url')
    except Exception as e:
        print(f"Cloudinary Video Upload Error: {e}")
        return None

def upload_360_image(file, folder="properties/360_tours"):
    """
    Uploads a 360 degree image to Cloudinary and returns the URL.
    """
    try:
        response = cloudinary.uploader.upload(
            file,
            folder=folder,
            resource_type="image"
        )
        return response.get('secure_url')
    except Exception as e:
        print(f"Cloudinary 360 Image Upload Error: {e}")
        return None
