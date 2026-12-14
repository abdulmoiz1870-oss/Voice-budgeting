from flask import Blueprint, jsonify

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/transactions", methods=["GET", "POST"])
def handle_transactions():
    return jsonify({"message": "Transactions endpoint not implemented yet"}), 501


@transactions_bp.route("/transactions/<transaction_id>", methods=["PUT", "DELETE"])
def handle_single_transaction(transaction_id):
    return jsonify({"message": f"Transaction {transaction_id} handler not implemented yet"}), 501


@transactions_bp.route("/profile/whatsapp", methods=["PUT"])
def link_whatsapp_number():
    return jsonify({"message": "WhatsApp number linking not implemented yet"}), 501