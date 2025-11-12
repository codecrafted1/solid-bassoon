import firebase_admin
from firebase_admin import credentials, firestore, storage
from src.config import GOOGLE_APPLICATION_CREDENTIALS, FIREBASE_STORAGE_BUCKET

def init_firebase_app():
    # Initialize Firebase app only once
    if not firebase_admin._apps:
        cred = credentials.ApplicationDefault()  # uses GOOGLE_APPLICATION_CREDENTIALS env var
        firebase_admin.initialize_app(cred, {
            'storageBucket': FIREBASE_STORAGE_BUCKET
        })

def get_firestore_client():
    init_firebase_app()
    return firestore.client()

def get_storage_bucket():
    init_firebase_app()
    return storage.bucket()
