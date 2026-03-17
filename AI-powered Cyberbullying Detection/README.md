# 🛡️ CyberGuard AI – Cyberbullying Detection System

> An AI-powered full-stack web application that detects cyberbullying in social media text using **TF-IDF + Logistic Regression** and **BERT (toxic-bert)**.

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

> First-time NLTK data will download automatically on server start.
> BERT model (~400 MB) downloads from HuggingFace on the **first Accurate Mode** request.

### 2. Run the server

```bash
python app.py
```

Server starts at **http://127.0.0.1:5000**

### 3. Open in browser

Navigate to `http://127.0.0.1:5000` → you will be redirected to the **Login** page.

---

## 📁 Project Structure

```
AI-powered Cyberbullying Detection/
│
├── app.py                  # Flask entry point
├── config.py               # App configuration
├── requirements.txt        # Python dependencies
│
├── auth/
│   └── routes.py           # POST /register, POST /login, JWT middleware
│
├── api/
│   └── routes.py           # POST /predict, GET /history, GET /analytics, GET /admin/messages
│
├── database/
│   └── db.py               # SQLite setup (users, messages tables)
│   └── cyberbully.db       # Created on first run
│
├── models/
│   ├── preprocessor.py     # NLP text cleaning + abusive word detection
│   ├── tfidf_model.py      # TF-IDF + Logistic Regression
│   ├── bert_model.py       # BERT (unitary/toxic-bert) via HuggingFace
│   ├── model_manager.py    # Unified predict() interface
│   └── saved/
│       └── tfidf_pipeline.pkl  # Saved TF-IDF model (auto-generated)
│
├── templates/
│   ├── login.html           # Login page
│   ├── register.html        # Register page
│   └── dashboard.html       # Main dashboard
│
└── static/
    ├── css/style.css        # Modern dark theme
    └── js/
        ├── auth.js          # Login/register JS
        └── dashboard.js     # Dashboard JS
```

---

## 🔑 API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/register` | ❌ | Register a new user |
| POST | `/login` | ❌ | Login and receive JWT |
| POST | `/predict` | ✅ JWT | Analyze text for cyberbullying |
| GET | `/history` | ✅ JWT | Fetch user's message history |
| GET | `/analytics` | ✅ JWT | Get user analytics |
| GET | `/admin/messages` | ✅ Admin | View all messages (admin only) |

### POST /predict
```json
Request:  { "text": "Your message here", "mode": "fast" }
Response: {
  "label": "Cyberbullying",
  "confidence": 93.2,
  "toxicity_score": 98,
  "model_used": "tfidf",
  "abusive_words": ["stupid", "ugly"],
  "mode": "fast"
}
```

---

## 🤖 Models

| Mode | Model | Speed | Accuracy |
|------|-------|-------|----------|
| **Fast** | TF-IDF + Logistic Regression | ~1ms | Good |
| **Accurate** | BERT (unitary/toxic-bert) | ~500ms | High |

---

## 🏷️ Labels

| Label | Meaning | Color |
|-------|---------|-------|
| ✅ Safe | Benign content | Green |
| ⚠️ Offensive | Rude but not extreme | Yellow |
| 🚨 Cyberbullying | Harmful, targeted abuse | Red |

---

## 🔒 Security

- Passwords hashed with **bcrypt** (salt + hash)
- JWT tokens with 24-hour expiry
- All prediction/history endpoints require valid JWT
- SQL injection prevented via parameterized queries

---

## ⚙️ Environment Variables (optional)

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | Auto-generated | JWT signing key (set in production!) |

---

## 📦 Requirements

- Python 3.8+
- Internet connection (for BERT model download on first use)
- ~1 GB disk space (for BERT weights)

---

## 🧪 Test Messages

| Message | Expected |
|---------|----------|
| "Have a great day!" | ✅ Safe |
| "You always mess everything up, you jerk." | ⚠️ Offensive |
| "You are so ugly nobody will ever love you, kys." | 🚨 Cyberbullying |
