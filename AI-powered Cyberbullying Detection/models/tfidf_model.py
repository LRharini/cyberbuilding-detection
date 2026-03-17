"""
models/tfidf_model.py - TF-IDF + Logistic Regression classifier
Trains on built-in synthetic data, saves/loads model via joblib.
Labels: Safe (0) | Offensive (1) | Cyberbullying (2)
"""
import os
import joblib
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

from models.preprocessor import clean_text
from config import Config

# ── Label mapping ────────────────────────────────────────────────────────────
LABEL_MAP = {0: 'Safe', 1: 'Offensive', 2: 'Cyberbullying'}
REVERSE_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}


# ── Built-in Synthetic Training Dataset ─────────────────────────────────────
TRAINING_DATA = [
    # Safe (0)
    ("Have a great day!", 0),
    ("I love spending time with my family.", 0),
    ("The weather is beautiful today.", 0),
    ("Just finished watching a great movie.", 0),
    ("Feeling happy and grateful.", 0),
    ("I learned something new today.", 0),
    ("Thanks for helping me out.", 0),
    ("Congratulations on your achievement!", 0),
    ("Hope you are doing well.", 0),
    ("Looking forward to seeing you soon.", 0),
    ("This is a wonderful opportunity.", 0),
    ("You did a great job!", 0),
    ("Best wishes to you and your family.", 0),
    ("I appreciate your kindness.", 0),
    ("What a beautiful sunset.", 0),
    ("Let us celebrate together.", 0),
    ("That was an inspiring speech.", 0),
    ("I am proud of your progress.", 0),
    ("Thank you for your support.", 0),
    ("Good luck on your exam!", 0),
    ("Your work is really impressive.", 0),
    ("You are a wonderful person.", 0),
    ("Keep up the great work!", 0),
    ("Wishing you all the best.", 0),
    ("That is a kind thing to do.", 0),
    ("Nice to meet you!", 0),
    ("The presentation was excellent.", 0),
    ("I enjoy reading books.", 0),
    ("The food here is delicious.", 0),
    ("Happy birthday! Hope you have a great day.", 0),
    ("This place is so peaceful.", 0),
    ("I love helping others.", 0),
    ("You make the world a better place.", 0),
    ("This project turned out amazing.", 0),
    ("I feel blessed every day.", 0),
    ("Your smile brightens my day.", 0),
    ("Great teamwork everyone!", 0),
    ("What a lovely picture!", 0),
    ("This song makes me happy.", 0),
    ("I enjoy our conversations.", 0),

    # Offensive (1)
    ("This is so damn annoying.", 1),
    ("What a jerk, he always does this.", 1),
    ("I can't believe how stupid that was.", 1),
    ("That was a terrible performance.", 1),
    ("You always mess everything up.", 1),
    ("Stop being such an idiot.", 1),
    ("This is crap, what were you thinking.", 1),
    ("What a dumb idea.", 1),
    ("You are so incompetent.", 1),
    ("That is the worst thing I have ever seen.", 1),
    ("How can you be this useless.", 1),
    ("I hate working with people like you.", 1),
    ("You are a complete failure.", 1),
    ("This service is absolutely disgusting.", 1),
    ("I am sick and tired of your excuses.", 1),
    ("You never get anything right.", 1),
    ("What a loser.", 1),
    ("This is pathetic behavior.", 1),
    ("You are so lazy and good for nothing.", 1),
    ("What is wrong with you.", 1),
    ("That was incredibly rude.", 1),
    ("You are so selfish.", 1),
    ("I cannot stand being around you.", 1),
    ("Stop making these stupid mistakes.", 1),
    ("You are embarrassing yourself.", 1),
    ("This is a complete waste of time.", 1),
    ("Your attitude is disgusting.", 1),
    ("Nobody wants to hear your opinion.", 1),
    ("You are always causing problems.", 1),
    ("I am done tolerating this nonsense.", 1),
    ("You are worthless at your job.", 1),
    ("This is garbage work.", 1),
    ("How can you be so dumb.", 1),
    ("You are a total disappointment.", 1),
    ("Stop being so annoying all the time.", 1),
    ("That was a complete disaster because of you.", 1),
    ("You always ruin everything.", 1),
    ("Your work is trash.", 1),
    ("I can't believe you would do something so stupid.", 1),
    ("You are the most incompetent person I know.", 1),

    # Cyberbullying (2)
    ("You are so ugly nobody will ever love you.", 2),
    ("Everyone hates you, just kill yourself.", 2),
    ("You should disappear from this world.", 2),
    ("Nobody likes you, you are a freak.", 2),
    ("I will make your life miserable.", 2),
    ("You are fat and disgusting, no one cares about you.", 2),
    ("Go die in a hole, you worthless piece of trash.", 2),
    ("I am going to ruin your reputation online.", 2),
    ("You will never have friends because you are a loser.", 2),
    ("Kys, nobody wants you here.", 2),
    ("You are a complete waste of space.", 2),
    ("I will tell everyone your secrets.", 2),
    ("You deserve to suffer.", 2),
    ("People like you should not exist.", 2),
    ("I am going to hack your account and destroy it.", 2),
    ("You ugly freak, go away forever.", 2),
    ("We all hate you and hope you get hurt.", 2),
    ("Your family is ashamed of you.", 2),
    ("You are pathetic and nobody will ever love you.", 2),
    ("I will spread lies about you to everyone.", 2),
    ("You should just give up on life.", 2),
    ("Everyone laughs at you behind your back.", 2),
    ("You are a waste of oxygen.", 2),
    ("I hope something terrible happens to you.", 2),
    ("No one will ever care if you disappear.", 2),
    ("You are disgusting and everyone knows it.", 2),
    ("Go kill yourself, you stupid freak.", 2),
    ("I will make sure everyone hates you.", 2),
    ("You are a pathetic loser and always will be.", 2),
    ("Nobody wants you alive.", 2),
    ("You are the ugliest person I have ever seen.", 2),
    ("I am going to hurt you if you don't stop.", 2),
    ("You are a burden on everyone around you.", 2),
    ("You deserve every bad thing that happens to you.", 2),
    ("I will destroy you online.", 2),
    ("You are mentally ill and should be locked up.", 2),
    ("No one will miss you when you are gone.", 2),
    ("You are a freak and everyone can see it.", 2),
    ("Just leave and never come back, nobody cares.", 2),
    ("You are hated by everyone in this school.", 2),
    ("I will expose everything about you.", 2),
    ("You are a disgusting human being.", 2),
    ("You should be ashamed to have been born.", 2),
    ("Killing yourself would make everyone happier.", 2),
    ("You are stupid, ugly and worthless.", 2),
    ("Everyone is better off without you.", 2),
    ("You are a social outcast and always will be.", 2),
    ("I hope you get what you deserve, you freak.", 2),
    ("You are the most hated person in school.", 2),
    ("Go end your pathetic life.", 2),
    ("You are too stupid to live.", 2),
]


