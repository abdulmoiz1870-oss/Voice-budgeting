from flask import Blueprint, jsonify

whatsapp_bp = Blueprint("whatsapp", __name__)


@whatsapp_bp.route("/whatsapp", methods=["GET", "POST"])
def whatsapp_webhook():
    return jsonify({"message": "WhatsApp webhook not implemented yet"}), 501