"""
models/model_manager.py - Unified prediction interface
Routes requests to TF-IDF (Fast Mode) or BERT (Accurate Mode).
Returns a consistent response format for all callers.
"""
from models.preprocessor import preprocess
from models.tfidf_model import get_tfidf_model
from models.bert_model import get_bert_model

# Valid modes
MODE_FAST     = 'fast'      # TF-IDF + Logistic Regression
MODE_ACCURATE = 'accurate'  # BERT


def predict(text: str, mode: str = MODE_FAST) -> dict:
    """
    Unified prediction entry point.

    Args:
        text (str): Raw input text from user
        mode (str): 'fast' for TF-IDF, 'accurate' for BERT

    Returns:
        {
            'label':         str,   # Safe / Offensive / Cyberbullying
            'confidence':    float, # 0.0 – 1.0
            'toxicity_score': int,  # 0–100
            'model_used':    str,
            'abusive_words': list,
            'mode':          str
        }
    """
    if not text or not text.strip():
        return {
            'label': 'Safe',
            'confidence': 1.0,
            'toxicity_score': 0,
            'model_used': 'none',
            'abusive_words': [],
            'mode': mode,
            'error': 'Empty text provided'
        }

    # ── Preprocessing ──────────────────────────────────────────────────────
    processed = preprocess(text)
    abusive_words = processed['abusive_words']

    # ── Route to model ─────────────────────────────────────────────────────
    mode = mode.lower().strip()

    if mode == MODE_ACCURATE:
        result = get_bert_model().predict(text)
    else:
        # Default: fast / TF-IDF
        result = get_tfidf_model().predict(text)

    label      = result['label']
    confidence = result['confidence']
    model_used = result.get('model_used', mode)
    error      = result.get('error')

    # ── Compute toxicity score (0–100) ─────────────────────────────────────
    # For Safe labels: toxicity is the inverted confidence (how uncertain we are it's safe)
    # For Offensive/Cyberbullying: toxicity = confidence score * multiplier
    if label == 'Safe':
        toxicity_score = int((1.0 - confidence) * 50)   # max 50% for Safe
    elif label == 'Offensive':
        toxicity_score = int(50 + confidence * 30)       # 50–80%
    else:  # Cyberbullying
        toxicity_score = int(70 + confidence * 30)       # 70–100%

    toxicity_score = min(100, max(0, toxicity_score))

    response = {
        'label':          label,
        'confidence':     round(confidence, 4),
        'toxicity_score': toxicity_score,
        'model_used':     model_used,
        'abusive_words':  abusive_words,
        'mode':           mode
    }

    if error:
        response['warning'] = error

    return response
