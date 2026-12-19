"""
Firebase Cloud Messaging (FCM) integration for WattWise.
Handles push notifications for:
  - Dispute filed (Tenant -> Landlord)
  - Dispute resolved / bill adjusted (Landlord -> Tenant)
  - ERC / DU rate change alerts (topic broadcast)

Runs safely in fallback (logged/simulated) mode when no Firebase service
account JSON is configured, so local development keeps working seamlessly.
"""
import base64
import json
import logging
from pathlib import Path
from typing import Iterable, Optional

from config import Config

logger = logging.getLogger(__name__)

_firebase_initialized = False
_firebase_available = False
_init_error: Optional[str] = None
_resolved_project_id: Optional[str] = None

try:
    import firebase_admin
    from firebase_admin import credentials, messaging
except ImportError:  # pragma: no cover
    firebase_admin = None
    credentials = None
    messaging = None


def init_firebase() -> bool:
    """Initialize Firebase Admin SDK once if credentials exist."""
    global _firebase_initialized, _firebase_available, _init_error, _resolved_project_id

    if _firebase_initialized:
        return _firebase_available

    _firebase_initialized = True

    if firebase_admin is None:
        _init_error = "firebase-admin package is not installed."
        logger.warning(_init_error)
        return False

    # Option 1: Direct JSON or Base64-encoded JSON in FIREBASE_CREDENTIALS_JSON env var
    cred_json = (Config.FIREBASE_CREDENTIALS_JSON or "").strip()
    if cred_json:
        try:
            if not cred_json.startswith("{"):
                cred_json = base64.b64decode(cred_json).decode("utf-8")
            info = json.loads(cred_json)
            if not firebase_admin._apps:
                cred = credentials.Certificate(info)
                firebase_admin.initialize_app(cred)
            _resolved_project_id = info.get("project_id") or Config.FIREBASE_PROJECT_ID or None
            _firebase_available = True
            _init_error = None
            logger.info("Firebase Admin SDK initialized from FIREBASE_CREDENTIALS_JSON.")
            return True
        except Exception as exc:
            _init_error = f"Firebase JSON initialization failed: {exc}"
            logger.error(_init_error)
            return False

    # Option 2: File path (check configured path, app root, and /etc/secrets)
    cred_path = Config.FIREBASE_CREDENTIALS_PATH
    if not cred_path:
        _init_error = "FIREBASE_CREDENTIALS_PATH is not set in .env."
        return False

    candidates = [
        Path(cred_path),
        Path(Path(cred_path).name),
        Path("/etc/secrets") / Path(cred_path).name,
    ]
    resolved = next((p for p in candidates if p.exists()), None)
    if resolved is None:
        _init_error = f"Firebase credentials file not found: {cred_path}"
        logger.warning(_init_error)
        return False

    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(str(resolved))
            firebase_admin.initialize_app(cred)
        try:
            _resolved_project_id = (
                json.loads(resolved.read_text(encoding="utf-8")).get("project_id")
                or Config.FIREBASE_PROJECT_ID
                or None
            )
        except Exception:
            _resolved_project_id = Config.FIREBASE_PROJECT_ID or None
        _firebase_available = True
        _init_error = None
        logger.info("Firebase Admin SDK initialized successfully from %s.", resolved)
        return True
    except Exception as exc:
        _init_error = f"Firebase initialization failed: {exc}"
        logger.error(_init_error)
        return False


def get_firebase_status() -> dict:
    """Return status metadata for the UI / health endpoint."""
    configured = init_firebase()
    web_configured = all([
        Config.FIREBASE_API_KEY,
        Config.FIREBASE_PROJECT_ID,
        Config.FIREBASE_MESSAGING_SENDER_ID,
        Config.FIREBASE_APP_ID,
        Config.FIREBASE_VAPID_KEY,
    ])
    return {
        "admin_ready": configured,
        "web_ready": web_configured,
        "project_id": _resolved_project_id or Config.FIREBASE_PROJECT_ID or None,
        "mode": "live" if configured else "simulated",
        "message": (
            "Firebase Cloud Messaging is live."
            if configured
            else (_init_error or "Running in simulated notification mode (no credentials).")
        ),
    }


def get_web_config() -> dict:
    """Public Firebase web config passed to the browser SDK."""
    return {
        "apiKey": Config.FIREBASE_API_KEY,
        "authDomain": Config.FIREBASE_AUTH_DOMAIN,
        "projectId": Config.FIREBASE_PROJECT_ID,
        "storageBucket": Config.FIREBASE_STORAGE_BUCKET,
        "messagingSenderId": Config.FIREBASE_MESSAGING_SENDER_ID,
        "appId": Config.FIREBASE_APP_ID,
        "vapidKey": Config.FIREBASE_VAPID_KEY,
    }


def send_to_tokens(
    tokens: Iterable[str],
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> dict:
    """Send a push notification to one or more FCM device tokens."""
    token_list = [t for t in tokens if t]
    if not token_list:
        return {"sent": 0, "failed": 0, "mode": "skipped", "detail": "No device tokens registered."}

    if not init_firebase():
        logger.info("[SIMULATED FCM] To %d token(s) | %s: %s", len(token_list), title, body)
        return {
            "sent": 0,
            "failed": 0,
            "simulated": len(token_list),
            "mode": "simulated",
            "detail": _init_error or "Firebase Admin not configured.",
        }

    str_data = {str(k): str(v) for k, v in (data or {}).items()}
    message = messaging.MulticastMessage(
        notification=messaging.Notification(title=title, body=body),
        data=str_data,
        tokens=token_list,
    )
    response = messaging.send_each_for_multicast(message)
    return {
        "sent": response.success_count,
        "failed": response.failure_count,
        "mode": "live",
        "detail": f"Delivered to {response.success_count}/{len(token_list)} device(s).",
    }


def send_to_topic(
    topic: str,
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> dict:
    """Broadcast a push notification to an FCM topic (e.g., 'rate_alerts')."""
    if not init_firebase():
        logger.info("[SIMULATED FCM] Topic '%s' | %s: %s", topic, title, body)
        return {
            "sent": 0,
            "mode": "simulated",
            "detail": _init_error or "Firebase Admin not configured.",
        }

    str_data = {str(k): str(v) for k, v in (data or {}).items()}
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        data=str_data,
        topic=topic,
    )
    message_id = messaging.send(message)
    return {"sent": 1, "mode": "live", "message_id": message_id}
