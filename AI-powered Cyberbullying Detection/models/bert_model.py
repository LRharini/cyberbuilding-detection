"""
models/bert_model.py - BERT-based toxicity classifier using HuggingFace Transformers
Uses: unitary/toxic-bert (pretrained on civil comments toxicity dataset)
Lazy-loaded on first call to avoid startup delay.

Labels mapping:
  toxic score < 0.3  → Safe
  toxic score < 0.65 → Offensive  
  toxic score >= 0.65 → Cyberbullying
"""
from typing import Optional

# ── Thresholds for label assignment ──────────────────────────────────────────
SAFE_THRESHOLD       = 0.30   # below this → Safe
OFFENSIVE_THRESHOLD  = 0.65   # below this → Offensive, above → Cyberbullying


class BERTModel:
    """Wrapper around HuggingFace toxic-bert pipeline."""

    def __init__(self, model_name: str = 'unitary/toxic-bert'):
        self.model_name = model_name
        self._pipeline = None  # lazy-loaded
        self._available = True

    def _load(self):
        """Load the HuggingFace pipeline (called once on first prediction)."""
        if self._pipeline is not None:
            return
        try:
            from transformers import pipeline as hf_pipeline
            print(f"[BERT] Loading model '{self.model_name}'... (may take a moment)")
            self._pipeline = hf_pipeline(
                'text-classification',
                model=self.model_name,
                truncation=True,
                max_length=512,
                device=-1  # use CPU; change to 0 for GPU
            )
            print("[BERT] Model loaded successfully.")
        except Exception as e:
            print(f"[BERT] Failed to load model: {e}")
            self._available = False

    def _score_to_label(self, toxic_score: float) -> str:
        """Convert a toxicity score to a human-readable label."""
        if toxic_score < SAFE_THRESHOLD:
            return 'Safe'
        elif toxic_score < OFFENSIVE_THRESHOLD:
            return 'Offensive'
        else:
            return 'Cyberbullying'

    def predict(self, text: str) -> dict:
        """
        Predict toxicity label and confidence for a given text.

        Returns:
            {
                'label': str,        # Safe / Offensive / Cyberbullying
                'confidence': float, # 0.0 – 1.0
                'model_used': str
            }
        """
        self._load()

        if not self._available or self._pipeline is None:
            # Fallback: return error-safe response
            return {
                'label': 'Safe',
                'confidence': 0.5,
                'model_used': 'bert_fallback',
                'error': 'BERT model unavailable. Falling back to TF-IDF.'
            }

        try:
            # The model returns a list of {label, score} dicts.
            # label is 'toxic' or 'non_toxic'; score is confidence for that label.
            results = self._pipeline(text[:512])  # truncate at 512 chars
            result = results[0]

            raw_label = result['label'].lower()
            raw_score = float(result['score'])

            # Normalise to toxicity score (0→safe, 1→toxic)
            if 'non_toxic' in raw_label or raw_label == 'label_0':
                toxic_score = 1.0 - raw_score
            else:
                toxic_score = raw_score

            label = self._score_to_label(toxic_score)
            confidence = toxic_score if label != 'Safe' else (1.0 - toxic_score)

            return {
                'label': label,
                'confidence': round(confidence, 4),
                'model_used': 'bert'
            }

        except Exception as e:
            print(f"[BERT] Prediction error: {e}")
            return {
                'label': 'Safe',
                'confidence': 0.5,
                'model_used': 'bert_error',
                'error': str(e)
            }

    @property
    def is_available(self) -> bool:
        return self._available


# Singleton instance (lazy-loaded)
_bert_model_instance: Optional[BERTModel] = None


def get_bert_model() -> BERTModel:
    """Return the singleton BERT model instance."""
    global _bert_model_instance
    if _bert_model_instance is None:
        from config import Config
        _bert_model_instance = BERTModel(model_name=Config.BERT_MODEL_NAME)
    return _bert_model_instance
