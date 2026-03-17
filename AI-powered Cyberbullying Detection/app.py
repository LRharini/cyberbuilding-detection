"""
app.py - Flask application entry point
Registers all blueprints, initializes database, serves templates.
"""
import sys
import os

# Ensure project root is on the Python path
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, render_template, redirect, url_for
from flask_cors import CORS

from config import Config
from database.db import init_db
from auth.routes import auth_bp
from api.routes import api_bp


def create_app() -> Flask:
    """Application factory."""
    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static'
    )
    app.config.from_object(Config)

    # Enable CORS for all origins (allow frontend JS to call API)
    CORS(app, resources={r"/*": {"origins": Config.CORS_ORIGINS}})

    # ── Register Blueprints ────────────────────────────────────────────────
    app.register_blueprint(auth_bp)        # /register, /login
    app.register_blueprint(api_bp)         # /predict, /history, /analytics, /admin

    # ── Page Routes ───────────────────────────────────────────────────────
    @app.route('/')
    def index():
        return redirect(url_for('login_page'))

    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/register')
    def register_page():
        return render_template('register.html')

    @app.route('/dashboard')
    def dashboard_page():
        return render_template('dashboard.html')

    # ── Health Check ──────────────────────────────────────────────────────
    @app.route('/health')
    def health():
        return {'status': 'ok', 'version': '1.0.0'}, 200

    return app


if __name__ == '__main__':
    print("=" * 60)
    print("  AI-Powered Cyberbullying Detection System")
    print("  Initializing database...")
    init_db()
    print("  Training / loading ML models...")

    # Pre-load TF-IDF model at startup (fast mode)
    try:
        from models.tfidf_model import get_tfidf_model
        get_tfidf_model()
        print("  [✓] TF-IDF model ready")
    except Exception as e:
        print(f"  [X] TF-IDF model error: {e}")

    print("  [i] BERT model will load on first accurate-mode request")
    print("=" * 60)
    print("  Starting server at http://127.0.0.1:5000")
    print("=" * 60)

    app = create_app()
    app.run(debug=Config.DEBUG, host='127.0.0.1', port=5000)
