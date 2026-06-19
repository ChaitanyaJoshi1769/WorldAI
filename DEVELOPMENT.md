# Atlas Worlds - Development Guide

## Quick Start (5 minutes)

### Prerequisites
- Docker & Docker Compose
- Git
- Node.js 20+ (for local gateway development)
- Python 3.11+ (for local auth service development)

### Start Local Development Stack

```bash
# Clone repository
git clone https://github.com/ChaitanyaJoshi1769/WorldAI.git
cd WorldAI

# Start all services
docker-compose -f docker-compose.dev.yml up -d

# Services are now available:
# - Gateway: http://localhost:8000
# - Auth: http://localhost:8001
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
```

### Verify Installation

```bash
# Check services health
curl http://localhost:8000/health
curl http://localhost:8001/health

# Check database
psql postgresql://atlas:atlas@localhost:5432/atlas_dev -c "SELECT version();"

# Check Redis
redis-cli ping
```

---

## Local Development (Without Docker)

### Auth Service (Python)

```bash
cd services/auth

# Install dependencies
pip install poetry
poetry install

# Set environment
cp .env.example .env

# Run migrations
alembic upgrade head

# Start development server
poetry run uvicorn auth.main:app --reload --host 0.0.0.0 --port 8001
```

### Gateway Service (Node.js)

```bash
cd services/gateway

# Install dependencies
npm install

# Set environment
cp .env.example .env

# Start development server
npm run dev
```

---

## Project Structure

```
WorldAI/
├── apps/                  # Client applications
│   ├── web/              # Next.js frontend
│   ├── desktop/          # Electron desktop app
│   ├── mobile/           # React Native mobile
│   └── admin/            # Admin dashboard
│
├── services/             # Backend microservices
│   ├── auth/             # Authentication service (Python/FastAPI)
│   ├── gateway/          # API Gateway (Node.js/Express)
│   ├── users/            # User service (TODO: Phase 2)
│   ├── organizations/    # Organization service (TODO: Phase 2)
│   ├── datasets/         # Dataset management (TODO: Phase 3)
│   ├── world-models/     # World model training (TODO: Phase 3)
│   ├── simulation/       # Simulation engine (TODO: Phase 4)
│   └── ...
│
├── packages/             # Shared libraries
│   ├── ui/               # React component library
│   ├── sdk/              # TypeScript SDK
│   ├── cli/              # CLI tool
│   └── ...
│
├── infrastructure/       # Infrastructure as Code
│   ├── kubernetes/       # K8s manifests
│   ├── terraform/        # Terraform configs
│   └── docker/           # Docker configurations
│
├── docs/                 # Documentation
├── research/             # Research and experiments
├── ARCHITECTURE.md       # System architecture
├── PHASE1_IMPLEMENTATION.md
└── docker-compose.dev.yml
```

---

## Common Tasks

### Run Tests

```bash
# Python services
cd services/auth
poetry run pytest tests/

# Node services
cd services/gateway
npm run test

# All services
./scripts/test-all.sh
```

### Linting & Formatting

```bash
# Python
cd services/auth
poetry run ruff check auth/
poetry run black auth/

# Node
cd services/gateway
npm run lint
npm run format
```

### Database Migrations

```bash
cd services/auth

# Create new migration
alembic revision --autogenerate -m "Add users table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### View Logs

```bash
# All services
docker-compose -f docker-compose.dev.yml logs -f

# Specific service
docker-compose -f docker-compose.dev.yml logs -f auth
docker-compose -f docker-compose.dev.yml logs -f gateway

# Follow last 100 lines
docker-compose -f docker-compose.dev.yml logs --tail=100 -f
```

### Stop Services

```bash
docker-compose -f docker-compose.dev.yml down

# Stop and remove volumes
docker-compose -f docker-compose.dev.yml down -v
```

---

## API Testing

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "SecurePass123!",
    "first_name": "Test",
    "last_name": "User"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### Using Postman/Insomnia

See `docs/api/` for complete API documentation and Postman collection.

---

## Environment Variables

### Gateway (.env)
```
NODE_ENV=development
PORT=8000
HOST=0.0.0.0
LOG_LEVEL=debug
AUTH_SERVICE_URL=http://localhost:8001
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
RATE_LIMIT_ENABLED=true
```

### Auth Service (.env)
```
DATABASE_URL=postgresql://atlas:atlas@localhost:5432/atlas_dev
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
DEBUG=true
JWT_SECRET_KEY=dev-secret-key-change-in-production
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:8000
```

---

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000
kill -9 <PID>

# Or use a different port
docker-compose -f docker-compose.dev.yml up -e "GATEWAY_PORT=8001"
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose -f docker-compose.dev.yml logs postgres

# Check connection string
psql postgresql://atlas:atlas@localhost:5432/atlas_dev

# Reset database
docker-compose -f docker-compose.dev.yml down -v
docker-compose -f docker-compose.dev.yml up -d postgres
```

### Redis Connection Issues

```bash
# Check Redis is running
docker-compose -f docker-compose.dev.yml logs redis

# Test connection
redis-cli -h localhost -p 6379 ping
```

### Service Communication Issues

```bash
# Check if services can reach each other
docker exec atlas-gateway curl -I http://auth:8001/health

# Check network
docker network inspect atlas-network
```

---

## Performance Optimization

### Local Development

- **Disable hot reload** in production-like testing: `npm run build && npm run start`
- **Enable caching**: Redis is running in docker-compose
- **Monitor metrics**: Run monitoring stack with `docker-compose --profile monitoring up`

### Code Quality

- Lint before committing: `npm run lint && poetry run ruff check`
- Run tests: `npm run test && poetry run pytest`
- Type check: `npm run typecheck && poetry run mypy`

---

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes and test locally
3. Lint and format: `npm run lint && npm run format`
4. Commit with meaningful message
5. Push and create Pull Request
6. CI/CD pipeline will run automatically

---

## Useful Resources

- [API Documentation](./docs/api/README.md)
- [Architecture](./ARCHITECTURE.md)
- [Database Schema](./DATABASE_SCHEMA.md)
- [Phase 1 Implementation](./PHASE1_IMPLEMENTATION.md)

---

**Last Updated**: 2026-06-19
