# 🏀 Dribble AI

**Intelligent Placement Readiness Tracking Platform** — An AI-powered multi-agent system that tracks student career readiness, detects drift, predicts placement probability, manages risks, and provides personalized coaching.

---

## ✨ Features

| Agent | Purpose |
|-------|---------|
| **Drift Detection** | Tracks 15+ metrics over 90-day windows to detect when students fall behind |
| **Placement Predictor** | Predicts placement probability with weakness identification |
| **Recommendation Engine** | Generates personalized weekly action plans |
| **Risk Management** | Identifies goal misalignment, timeline, skill gap, and wellness risks |
| **AI Chatbot** | Interactive assistant powered by Ollama (local LLM) |
| **Wellness Monitor** | Detects burnout patterns and recommends rest |

## 🏗️ Tech Stack

- **Backend:** FastAPI, SQLAlchemy, PostgreSQL, Celery + Redis
- **Frontend:** React 18, Material-UI, Chart.js, Vite
- **AI/ML:** scikit-learn, NumPy, Ollama (local LLM)
- **DevOps:** Docker Compose, JWT Authentication, WebSocket

---

## 🚀 Quick Start

### Option A: Docker Compose (Recommended)

```bash
# Clone and start all services
git clone <repo>
cd "DRIBBLE AI"
docker-compose up --build
```

Services will be available at:
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

### Option B: Manual Setup

#### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

#### 1. Database Setup

```bash
# Create PostgreSQL database
createdb dribble_ai
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your database URL and settings

# Seed sample data (creates tables + 5 demo students)
python seed_data.py

# Start server
uvicorn app.main:app --reload --port 8000
```

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

#### 4. Celery Workers (optional, for background tasks)

```bash
cd backend

# Start worker
celery -A app.celery_app:celery_app worker --loglevel=info

# Start scheduler (separate terminal)
celery -A app.celery_app:celery_app beat --loglevel=info
```

#### 5. Ollama (for AI Chatbot)

```bash
# Install Ollama: https://ollama.ai
ollama pull llama3.2
ollama serve  # Runs on port 11434
```

---

## 🔐 Demo Credentials

After running `seed_data.py`, these accounts are available:

| Name | Email | Password | Profile |
|------|-------|----------|---------|
| Rajesh Kumar | rajesh@dribble.ai | password123 | 🟢 Consistent performer |
| Priya Sharma | priya@dribble.ai | password123 | 🟡 Slight drift, declining |
| Arjun Patel | arjun@dribble.ai | password123 | 🔴 Critical state |
| Ananya Reddy | ananya@dribble.ai | password123 | 🟡→🟢 Improving trend |
| Vikram Singh | vikram@dribble.ai | password123 | 🟡 Burnout risk |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create new account |
| POST | `/api/auth/login` | Login (returns JWT) |
| GET | `/api/student/{id}` | Get student profile |
| PUT | `/api/student/{id}` | Update profile |
| POST | `/api/activity/log` | Log activity |
| GET | `/api/activity/{user_id}` | Activity history |
| GET | `/api/drift/{user_id}` | Current drift score |
| GET | `/api/drift/{user_id}/history` | 90-day drift trend |
| GET | `/api/placement/{user_id}` | Placement probability |
| GET | `/api/recommendations/{user_id}` | Weekly plan |
| GET | `/api/risk/{user_id}` | Active risks |
| POST | `/api/chat/message` | Chat with AI |
| WS | `/ws/{user_id}` | Real-time updates |

Full interactive docs at **http://localhost:8000/docs**

---

## 📁 Project Structure

```
DRIBBLE AI/
├── backend/
│   ├── app/
│   │   ├── agents/           # 6 AI agents
│   │   │   ├── drift_agent.py
│   │   │   ├── placement_agent.py
│   │   │   ├── recommendation_agent.py
│   │   │   ├── risk_agent.py
│   │   │   ├── chatbot_agent.py
│   │   │   └── wellness_agent.py
│   │   ├── routers/          # 10 API routers
│   │   ├── auth.py           # JWT authentication
│   │   ├── config.py         # Settings
│   │   ├── database.py       # SQLAlchemy setup
│   │   ├── models.py         # ORM models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── celery_app.py     # Background tasks
│   │   └── main.py           # FastAPI app
│   ├── seed_data.py          # Sample data generator
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/              # Axios client
│   │   ├── components/       # Sidebar
│   │   ├── contexts/         # Auth context
│   │   ├── pages/            # 7 pages
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── theme.js
│   │   └── index.css
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## ⚙️ Environment Variables

Create `backend/.env`:

```env
DATABASE_URL=postgresql://dribble:dribble_secret_2024@localhost:5432/dribble_ai
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-in-production
DEBUG=true
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

---

## 📜 License

MIT License
