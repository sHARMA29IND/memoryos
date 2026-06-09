# Deployment Guide

## Quick Start (Docker Compose)

```bash
git clone https://github.com/your-org/memoryos
cd memoryos
bash deployment/scripts/start.sh
```

The script will:
1. Copy `.env.example` → `.env` (edit secrets first)
2. Generate a self-signed SSL cert
3. Build all Docker images
4. Start databases and wait for health checks
5. Run Alembic migrations
6. Start all services

## Manual Setup

### 1. Configure environment
```bash
cp .env.example .env
# Edit .env — set all passwords and secret keys
```

### 2. Start databases only
```bash
docker compose up -d postgres qdrant neo4j redis
sleep 30
```

### 3. Run migrations
```bash
docker compose run --rm backend alembic upgrade head
```

### 4. Start all services
```bash
docker compose up -d
```

## Services and Ports

| Service | Internal Port | Exposed via NGINX |
|---------|--------------|-------------------|
| Backend API | 8000 | /api/, /docs |
| Frontend | 3000 | / |
| PostgreSQL | 5432 | Not exposed |
| Qdrant | 6333 | Not exposed |
| Neo4j | 7687 | Not exposed |
| Redis | 6379 | Not exposed |
| NGINX | 80, 443 | Public |

## Production SSL

Replace the self-signed cert with a real certificate:
```bash
# Using Let's Encrypt (certbot)
certbot certonly --standalone -d yourdomain.com
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem deployment/nginx/ssl/cert.pem
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem deployment/nginx/ssl/key.pem
docker compose restart nginx
```

## Environment Variables

See `.env.example` for all variables. Critical ones:

| Variable | Description |
|----------|-------------|
| `APP_SECRET_KEY` | 64-char random string |
| `JWT_SECRET_KEY` | 64-char random string |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `NEO4J_PASSWORD` | Neo4j password |
| `EMBEDDING_DEVICE` | `cpu` or `cuda` |
| `DEFAULT_LLM_PROVIDER` | `ollama`, `openai`, `vllm`, `lm_studio` |

## GPU Acceleration

For RTX 3050 or better:
```env
EMBEDDING_DEVICE=cuda
```
The embedding model will use GPU for faster inference.

## Kubernetes

```bash
# Create secrets
kubectl create secret generic memoryos-secrets --from-env-file=.env

# Deploy
kubectl apply -f deployment/k8s/deployment.yaml
```

## Updating

```bash
git pull
docker compose build backend frontend
docker compose run --rm backend alembic upgrade head
docker compose up -d
```
