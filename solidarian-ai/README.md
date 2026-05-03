# solidarian-ai

Servicio API en FastAPI para:

1. Resumen de causas y acciones.
2. Recomendaciones de causas por usuario.

## Arquitectura

El proyecto sigue una separacion por capas:

- domain/: entidades, puertos y contratos de casos de uso.
- application/: implementaciones de casos de uso.
- infrastructure/: adapters REST, persistencia, mapeos y resumen.
- shared/: configuracion transversal.

## Requisitos

- Python 3.12 (obligatorio segun pyproject.toml).
- PostgreSQL disponible.
- KurrentDB disponible.

## Instalacion local

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e .
```

## Configuracion

Variables principales (en .env):

- SOLIDARIAN_AI_CAUSES_AND_ACTIONS_DATABASE_URL
- SOLIDARIAN_AI_KURRENTDB_DATABASE_URL
- SOLIDARIAN_AI_QWEN_MODEL_NAME
- SOLIDARIAN_AI_QWEN_LOCAL_DIR
- SOLIDARIAN_AI_MAX_SOURCE_WORDS
- SOLIDARIAN_AI_MAX_INPUT_TOKENS
- SOLIDARIAN_AI_MAX_NEW_TOKENS
- SOLIDARIAN_AI_USE_4BIT_QUANTIZATION
- SOLIDARIAN_AI_AUTO_CREATE_SCHEMA

## Arranque local

```bash
source .venv/bin/activate
fastapi run main.py --reload
```

Health check:

```bash
curl http://localhost:8000/health
```

## Endpoints

- GET /health
- GET /api/v1/causes/{causeId}/summary
- GET /api/v1/actions/{actionId}/summary
- GET /api/v1/users/{userId}/recommendations?limit=3

La documentacion interactiva de FastAPI queda disponible en /docs cuando la API esta levantada.

## Docker

```bash
docker build -t solidarian-ai .
docker run --env-file .env -p 8000:8000 solidarian-ai
```

## Consideraciones operativas

- El endpoint de recomendaciones depende de artefactos en tf-idf/.
- El endpoint de resumen depende del modelo configurado en Qwen.
- Si no hay GPU, el resumen puede tardar mas en CPU.

## Desarrollo

```bash
source .venv/bin/activate
mypy src/
pre-commit run --all-files
```
