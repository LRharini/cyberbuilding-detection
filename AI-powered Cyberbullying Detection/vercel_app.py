"""
vercel_app.py - Serverless Entry Point for Vercel
"""
import sys
import os

# Ensure project root is on the Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from database.db import init_db

# Initialize application factory
app = create_app()

# Initialize database on first cold boot for Vercel (/tmp is the only writable dir)
init_db()

# Pre-load TF-IDF Model
try:
    from models.tfidf_model import get_tfidf_model
    get_tfidf_model()
except Exception:
    pass
