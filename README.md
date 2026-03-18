# 🏦 Bank Nifty Algo Trading Dashboard

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-ready-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![WhiteNoise](https://img.shields.io/badge/WhiteNoise-static%20hosting-orange?style=flat-square)
![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?style=flat-square&logo=render&logoColor=white)

> A full-stack algorithmic trading management dashboard for Bank Nifty options strategies, built with Django. Manage dual-leg entries (Call + Put), get instant kill-switch control over live algo processes, and monitor real-time P&L — all from a premium dark-mode interface.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Dual-Leg Entry** | Configure Call and Put positions simultaneously with trigger level, target, and stoploss |
| **Emergency Kill Switch** | One-click halt of all active trading processes with confirmation modal |
| **Trade Log** | Real-time execution history with status tracking (Target Hit, SL Hit, Cancelled) |
| **Session Management** | Start / stop the algo engine, track session state across requests |
| **P&L Dashboard** | Running totals, win rate, active trade count |
| **Demo Mode** | Seeded with realistic fake data — recruiter-friendly, no broker credentials needed |
| **REST API** | JSON endpoints for trades (`/api/trades/`) and configurations (`/api/configs/`) |
| **Auth** | Django's built-in authentication — session-based, CSRF-protected |

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────┐
│                   BROWSER (Trader)                    │
│             Dashboard / Kill Switch UI                │
└───────────────────────┬──────────────────────────────┘
                        │ HTTPS
                        ▼
┌──────────────────────────────────────────────────────┐
│              DJANGO MANAGEMENT LAYER                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │   Auth   │  │  Views   │  │  REST API (JSON)  │   │
│  └──────────┘  └──────────┘  └──────────────────┘   │
│             ┌───────────────────┐                     │
│             │   PostgreSQL DB   │                     │
│             └─────────┬─────────┘                    │
└───────────────────────┼──────────────────────────────┘
                        │ Bridge (CSV / DB / Queue)
                        ▼
┌──────────────────────────────────────────────────────┐
│             EXECUTION ENGINE (Backend)                │
│  ┌────────────┐  ┌──────────┐  ┌───────────────┐    │
│  │ Market Data │  │ Algo Core │  │  Broker API   │   │
│  └────────────┘  └──────────┘  └───────────────┘    │
└──────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

- **Backend**: Python 3.12, Django 5.2
- **Database**: SQLite (local) / PostgreSQL (production)
- **Static files**: WhiteNoise (production serving)
- **Server**: Gunicorn (WSGI)
- **Frontend**: Vanilla CSS + JavaScript (no framework) — dark glassmorphism theme
- **Typography**: Inter + JetBrains Mono (Google Fonts)
- **Hosting**: Render (free tier)

---

## 🚀 Local Setup

### Prerequisites
- Python 3.12+
- pip

### Steps

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/banknifty-algo.git
cd banknifty-algo

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env — at minimum set SECRET_KEY

# 5. Run migrations
python manage.py migrate

# 6. Create a superuser (optional, for admin access)
python manage.py createsuperuser

# 7. Start the dev server
python manage.py runserver
```

Then open [http://localhost:8000](http://localhost:8000).

> **Demo Mode**: Click **Try Demo →** on the landing page to auto-login with pre-seeded trade data. No credentials needed.

---

## 🌐 Deployment to Render

1. Push this repo to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Connect your GitHub repo
4. Set the following settings:
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - **Start Command**: `gunicorn banknifty_algo.wsgi`
5. Add environment variables:

| Variable | Value |
|---|---|
| `SECRET_KEY` | A long random string |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `your-app.onrender.com` |
| `DATABASE_URL` | Render PostgreSQL connection string |
| `CSRF_TRUSTED_ORIGINS` | `https://your-app.onrender.com` |
| `DEMO_MODE` | `True` (optional, for recruiter demos) |

---

## 📁 Project Structure

```
banknifty_algo/
├── banknifty_algo/      # Django project config
│   ├── settings.py      # Env-based production settings
│   ├── urls.py
│   └── wsgi.py
├── tradebot/            # Main app
│   ├── models.py        # TradeConfiguration, ExecutedTrade, TradingSession
│   ├── views.py         # Dashboard, API, auth, kill switch
│   ├── urls.py          # URL routing
│   └── admin.py         # Admin registration
├── templates/           # HTML templates
│   ├── base.html        # Shared layout
│   ├── landing.html     # Public showcase page
│   ├── index.html       # Trading dashboard
│   └── login.html       # Auth page
├── static/
│   ├── css/styles.css   # Full dark-mode design system
│   └── js/app.js        # Modals, AJAX, form validation
├── Procfile             # Gunicorn entry point for Render
├── requirements.txt
└── runtime.txt          # python-3.12.x
```

---

## 🔌 API Endpoints

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/trades/` | GET | Required | Returns executed trade history as JSON |
| `/api/configs/` | GET | Required | Returns trade configurations as JSON |
| `/kill-switch/` | POST | Required | Engage kill switch (cancels all pending trades) |
| `/shutdown/` | POST | Required | Toggle algo server on/off |

---

## 📸 Screenshots

> _Coming soon — deploy to Render and capture live screenshots here._

---

## 📄 License

MIT — free to use, modify, and showcase.
