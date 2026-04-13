# InfoSec Contract Review PoC (V1)

Ein Greenfield-PoC für evidenzbasierte Vertragsprüfung (InfoSec/Regulatory-Triage) aus Sicht eines IT-Dienstleisters.

## Architekturüberblick

- **Backend**: FastAPI, SQLAlchemy 2.x, Alembic, PostgreSQL
- **Frontend**: Next.js (App Router), TypeScript, deutsche Oberfläche
- **Analysekern**: deterministische Rule-Engine (Keyword/Pattern)
- **Betrieb lokal**: Docker Compose (db, backend, worker, bootstrap, frontend)

## Datenmodell (V1)

Enthaltene Kernobjekte:
- Vertrag (`Contract`)
- Dokument (`Document`)
- Abschnitt/Paragraph (`Paragraph`)
- RisikoThema (`RiskTopic`)
- Finding (`Finding`)
- Fundstelle (`EvidenceReference`)

`Finding` enthält alle geforderten Felder inklusive `scope_text`, `trigger_spans`, `heading_path`, `page_range`, `confidence`.

Guardrail: maximal **2 Findings pro Paragraph** (in der Rule-Engine erzwungen).

## Annahmen

1. Für V1 ist PDF-Import als textbasierter Fallback implementiert (`utf-8`-Decoding ohne komplexes PDF-Parsing).
2. Die Rule-Engine priorisiert Nachvollziehbarkeit vor ML-Komplexität.
3. `worker` läuft als Stub-Prozess für spätere asynchrone Jobs.
4. Frontend fokussiert auf Vertical Slice (Übersicht, Findings, Management-Risiken).

## Setup lokal (ohne Docker)

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
alembic upgrade head
python -m app.seeds
uvicorn app.main:app --reload --port 8001
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

## Docker-Start

1) ENV-Datei anlegen:
```bash
cp .env.example .env
```

2) Stack bauen/starten:
```bash
docker compose up --build -d db
```

3) Migration + Seeds:
```bash
docker compose run --rm bootstrap
```

4) Backend/Worker/Frontend starten:
```bash
docker compose up --build -d backend worker frontend
```

- Frontend: http://localhost:3001
- Backend: http://localhost:8001/docs

Alternativ alles gemeinsam:
```bash
docker compose up --build
```

## Seed ausführen

Direkt:
```bash
cd backend
python -m app.seeds
```

Docker:
```bash
docker compose run --rm bootstrap
```

Seeds sind idempotent (Upsert-Ansatz auf `external_id`/`code`; inklusive Orphan-Bereinigung bei Paragraphen/Finding-Reconciliation im Demo-Seed).

## Tests ausführen

```bash
cd backend
pytest
```

## Bekannte Grenzen von V1

- Kein echtes PDF-Layout/Parser-Modul (nur Text-Fallback).
- Keine LLM-Analyse, nur deterministische Regeln.
- Keine Authentifizierung / Mehrmandantenfähigkeit.
- Frontend ohne aufwendige UX/Filter.

## Nächster Ausbaupfad

1. Robuster PDF-Parser mit Absatz-/Seiten-Mapping.
2. Provider-Abstraktion mit optionalem LLM-Ranking zusätzlich zu Regeln.
3. Async-Pipeline über Worker/Queue.
4. Erweiterte Management-Reports und Export.