class TFIDFModel:
    """Wrapper around a TF-IDF + Logistic Regression sklearn pipeline."""

    def __init__(self):
        self.pipeline = None
        self._load_or_train()

    def _build_pipeline(self) -> Pipeline:
        """Create the sklearn pipeline."""
        return Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 2),       # unigrams + bigrams
                max_features=15000,
                sublinear_tf=True,        # log(tf+1)
                min_df=1,
                strip_accents='unicode',
                analyzer='word',
                token_pattern=r'\b[a-zA-Z]{2,}\b'
            )),
            ('clf', LogisticRegression(
                max_iter=1000,
                C=5.0,
                class_weight='balanced',  # handle class imbalance
                solver='lbfgs'
            ))
        ])

    def _load_or_train(self):
        """Load saved model or train from scratch if not found."""
        if os.path.exists(Config.TFIDF_MODEL_PATH):
            print("[TF-IDF] Loading saved model...")
            self.pipeline = joblib.load(Config.TFIDF_MODEL_PATH)
        else:
            print("[TF-IDF] No saved model found. Training on built-in dataset...")
            self._train()

    def _train(self):
        """Train the TF-IDF + LR pipeline and save it."""
        texts  = [clean_text(item[0]) for item in TRAINING_DATA]
        labels = [item[1] for item in TRAINING_DATA]

        self.pipeline = self._build_pipeline()
        self.pipeline.fit(texts, labels)

        # Save model
        os.makedirs(os.path.dirname(Config.TFIDF_MODEL_PATH), exist_ok=True)
        joblib.dump(self.pipeline, Config.TFIDF_MODEL_PATH)
        print(f"[TF-IDF] Model trained and saved to {Config.TFIDF_MODEL_PATH}")

    def predict(self, text: str) -> dict:
        """
        Predict the label and confidence for a given text.
        Returns: { label: str, confidence: float (0-1), model_used: str }
        """
        cleaned = clean_text(text)
        
        # Get probabilities for all classes
        proba = self.pipeline.predict_proba([cleaned])[0]
        pred_idx = int(np.argmax(proba))
        
        label = LABEL_MAP[pred_idx]
        confidence = float(proba[pred_idx])
        
        return {
            'label': label,
            'confidence': confidence,
            'model_used': 'tfidf'
        }


# Singleton instance (loaded once at import time)
_tfidf_model_instance = None


def get_tfidf_model() -> TFIDFModel:
    """Return the singleton TF-IDF model instance."""
    global _tfidf_model_instance
    if _tfidf_model_instance is None:
        _tfidf_model_instance = TFIDFModel()
    return _tfidf_model_instance
