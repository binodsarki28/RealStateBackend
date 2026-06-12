import os
import firebase_admin
from firebase_admin import credentials, messaging
from django.conf import settings
from .models import FCMDevice, Notification

# Safe Initialization of Firebase Admin SDK
cred_path = os.path.join(settings.BASE_DIR, 'firebase-service-account.json')

if not firebase_admin._apps:
    if os.path.exists(cred_path):
        try:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("Firebase Admin SDK successfully initialized.")
        except Exception as e:
            print(f"Error initializing Firebase Admin SDK: {e}")
    else:
        print(f"WARNING: Firebase credentials not found at {cred_path}. Push notifications will not send.")

def send_push_notification(user, title, body, notification_type, data=None):
    """
    Sends a push notification to all devices registered to a specific user.
    Also logs the notification in the database for the user's in-app Notification Center.
    """
    # 1. Create a local Notification record for the In-App Notification Center
    # Convert data values to strings for FCM compatibility (FCM data payload keys/values must be strings)
    fcm_data = {}
    if data:
        fcm_data = {str(k): str(v) for k, v in data.items()}
    
    Notification.objects.create(
        user=user,
        title=title,
        body=body,
        notification_type=notification_type,
        data=data
    )

    # 2. Get active device tokens for the user
    devices = FCMDevice.objects.filter(user=user)
    tokens = [dev.fcm_token for dev in devices]

    if not tokens:
        return {"status": "success", "message": "No registered devices for this user."}

    # Verify Firebase SDK is initialized before attempting to send
    if not firebase_admin._apps:
        return {"status": "error", "message": "Firebase SDK is not initialized."}

    # 3. Create Multicast message
    # We include both notification (standard popup) and data (custom routing payload)
    message = messaging.MulticastMessage(
        notification=messaging.Notification(
            title=title,
            body=body,
        ),
        data=fcm_data,
        tokens=tokens
    )

    try:
        # Send notifications in batch
        response = messaging.send_multicast(message)
        
        # 4. Clean up invalid/unregistered tokens
        if response.failure_count > 0:
            invalid_indices = []
            for idx, resp in enumerate(response.responses):
                if not resp.success:
                    # Token is no longer valid (e.g. app uninstalled, expired)
                    # We flag it for deletion
                    invalid_indices.append(idx)
            
            if invalid_indices:
                tokens_to_delete = [tokens[i] for i in invalid_indices]
                deleted_count, _ = FCMDevice.objects.filter(fcm_token__in=tokens_to_delete).delete()
                print(f"Cleaned up {deleted_count} expired/invalid FCM device tokens.")

        return {
            "status": "success",
            "success_count": response.success_count,
            "failure_count": response.failure_count
        }

    except Exception as e:
        print(f"Exception during Firebase push sending: {e}")
        return {"status": "error", "message": str(e)}
