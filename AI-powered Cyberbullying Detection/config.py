"""
config.py - Application configuration
"""
import os
import secrets

class Config:
    # Secret key for JWT signing
    SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))
    
    # Vercel Deployment Check (Vercel is read-only except for /tmp)
    IS_VERCEL = os.environ.get('VERCEL') == '1'
    
    # Database
    if IS_VERCEL:
        DATABASE_PATH = '/tmp/cyberbully.db'
    else:
        DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database', 'cyberbully.db')
    
    # JWT settings
    JWT_EXPIRY_HOURS = 24
    
    # BERT model name (HuggingFace)
    BERT_MODEL_NAME = 'unitary/toxic-bert'
    
    # TF-IDF saved model path
    if IS_VERCEL:
        TFIDF_MODEL_PATH = '/tmp/tfidf_pipeline.pkl'
    else:
        TFIDF_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'saved', 'tfidf_pipeline.pkl')
    
    # Debug mode
    DEBUG = not IS_VERCEL
    
    # Allowed origins for CORS
    CORS_ORIGINS = '*'
