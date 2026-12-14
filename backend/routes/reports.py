from flask import Blueprint, jsonify

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/summary", methods=["GET"])
def get_summary():
    return jsonify({"message": "Reports summary endpoint not implemented yet"}), 501