# Microservices Architecture — README

## Overview

The original Django monolith (`backend/`) remains **100% intact and fully functional**.

This `services/` directory introduces a **parallel Microservices Architecture** — 4 independent Django services behind a lightweight API Gateway — all running alongside the original backend without modifying a single line of monolith code.

```
services/
├── common/                  # Shared utilities (service auth, HTTP client)
├── gateway/                 # API Gateway — port 8000 (same as monolith!)
├── auth-service/            # Auth & OTP — port 8001
├── chat-service/            # Chat & AI providers — port 8002
├── payment-service/         # Payments & billing — port 8003
├── research-service/        # Deep Research pipeline — port 8004
├── docker-compose.yml       # One-command Docker startup
└── start-all.ps1            # Windows PowerShell startup script
```

## Service Boundaries

| Service | Port | Owns | GoF Patterns |
|---------|------|------|--------------|
| `auth-service` | 8001 | User, OTP, UserQuota models | Facade, Template Method |
| `chat-service` | 8002 | AI chat, cache, quota deduction | Strategy, Factory, Facade, Template Method |
| `payment-service` | 8003 | PaymentMethod, Transaction, Ledger | Facade, Template Method |
| `research-service` | 8004 | Deep research pipeline, quota check | Command, Chain of Responsibility, Facade |
| `gateway` | 8000 | Reverse-proxy (no DB) | — |

## Key Design Decisions

### 1. Zero Frontend Changes
The gateway listens on **port 8000** — identical to the monolith — and exposes the **exact same `/api/*` URL structure**. The React frontend doesn't need a single change.

### 2. Shared Database (Phase 1)
All services point to the **same `db.sqlite3`** file. This avoids data duplication while microservices are being evaluated. Cross-service models are declared with `managed = False` so they can read/write without creating migrations.

### 3. Internal Service Auth
Every inter-service call carries the `X-Internal-Service-Key` header (see `common/service_auth.py`). This prevents external callers from bypassing the gateway.

### 4. GoF Patterns Preserved
All 6 patterns from the monolith are preserved verbatim inside each service:
- **Strategy** — AI providers (Gemini, OpenAI, Anthropic, Mock)
- **Factory** — `AIProviderFactory.create(model_name)`
- **Facade** — `AuthService`, `PaymentService`, `CacheService`, `QuotaService`
- **Command** — `DeepResearchCommand`
- **Chain of Responsibility** — `PlannerHandler → ResearcherHandler → SynthesizerHandler`
- **Template Method** — `BaseView.dispatch()` → `process()`
- **Singleton** — `clients.py` (Gemini, Redis, Razorpay)

## How to Run (Development — Windows)

### Option A: PowerShell Script (Recommended)
```powershell
# From the services/ directory:
.\start-all.ps1
```
Opens 5 separate console windows, one per service.

### Option B: Manually start each service
```powershell
# Auth Service
cd auth-service
python manage.py runserver 0.0.0.0:8001

# Chat Service (new terminal)
cd chat-service
python manage.py runserver 0.0.0.0:8002

# Payment Service (new terminal)
cd payment-service
python manage.py runserver 0.0.0.0:8003

# Research Service (new terminal)
cd research-service
python manage.py runserver 0.0.0.0:8004

# Gateway (new terminal)
cd gateway
python manage.py runserver 0.0.0.0:8000
```

### Option C: Docker Compose
```bash
cd services
docker-compose up --build
```

## Monolith vs Microservices

| Aspect | Monolith (`backend/`) | Microservices (`services/`) |
|--------|----------------------|----------------------------|
| Port | 8000 | Gateway: 8000 (same!) |
| DB | db.sqlite3 | shared db.sqlite3 |
| Frontend | unchanged | unchanged |
| Deployability | single process | independent scaling |
| Fault isolation | none | per-service |
| Status | ✅ intact | ✅ ready to run |

## Environment Variables

Each service has its own `.env` file. The **`INTERNAL_SERVICE_KEY`** must be the **same value** across all services. Change `dev-internal-key-change-in-prod` to a strong random value before production deployment.
