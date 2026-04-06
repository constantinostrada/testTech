# TechStack

A full-stack AI-powered application built with Next.js, FastAPI, PostgreSQL, and AWS SageMaker.

---

## 🧱 Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Frontend    | Next.js 14 (App Router), shadcn/ui  |
| Backend     | Python, FastAPI                     |
| Database    | PostgreSQL (via SQLAlchemy)         |
| ML / AI     | AWS SageMaker                       |
| Container   | Docker & Docker Compose             |

---

## 📁 Project Structure

```
techstack/
├── frontend/               # Next.js application
│   ├── app/                # App Router pages & layouts
│   ├── components/         # React components (shadcn/ui + custom)
│   ├── lib/                # Utilities, API client
│   └── ...
├── backend/                # FastAPI application
│   ├── app/
│   │   ├── api/            # Route handlers
│   │   ├── core/           # Config, security, DB session
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   ├── services/       # Business logic & SageMaker client
│   │   └── main.py         # FastAPI entry point
│   ├── alembic/            # Database migrations
│   └── ...
├── docker/                 # Dockerfile per service
├── docker-compose.yml      # Full stack orchestration
├── docker-compose.dev.yml  # Development overrides
└── .env.example            # Environment variable template
```

---

## 🚀 Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) & Docker Compose v2+
- [Node.js](https://nodejs.org/) 18+ (for local frontend dev)
- [Python](https://www.python.org/) 3.11+ (for local backend dev)
- AWS account with SageMaker access

---

### 1. Clone & Configure Environment

```bash
git clone <your-repo-url>
cd techstack

cp .env.example .env
# Edit .env and fill in your secrets
```

---

### 2. Run with Docker Compose (Recommended)

```bash
# Start all services (frontend, backend, postgres)
docker compose up --build

# Run in detached mode
docker compose up --build -d
```

| Service   | URL                        |
|-----------|----------------------------|
| Frontend  | http://localhost:3000      |
| Backend   | http://localhost:8000      |
| API Docs  | http://localhost:8000/docs |
| pgAdmin   | http://localhost:5050      |

---

### 3. Run Services Locally (Without Docker)

#### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt

# Apply database migrations
alembic upgrade head

# Start the dev server
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

### 4. Database Migrations

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "your migration message"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

### 5. AWS SageMaker Setup

1. Configure AWS credentials in `.env` (see `.env.example`).
2. Deploy or reference an existing SageMaker endpoint.
3. Set `SAGEMAKER_ENDPOINT_NAME` in your `.env` file.
4. The backend `SageMakerService` in `backend/app/services/sagemaker.py` handles all inference calls.

---

## 🛠 Development Workflow

### Linting & Formatting

**Frontend**
```bash
cd frontend
npm run lint        # ESLint
npm run format      # Prettier
```

**Backend**
```bash
cd backend
ruff check .        # Lint
ruff format .       # Format
mypy app/           # Type checking
```

---

## 🧪 Testing

**Frontend**
```bash
cd frontend
npm run test
```

**Backend**
```bash
cd backend
pytest
```

---

## 🐳 Docker Reference

```bash
# Rebuild a single service
docker compose build backend

# View logs
docker compose logs -f backend

# Open a shell in a container
docker compose exec backend bash
docker compose exec postgres psql -U postgres -d techstack
```

---

## 📜 Environment Variables

See `.env.example` for the full list of required variables.

---

## 📄 License

MIT
