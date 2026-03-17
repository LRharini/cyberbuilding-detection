"""
api/routes.py - Core API endpoints for prediction, history, and analytics
All endpoints are protected by JWT authentication.
"""
import json
from flask import Blueprint, request, jsonify

from auth.routes import token_required, admin_required
from models.model_manager import predict as model_predict
from database.db import (
    save_message, get_user_messages,
    get_user_analytics, get_all_messages_admin
)

api_bp = Blueprint('api', __name__)


# ── POST /predict ─────────────────────────────────────────────────────────────
@api_bp.route('/predict', methods=['POST'])
@token_required
def predict(current_user):
    """
    Analyze a text message for cyberbullying.
    Request body: { "text": str, "mode": "fast" | "accurate" }
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400

    text = data.get('text', '').strip()
    mode = data.get('mode', 'fast').lower()

    if not text:
        return jsonify({'error': 'Text field is required and cannot be empty'}), 400

    if len(text) > 5000:
        return jsonify({'error': 'Text is too long. Please limit to 5000 characters.'}), 400

    if mode not in ('fast', 'accurate'):
        mode = 'fast'

    # ── Run prediction ─────────────────────────────────────────────────────
    result = model_predict(text, mode=mode)

    # ── Persist message to database ────────────────────────────────────────
    try:
        save_message(
            user_id      = current_user['user_id'],
            text         = text,
            prediction   = result['label'],
            confidence   = result['confidence'],
            model_used   = result['model_used'],
            abusive_words= result['abusive_words']
        )
    except Exception as e:
        print(f"[API] Warning: Could not save message: {e}")

    return jsonify({
        'success':       True,
        'label':         result['label'],
        'confidence':    round(result['confidence'] * 100, 1),  # as percentage
        'toxicity_score': result['toxicity_score'],
        'model_used':    result['model_used'],
        'mode':          result['mode'],
        'abusive_words': result['abusive_words'],
        'text':          text,
        'warning':       result.get('warning')
    }), 200


# ── GET /history ──────────────────────────────────────────────────────────────
@api_bp.route('/history', methods=['GET'])
@token_required
def history(current_user):
    """
    Fetch the authenticated user's message analysis history.
    Query param: limit (int, default 50, max 100)
    """
    try:
        limit = min(int(request.args.get('limit', 50)), 100)
    except (ValueError, TypeError):
        limit = 50

    rows = get_user_messages(current_user['user_id'], limit=limit)

    messages = []
    for row in rows:
        try:
            abusive = json.loads(row['abusive_words']) if row['abusive_words'] else []
        except Exception:
            abusive = []

        messages.append({
            'id':            row['id'],
            'text':          row['text'],
            'prediction':    row['prediction'],
            'confidence':    round(row['confidence'] * 100, 1),
            'toxicity_score': _label_to_toxicity(row['prediction'], row['confidence']),
            'model_used':    row['model_used'],
            'abusive_words': abusive,
            'timestamp':     row['timestamp']
        })

    return jsonify({
        'success':  True,
        'messages': messages,
        'count':    len(messages)
    }), 200


# ── GET /analytics ────────────────────────────────────────────────────────────
@api_bp.route('/analytics', methods=['GET'])
@token_required
def analytics(current_user):
    """
    Return aggregate analytics for the authenticated user.
    """
    data = get_user_analytics(current_user['user_id'])

    safe_count          = data.get('Safe', 0)
    offensive_count     = data.get('Offensive', 0)
    cyberbullying_count = data.get('Cyberbullying', 0)
    total               = data.get('total', 0)

    abusive_total = offensive_count + cyberbullying_count

    # Flag as repeat offender if > 5 cyberbullying messages
    is_repeat_offender = cyberbullying_count >= 5

    return jsonify({
        'success':               True,
        'total':                 total,
        'safe':                  safe_count,
        'offensive':             offensive_count,
        'cyberbullying':         cyberbullying_count,
        'abusive_total':         abusive_total,
        'is_repeat_offender':    is_repeat_offender,
        'abusive_percentage':    round((abusive_total / total * 100), 1) if total > 0 else 0
    }), 200


# ── GET /admin/messages ────────────────────────────────────────────────────────
@api_bp.route('/admin/messages', methods=['GET'])
@admin_required
def admin_messages(current_user):
    """
    Admin-only: fetch all messages across all users.
    """
    try:
        limit = min(int(request.args.get('limit', 200)), 500)
    except (ValueError, TypeError):
        limit = 200

    rows = get_all_messages_admin(limit=limit)

    messages = []
    for row in rows:
        try:
            abusive = json.loads(row['abusive_words']) if row['abusive_words'] else []
        except Exception:
            abusive = []

        messages.append({
            'id':            row['id'],
            'username':      row['username'],
            'text':          row['text'],
            'prediction':    row['prediction'],
            'confidence':    round(row['confidence'] * 100, 1),
            'model_used':    row['model_used'],
            'abusive_words': abusive,
            'timestamp':     row['timestamp']
        })

    return jsonify({
        'success':  True,
        'messages': messages,
        'count':    len(messages)
    }), 200


# ── Helper ─────────────────────────────────────────────────────────────────────
def _label_to_toxicity(label: str, confidence: float) -> int:
    """Convert a label + confidence to a toxicity score for display."""
    if label == 'Safe':
        return int((1.0 - confidence) * 50)
    elif label == 'Offensive':
        return int(50 + confidence * 30)
    else:
        return int(70 + confidence * 30)
