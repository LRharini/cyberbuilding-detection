"""
models/preprocessor.py - Text preprocessing pipeline for NLP
Handles: lowercase, URL removal, HTML stripping, punctuation removal,
tokenization, stopword removal, and abusive word detection.
"""
import re
import string
import nltk

# Download required NLTK data (runs once)
def _download_nltk():
    for pkg in ['stopwords', 'punkt', 'punkt_tab']:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass

_download_nltk()

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# ── Abusive / Toxic Word Lexicon ─────────────────────────────────────────────
# A curated list of common toxic/offensive terms used to highlight abusive words
ABUSIVE_LEXICON = {
    # Insults
    'idiot', 'stupid', 'dumb', 'ugly', 'loser', 'freak', 'moron',
    'imbecile', 'retard', 'pathetic', 'worthless', 'useless', 'trash',
    'garbage', 'scum', 'pig', 'fat', 'disgusting', 'gross',
    # Threats
    'kill', 'die', 'hurt', 'attack', 'destroy', 'ruin', 'harass',
    'bully', 'threaten', 'stab', 'shoot', 'beat',
    # Hate speech markers
    'hate', 'racist', 'sexist', 'discrimination',
    # Common cyberbullying terms
    'nobody', 'worthless', 'suicide', 'kys', 'kms',
    # Offensive slang
    'damn', 'crap', 'hell', 'jerk', 'prick', 'bastard',
}

# ── English stopwords ────────────────────────────────────────────────────────
try:
    STOP_WORDS = set(stopwords.words('english'))
except Exception:
    STOP_WORDS = set()

# Keep negations — they change meaning (e.g., "not good")
NEGATIONS = {'no', 'not', 'nor', 'never', 'nothing', 'nobody', 'none'}
STOP_WORDS -= NEGATIONS


def clean_text(text: str) -> str:
    """
    Full NLP preprocessing pipeline.
    Returns a cleaned string suitable for TF-IDF vectorization.
    """
    if not isinstance(text, str):
        text = str(text)
    
    # 1. Lowercase
    text = text.lower()
    
    # 2. Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    
    # 3. Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    
    # 4. Remove email addresses
    text = re.sub(r'\S+@\S+', ' ', text)
    
    # 5. Remove special characters and punctuation (keep apostrophes for contractions)
    text = re.sub(r"[^a-z\s']", ' ', text)
    
    # 6. Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 7. Tokenize
    try:
        tokens = word_tokenize(text)
    except Exception:
        tokens = text.split()
    
    # 8. Remove stopwords (but keep negations)
    tokens = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
    
    return ' '.join(tokens)


def detect_abusive_words(text: str) -> list:
    """
    Return a list of abusive/toxic words found in the raw input text.
    Case-insensitive. Matches whole words only.
    """
    text_lower = text.lower()
    found = []
    for word in ABUSIVE_LEXICON:
        # Whole-word match
        pattern = r'\b' + re.escape(word) + r'\b'
        if re.search(pattern, text_lower):
            found.append(word)
    return sorted(set(found))


def preprocess(text: str) -> dict:
    """
    Full preprocessing pipeline.
    Returns:
        {
            'cleaned': str,         # cleaned text for model input
            'abusive_words': list   # detected abusive words
        }
    """
    cleaned = clean_text(text)
    abusive = detect_abusive_words(text)
    return {
        'cleaned': cleaned,
        'abusive_words': abusive
    }
