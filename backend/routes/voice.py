from flask import Blueprint, jsonify

voice_bp = Blueprint("voice", __name__)


@voice_bp.route("/parse", methods=["POST"])
def parse_voice():
    return jsonify({"message": "Voice AI parsing endpoint not implemented yet"}), 501