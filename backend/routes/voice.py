import os
from flask import Blueprint, jsonify, request
from config import Config
from services.asr_service import ALLOWED_AUDIO_EXTENSIONS, transcribe_audio
from services.nlu_service import extract_transaction

voice_bp = Blueprint("voice", __name__)


@voice_bp.route("/parse", methods=["POST"])
def parse_voice():
    """Accepts an audio file (mic or upload), runs Stage 1 + Stage 2 AI, returns preview JSON."""
    audio_file = request.files.get("audio") or request.files.get("file")
    if not audio_file or not audio_file.filename:
        return jsonify({"error": "No audio file provided. Send it under form field 'audio'."}), 400

    _, ext = os.path.splitext(audio_file.filename.lower())
    if ext and ext not in ALLOWED_AUDIO_EXTENSIONS:
        return jsonify({
            "error": f"Unsupported audio format '{ext}'. Supported: {', '.join(sorted(ALLOWED_AUDIO_EXTENSIONS))}"
        }), 400

    source = request.form.get("source", "upload").strip().lower()
    if source not in ("mic", "upload"):
        source = "upload"

    try:
        audio_bytes = audio_file.read()
        transcript = transcribe_audio(audio_bytes, filename=audio_file.filename)
        result = extract_transaction(transcript)
        result["source"] = source
        return jsonify(result), 200
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception as err:
        return jsonify({"error": f"AI pipeline failed: {str(err)}"}), 502


@voice_bp.route("/parse-text", methods=["POST"])
def parse_text():
    """Tests Stage 2 (NLU) directly with text input (useful for QA and evaluation)."""
    payload = request.get_json(silent=True) or {}
    transcript = str(payload.get("transcript", "")).strip()

    if not transcript:
        return jsonify({"error": "Provide a non-empty 'transcript' string in JSON body."}), 400

    try:
        result = extract_transaction(transcript)
        result["source"] = "manual"
        return jsonify(result), 200
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    except Exception as err:
        return jsonify({"error": f"NLU extraction failed: {str(err)}"}), 502