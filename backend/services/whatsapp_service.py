import logging
import requests
from config import Config

logger = logging.getLogger(__name__)

MIME_TO_EXT = {
    "audio/ogg": ".ogg",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/amr": ".amr",
    "audio/wav": ".wav",
}


def _auth_headers() -> dict:
    token = Config.WHATSAPP_ACCESS_TOKEN
    if not token or token.startswith("your_meta_"):
        raise ValueError("WHATSAPP_ACCESS_TOKEN is missing or still set to the placeholder value.")
    return {"Authorization": f"Bearer {token}"}


def download_media(media_id: str) -> tuple[bytes, str]:
    """Downloads a WhatsApp media file by ID and returns (audio_bytes, filename)."""
    meta_url = f"https://graph.facebook.com/{Config.WHATSAPP_GRAPH_API_VERSION}/{media_id}"

    # Step 1: Fetch the temporary download URL and MIME type from Meta
    meta_resp = requests.get(meta_url, headers=_auth_headers(), timeout=15)
    meta_resp.raise_for_status()
    meta_data = meta_resp.json()

    download_url = meta_data.get("url")
    if not download_url:
        raise ValueError(f"Meta Graph API did not return a download URL for media_id={media_id}")

    # Strip codec suffix like "audio/ogg; codecs=opus" -> "audio/ogg"
    raw_mime = str(meta_data.get("mime_type", "audio/ogg")).split(";")[0].strip().lower()
    ext = MIME_TO_EXT.get(raw_mime, ".ogg")

    # Step 2: Download the actual audio bytes
    file_resp = requests.get(download_url, headers=_auth_headers(), timeout=30)
    file_resp.raise_for_status()

    return file_resp.content, f"whatsapp_{media_id}{ext}"


def send_text_message(to_phone: str, body: str) -> dict:
    """Sends a WhatsApp text reply to the given phone number (E.164 without '+')."""
    phone_id = Config.WHATSAPP_PHONE_NUMBER_ID
    if not phone_id or phone_id.startswith("your_meta_"):
        raise ValueError("WHATSAPP_PHONE_NUMBER_ID is missing or still set to the placeholder value.")

    url = f"https://graph.facebook.com/{Config.WHATSAPP_GRAPH_API_VERSION}/{phone_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {"body": body},
    }

    resp = requests.post(
        url,
        headers={**_auth_headers(), "Content-Type": "application/json"},
        json=payload,
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()