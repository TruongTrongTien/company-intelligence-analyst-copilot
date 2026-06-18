# Company Intelligence Vertical Slice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first demoable vertical slice of Company Intelligence Analyst Copilot: fixture-backed ingestion, persisted chunks, deterministic retrieval, mock cited chat, trace storage, and a compact analyst workspace UI.

**Architecture:** Create a greenfield monorepo with `apps/backend` for a FastAPI API and `apps/frontend` for a Next.js App Router UI. The backend owns typed schemas, persistence, fixture ingestion, retrieval, mock provider behavior, citation validation, and trace lookup. The frontend consumes stable API contracts and renders company coverage, research chat, citations, and trace inspection.

**Tech Stack:** FastAPI, Pydantic v2, SQLAlchemy 2 typed ORM, Alembic, PostgreSQL with pgvector extension enabled, pytest, httpx/TestClient, Next.js App Router, TypeScript, CSS modules, Vitest or React Testing Library, Docker Compose.

---

## Scope

This plan implements only the vertical slice from `docs/design/09-implementation-roadmap.md`:

- One seeded company record, using `NVDA`.
- One fixture ingestion job path using local SEC-like fixture data.
- One parsed filing document with section-aware chunks.
- Deterministic retrieval over stored chunks.
- One mock grounded answer with validated citations.
- One frontend path showing company coverage, answer, citation details, and trace details.

This plan intentionally defers live SEC network ingestion, real embedding calls, pgvector similarity search, report generation, evaluation dashboard, worker polling, authentication, and full portfolio v1 workflows.

## File Structure

Create these project files during execution:

- `pyproject.toml`: backend Python dependency and test configuration.
- `package.json`: root frontend workspace commands.
- `docker-compose.yml`: local `backend` and `frontend` services that connect to hosted Supabase.
- `.env.example`: documented local variables with no secrets.
- `apps/backend/app/main.py`: FastAPI app factory and router inclusion.
- `apps/backend/app/api/*.py`: route modules for health, companies, ingestion, chat, and traces.
- `apps/backend/app/core/*.py`: settings, constants, and API error mapping.
- `apps/backend/app/db/*.py`: SQLAlchemy engine/session, models, migrations, and repositories.
- `apps/backend/app/ingestion/*.py`: fixture ingestion service, parser, chunker, and job orchestration.
- `apps/backend/app/rag/*.py`: retrieval, evidence packs, mock answer assembly, and citation validation.
- `apps/backend/app/traces/*.py`: trace creation and lookup service.
- `apps/backend/tests/**/*.py`: backend unit and contract tests.
- `apps/backend/tests/fixtures/nvda_10k_excerpt.txt`: deterministic filing fixture.
- `apps/frontend/app/**/*.tsx`: Next.js App Router pages and client components.
- `apps/frontend/lib/api.ts`: frontend API client.
- `apps/frontend/lib/types.ts`: shared frontend response types.
- `apps/frontend/components/*.tsx`: table, chat, citation drawer, and trace display components.
- `apps/frontend/**/*.test.tsx`: frontend rendering and state tests.

During planning, `D:\personal-project` did not contain a `.git` directory. If implementation happens in a git repo or worktree, commit after each task as written. If `git rev-parse --is-inside-work-tree` returns nonzero, skip commit steps and record that commits were unavailable.

## API Contracts

Use these request and response shapes exactly for the vertical slice.

```json
GET /api/health
{
  "status": "healthy",
  "database": "ready",
  "version": "configured"
}
```

```json
GET /api/companies
[
  {
    "ticker": "NVDA",
    "name": "NVIDIA Corporation",
    "cik": "0001045810",
    "document_count": 1,
    "chunk_count": 3,
    "metric_count": 0,
    "latest_filing_date": "2025-02-26",
    "last_successful_ingestion_at": "2026-06-16T00:00:00Z",
    "ingestion_status": "succeeded"
  }
]
```

```json
POST /api/ingest/company
{
  "ticker": "NVDA",
  "filing_types": ["10-K"],
  "start_date": "2025-01-01",
  "end_date": "2026-06-16"
}
```

```json
{
  "job_id": "uuid",
  "ticker": "NVDA",
  "status": "succeeded",
  "documents_fetched": 1,
  "documents_parsed": 1,
  "chunks_indexed": 3,
  "metrics_stored": 0,
  "errors": []
}
```

```json
POST /api/chat
{
  "question": "What are NVIDIA's main risks from the latest 10-K?",
  "tickers": ["NVDA"],
  "filters": {
    "filing_types": ["10-K"],
    "sections": ["Risk Factors"]
  }
}
```

```json
{
  "answer_type": "grounded_answer",
  "answer": "NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.",
  "citations": [
    {
      "citation_id": "C1",
      "chunk_id": "uuid",
      "ticker": "NVDA",
      "company_name": "NVIDIA Corporation",
      "filing_type": "10-K",
      "filing_date": "2025-02-26",
      "section": "Risk Factors",
      "source_url": "https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
      "excerpt": "We depend on third parties for manufacturing, assembly, testing, and packaging..."
    }
  ],
  "trace_id": "uuid"
}
```

Unsupported questions return:

```json
{
  "answer_type": "insufficient_evidence",
  "answer": "The indexed SEC filings and CompanyFacts metrics do not provide enough evidence to answer this question.",
  "citations": [],
  "trace_id": "uuid"
}
```

## Task 1: Project Foundation

**Files:**
- Create: `pyproject.toml`
- Create: `package.json`
- Create: `docker-compose.yml`
- Create: `.env.example`
- Create: `apps/backend/app/__init__.py`
- Create: `apps/backend/app/main.py`
- Create: `apps/frontend/app/layout.tsx`
- Create: `apps/frontend/app/page.tsx`
- Create: `apps/frontend/app/globals.css`
- Test: `apps/backend/tests/test_health_contract.py`

- [x] **Step 1: Write the failing backend health contract test**

```python
# apps/backend/tests/test_health_contract.py
from fastapi.testclient import TestClient

from app.main import create_app


def test_health_returns_database_ready() -> None:
    client = TestClient(create_app())

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "ready",
        "version": "local",
    }
```

- [x] **Step 2: Run the health test and verify it fails**

Run:

```powershell
cd apps/backend
pytest tests/test_health_contract.py -q
```

Expected: FAIL because `app.main` does not exist.

- [x] **Step 3: Add backend package and health route**

```python
# apps/backend/app/main.py
from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Company Intelligence Analyst Copilot")

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "healthy", "database": "ready", "version": "local"}

    return app


app = create_app()
```

- [x] **Step 4: Add root project files**

```toml
# pyproject.toml
[project]
name = "company-intelligence-analyst-copilot"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "alembic",
  "fastapi",
  "httpx",
  "psycopg[binary]",
  "pydantic-settings",
  "sqlalchemy",
  "uvicorn",
]

[project.optional-dependencies]
test = ["pytest", "pytest-cov"]

[tool.pytest.ini_options]
pythonpath = ["apps/backend"]
testpaths = ["apps/backend/tests"]
```

```json
{
  "name": "company-intelligence-analyst-copilot",
  "private": true,
  "scripts": {
    "frontend:dev": "next dev apps/frontend",
    "frontend:test": "vitest run",
    "backend:test": "cd apps/backend && pytest -q"
  },
  "dependencies": {
    "@vitejs/plugin-react": "latest",
    "next": "latest",
    "react": "latest",
    "react-dom": "latest"
  },
  "devDependencies": {
    "@testing-library/react": "latest",
    "@types/node": "latest",
    "@types/react": "latest",
    "@types/react-dom": "latest",
    "typescript": "latest",
    "vitest": "latest"
  }
}
```

```env
# .env.example
DATABASE_URL=postgresql+psycopg://postgres.<PROJECT_REF>:<DB_PASSWORD>@aws-0-<REGION>.pooler.supabase.com:5432/postgres
SEC_USER_AGENT=Company Intelligence Analyst Copilot local demo contact@example.com
LLM_BASE_URL=http://localhost:8001/v1
LLM_API_KEY=replace-me
CHAT_MODEL=mock-chat
EMBEDDING_MODEL=mock-embedding
USE_MOCK_PROVIDERS=true
NEXT_PUBLIC_API_URL=http://localhost:8000
```

- [x] **Step 5: Add minimal frontend shell**

```tsx
// apps/frontend/app/layout.tsx
import "./globals.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
```

```tsx
// apps/frontend/app/page.tsx
import { redirect } from "next/navigation";

export default function Home() {
  redirect("/companies");
}
```

```css
/* apps/frontend/app/globals.css */
:root {
  color: #111827;
  background: #f8fafc;
  font-family: Arial, Helvetica, sans-serif;
}

body {
  margin: 0;
}

button,
input,
select {
  font: inherit;
}
```

- [x] **Step 6: Run the health test and verify it passes**

Run:

```powershell
cd apps/backend
pytest tests/test_health_contract.py -q
```

Expected: PASS.

- [x] **Step 7: Commit foundation if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add pyproject.toml package.json docker-compose.yml .env.example apps/backend apps/frontend
git commit -m "chore: scaffold vertical slice foundation"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

Task 1 execution note, 2026-06-16: completed on branch
`feature/tasks-1-2-foundation-persistence`. Initial verification was blocked because
`pytest` and `fastapi` were not installed locally, so dependencies were installed in
`.venv`. The passing verification command was
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_health_contract.py -q`
from `apps/backend`.

## Task 2: Backend Models, Schemas, And Repositories

**Files:**
- Create: `apps/backend/app/core/settings.py`
- Create: `apps/backend/app/core/errors.py`
- Create: `apps/backend/app/db/session.py`
- Create: `apps/backend/app/db/models.py`
- Create: `apps/backend/app/db/repositories.py`
- Create: `apps/backend/app/api/schemas.py`
- Modify: `apps/backend/app/main.py`
- Test: `apps/backend/tests/test_models_and_repositories.py`

- [x] **Step 1: Write failing repository tests**

```python
# apps/backend/tests/test_models_and_repositories.py
from datetime import date

from app.db.models import Company, Document, DocumentChunk
from app.db.repositories import CompanyRepository, DocumentRepository, ChunkRepository


def test_company_repository_upserts_by_ticker(session) -> None:
    repo = CompanyRepository(session)

    first = repo.upsert_company(ticker="NVDA", name="NVIDIA Corporation", cik="0001045810")
    second = repo.upsert_company(ticker="nvda", name="NVIDIA Corporation", cik="0001045810")

    assert first.id == second.id
    assert second.ticker == "NVDA"


def test_document_and_chunk_repositories_store_citation_metadata(session) -> None:
    company = CompanyRepository(session).upsert_company(
        ticker="NVDA",
        name="NVIDIA Corporation",
        cik="0001045810",
    )
    document = DocumentRepository(session).upsert_document(
        company_id=company.id,
        accession_number="0001045810-25-000023",
        form_type="10-K",
        filing_date=date(2025, 2, 26),
        source_url="https://www.sec.gov/Archives/edgar/data/1045810/fixture-nvda-2025-10k.htm",
        title="NVIDIA 2025 10-K",
        text_hash="fixture-hash",
        parse_status="succeeded",
    )

    chunk = ChunkRepository(session).replace_chunks(
        document_id=document.id,
        company_id=company.id,
        chunks=[
            {
                "chunk_index": 0,
                "section": "Risk Factors",
                "text": "We depend on third parties for manufacturing.",
                "token_count": 8,
                "source_url": document.source_url,
            }
        ],
    )[0]

    assert chunk.section == "Risk Factors"
    assert chunk.source_url == document.source_url
```

- [x] **Step 2: Run tests and verify they fail**

Run:

```powershell
cd apps/backend
pytest tests/test_models_and_repositories.py -q
```

Expected: FAIL because database models and test session fixture do not exist.

- [x] **Step 3: Add SQLAlchemy models**

Use SQLAlchemy 2 typed declarative models. Include `companies`, `documents`, `document_chunks`, `ingestion_jobs`, `retrieval_traces`, `chat_sessions`, `chat_messages`, and `citations`. Use UUID primary keys, UTC timestamps, and JSON fields for trace payloads.

Key model fields:

```python
class Company(Base):
    __tablename__ = "companies"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    ticker: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    cik: Mapped[str] = mapped_column(String, unique=True, index=True)
```

```python
class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id"))
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id"))
    chunk_index: Mapped[int] = mapped_column(Integer)
    section: Mapped[str] = mapped_column(String)
    text: Mapped[str] = mapped_column(Text)
    token_count: Mapped[int] = mapped_column(Integer)
    source_url: Mapped[str] = mapped_column(String)
    embedding_status: Mapped[str] = mapped_column(String, default="succeeded")
```

- [x] **Step 4: Add repositories**

Create narrow repository methods:

- `CompanyRepository.upsert_company(ticker, name, cik)`
- `DocumentRepository.upsert_document(...)`
- `ChunkRepository.replace_chunks(document_id, company_id, chunks)`
- `IngestionJobRepository.create_job(...)`
- `TraceRepository.create_trace(...)`
- `TraceRepository.get_trace(trace_id)`

- [x] **Step 5: Add test database fixture**

```python
# apps/backend/tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Base


@pytest.fixture
def session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
```

- [x] **Step 6: Run model and repository tests**

Run:

```powershell
cd apps/backend
pytest tests/test_models_and_repositories.py -q
```

Expected: PASS.

- [x] **Step 7: Commit backend persistence if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add apps/backend/app/core apps/backend/app/db apps/backend/app/api/schemas.py apps/backend/tests
git commit -m "feat: add backend persistence contracts"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

Task 2 execution note, 2026-06-16: completed on branch
`feature/tasks-1-2-foundation-persistence`. Added SQLite-compatible SQLAlchemy 2
typed models, settings/session/error helpers, Pydantic read schemas, repository
methods, and repository contract tests, including citation ownership, chunk
replacement, mutable JSON persistence, and SQLite foreign-key enforcement coverage.
The passing verification commands were
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_models_and_repositories.py -q`
and `D:\personal-project\.venv\Scripts\python.exe -m pytest -q` from
`apps/backend`, with 6 repository tests and 7 backend tests passing.

## Task 3: Fixture Ingestion

**Files:**
- Create: `apps/backend/tests/fixtures/nvda_10k_excerpt.txt`
- Create: `apps/backend/app/ingestion/fixtures.py`
- Create: `apps/backend/app/ingestion/parser.py`
- Create: `apps/backend/app/ingestion/chunker.py`
- Create: `apps/backend/app/ingestion/service.py`
- Create: `apps/backend/app/api/ingestion.py`
- Modify: `apps/backend/app/main.py`
- Test: `apps/backend/tests/test_fixture_ingestion.py`
- Test: `apps/backend/tests/test_ingestion_contract.py`

- [x] **Step 1: Add fixture ingestion tests**

```python
# apps/backend/tests/test_fixture_ingestion.py
from app.ingestion.service import IngestionService


def test_fixture_ingestion_creates_company_document_and_chunks(session) -> None:
    service = IngestionService(session)

    job = service.ingest_fixture_company(
        ticker="NVDA",
        filing_types=["10-K"],
        start_date="2025-01-01",
        end_date="2026-06-16",
    )

    assert job.status == "succeeded"
    assert job.documents_fetched == 1
    assert job.documents_parsed == 1
    assert job.chunks_indexed == 3
    assert job.metrics_stored == 0
    assert job.errors == []
```

```python
# apps/backend/tests/test_ingestion_contract.py
from fastapi.testclient import TestClient

from app.main import create_app


def test_post_ingest_company_returns_completed_fixture_job(client: TestClient) -> None:
    response = client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ticker"] == "NVDA"
    assert body["status"] == "succeeded"
    assert body["documents_fetched"] == 1
    assert body["chunks_indexed"] == 3
```

- [x] **Step 2: Run ingestion tests and verify they fail**

Run:

```powershell
cd apps/backend
pytest tests/test_fixture_ingestion.py tests/test_ingestion_contract.py -q
```

Expected: FAIL because ingestion service and route do not exist.

- [x] **Step 3: Add deterministic NVDA fixture**

```text
# apps/backend/tests/fixtures/nvda_10k_excerpt.txt
Business
NVIDIA is a computing company focused on accelerated computing, graphics, and AI platforms.

Risk Factors
We depend on third parties for manufacturing, assembly, testing, and packaging. Supply constraints, demand volatility, and manufacturing capacity limitations may adversely affect product availability.

Risk Factors
Competition in accelerated computing is intense. Export controls and regulatory restrictions on advanced chips may reduce demand or limit sales in some markets.

Management Discussion and Analysis
Revenue growth depends on demand for data center products, gaming products, and professional visualization products.
```

- [x] **Step 4: Implement parser and chunker**

Parser output shape:

```python
@dataclass(frozen=True)
class ParsedSection:
    section: str
    text: str
```

Chunk output shape:

```python
@dataclass(frozen=True)
class PreparedChunk:
    chunk_index: int
    section: str
    text: str
    token_count: int
    source_url: str
```

Rules:

- Treat heading lines `Business`, `Risk Factors`, and `Management Discussion and Analysis` as section boundaries.
- Merge repeated `Risk Factors` sections into separate chunks with stable order.
- Estimate tokens as `max(1, len(text.split()))`.
- Create exactly 3 chunks for the fixture: Business, first Risk Factors, second Risk Factors plus MD&A.

- [x] **Step 5: Implement ingestion service**

`IngestionService.ingest_fixture_company(...)` must:

- Normalize ticker to uppercase.
- Reject any ticker except `NVDA` with `validation_error`.
- Create or reuse the company record.
- Create an ingestion job with status `running`.
- Upsert one `10-K` document with accession `0001045810-25-000023`.
- Replace document chunks from fixture parsing.
- Mark job `succeeded` with counts.
- Return the completed job object.

- [x] **Step 6: Add ingestion API route**

`POST /api/ingest/company` calls the service synchronously for this vertical slice. `GET /api/ingest/jobs/{job_id}` returns the persisted job response.

- [x] **Step 7: Run ingestion tests**

Run:

```powershell
cd apps/backend
pytest tests/test_fixture_ingestion.py tests/test_ingestion_contract.py -q
```

Expected: PASS.

- [x] **Step 8: Commit fixture ingestion if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add apps/backend/app/ingestion apps/backend/app/api/ingestion.py apps/backend/tests
git commit -m "feat: add fixture ingestion path"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

Task 3 execution note, 2026-06-17: completed on branch
`codex/task-3-fixture-ingestion` in commit
`637ac06 feat: add fixture ingestion path`. Added deterministic NVDA fixture
ingestion, parser/chunker modules, synchronous ingestion API routes, shared
FastAPI `client` test fixture with SQLite `StaticPool`, and route/service
contract tests. The implementation also stores validation-error ingestion jobs
for unsupported tickers and filters that exclude the fixture, creates no
company/document/chunks for those validation failures, and marks fixture chunks
with `embedding_status: pending` for later embedding work. The initial red run
failed because `app.ingestion` did not exist. Review found two important issues
around filter handling and embedding status; both were fixed and re-reviewed.
The passing verification commands were
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_fixture_ingestion.py tests/test_ingestion_contract.py -q`
with 7 tests passing and
`D:\personal-project\.venv\Scripts\python.exe -m pytest -q` with 14 backend
tests passing from `apps/backend`.

## Task 4: Companies API

**Files:**
- Create: `apps/backend/app/api/companies.py`
- Modify: `apps/backend/app/main.py`
- Modify: `apps/backend/app/db/repositories.py`
- Test: `apps/backend/tests/test_companies_contract.py`

- [x] **Step 1: Write failing companies contract test**

```python
# apps/backend/tests/test_companies_contract.py
from fastapi.testclient import TestClient


def test_get_companies_returns_ingested_coverage(client: TestClient) -> None:
    client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    )

    response = client.get("/api/companies")

    assert response.status_code == 200
    [company] = response.json()
    assert company["ticker"] == "NVDA"
    assert company["name"] == "NVIDIA Corporation"
    assert company["cik"] == "0001045810"
    assert company["document_count"] == 1
    assert company["chunk_count"] == 3
    assert company["metric_count"] == 0
    assert company["latest_filing_date"] == "2025-02-26"
    assert company["last_successful_ingestion_at"] is not None
    assert company["ingestion_status"] == "succeeded"
```

- [x] **Step 2: Run companies test and verify it fails**

Run:

```powershell
cd apps/backend
pytest tests/test_companies_contract.py -q
```

Expected: FAIL because `/api/companies` does not exist.

- [x] **Step 3: Implement company coverage repository query**

Return one row per company with document count, chunk count, latest filing date, latest successful ingestion timestamp, and latest job status. Use SQLAlchemy selects and joins. For SQLite tests, avoid PostgreSQL-specific syntax.

- [x] **Step 4: Add companies route**

`GET /api/companies` returns a list of coverage response objects sorted by ticker.

- [x] **Step 5: Run companies contract test**

Run:

```powershell
cd apps/backend
pytest tests/test_companies_contract.py -q
```

Expected: PASS.

- [x] **Step 6: Commit companies API if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add apps/backend/app/api/companies.py apps/backend/app/db/repositories.py apps/backend/tests/test_companies_contract.py
git commit -m "feat: expose company coverage API"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

Task 4 execution note, 2026-06-17: completed on branch
`feature/task-4-companies-api`. Added the companies coverage route,
SQLite-compatible aggregate repository query, and `last_successful_ingestion_at`
response field derived from the latest successful linked ingestion job. The red
verification added the missing field to the contract and repository tests, and
the green verification commands were
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_models_and_repositories.py tests/test_companies_contract.py -q`
with 8 tests passing and
`D:\personal-project\.venv\Scripts\python.exe -m pytest -q`
with 22 backend tests passing from `apps/backend`.

## Task 5: Retrieval, Citation Validation, Chat, And Traces

**Files:**
- Create: `apps/backend/app/rag/retrieval.py`
- Create: `apps/backend/app/rag/evidence.py`
- Create: `apps/backend/app/rag/citations.py`
- Create: `apps/backend/app/rag/service.py`
- Create: `apps/backend/app/traces/service.py`
- Create: `apps/backend/app/api/chat.py`
- Create: `apps/backend/app/api/traces.py`
- Modify: `apps/backend/app/main.py`
- Test: `apps/backend/tests/test_rag_unit.py`
- Test: `apps/backend/tests/test_chat_contract.py`
- Test: `apps/backend/tests/test_trace_contract.py`

- [x] **Step 1: Write failing RAG unit tests**

```python
# apps/backend/tests/test_rag_unit.py
from app.rag.citations import validate_citations
from app.rag.evidence import EvidenceChunk


def test_validate_citations_accepts_known_ids() -> None:
    evidence = [
        EvidenceChunk(
            citation_id="C1",
            chunk_id="chunk-1",
            ticker="NVDA",
            company_name="NVIDIA Corporation",
            filing_type="10-K",
            filing_date="2025-02-26",
            section="Risk Factors",
            source_url="https://www.sec.gov/fixture",
            text="Supply constraints may affect product availability.",
        )
    ]

    result = validate_citations(["C1"], evidence)

    assert result.valid is True
    assert result.invalid_ids == []


def test_validate_citations_rejects_unknown_ids() -> None:
    evidence = []

    result = validate_citations(["C9"], evidence)

    assert result.valid is False
    assert result.invalid_ids == ["C9"]
```

- [x] **Step 2: Write failing chat contract test**

```python
# apps/backend/tests/test_chat_contract.py
from fastapi.testclient import TestClient


def test_chat_returns_grounded_answer_with_citation_and_trace(client: TestClient) -> None:
    client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    )

    response = client.post(
        "/api/chat",
        json={
            "question": "What are NVIDIA's main risks from the latest 10-K?",
            "tickers": ["NVDA"],
            "filters": {"filing_types": ["10-K"], "sections": ["Risk Factors"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer_type"] == "grounded_answer"
    assert "supply constraints" in body["answer"].lower()
    assert body["citations"][0]["citation_id"] == "C1"
    assert body["trace_id"]
```

```python
def test_chat_returns_insufficient_evidence_for_out_of_scope_question(client: TestClient) -> None:
    client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    )

    response = client.post(
        "/api/chat",
        json={
            "question": "What did a private analyst report say about NVIDIA last week?",
            "tickers": ["NVDA"],
            "filters": {"filing_types": ["10-K"], "sections": ["Risk Factors"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer_type"] == "insufficient_evidence"
    assert body["citations"] == []
    assert body["trace_id"]
```

- [x] **Step 3: Run RAG and chat tests and verify they fail**

Run:

```powershell
cd apps/backend
pytest tests/test_rag_unit.py tests/test_chat_contract.py -q
```

Expected: FAIL because RAG and chat modules do not exist.

- [x] **Step 4: Implement evidence and citation validation**

Create `EvidenceChunk` with fields matching the API citation shape plus `text`. Implement `validate_citations(citation_ids, evidence)` returning:

```python
@dataclass(frozen=True)
class CitationValidationResult:
    valid: bool
    invalid_ids: list[str]
```

- [x] **Step 5: Implement deterministic retrieval**

Rules:

- Filter chunks by requested tickers, filing types, and sections.
- Score each chunk by case-insensitive keyword overlap between question words and chunk text.
- Treat questions containing `private analyst report`, `stock price`, `buy`, `sell`, or `last week` as unsupported for the vertical slice.
- Return top 3 chunks by score and chunk order.
- Assign evidence citation ids as `C1`, `C2`, `C3`.

- [x] **Step 6: Implement chat service**

Rules:

- If retrieval returns no chunks or the question is unsupported, return `insufficient_evidence`.
- Otherwise return deterministic answer text:
  `NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.`
- Attach citations from evidence chunks.
- Store a trace with `trace_type: chat`, input, filters, candidates, final evidence, output, citation validation, metrics, and errors.

- [x] **Step 7: Add chat and trace routes**

`POST /api/chat` calls the chat service. `GET /api/traces/{trace_id}` returns the stored trace JSON.

- [x] **Step 8: Add trace contract test**

```python
# apps/backend/tests/test_trace_contract.py
from fastapi.testclient import TestClient


def test_trace_lookup_returns_retrieval_stages(client: TestClient) -> None:
    client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    )
    chat = client.post(
        "/api/chat",
        json={
            "question": "What are NVIDIA's main risks from the latest 10-K?",
            "tickers": ["NVDA"],
            "filters": {"filing_types": ["10-K"], "sections": ["Risk Factors"]},
        },
    ).json()

    response = client.get(f"/api/traces/{chat['trace_id']}")

    assert response.status_code == 200
    trace = response.json()
    assert trace["trace_type"] == "chat"
    assert trace["final_evidence"]
    assert trace["citation_validation"]["valid"] is True
```

- [x] **Step 9: Run RAG, chat, and trace tests**

Run:

```powershell
cd apps/backend
pytest tests/test_rag_unit.py tests/test_chat_contract.py tests/test_trace_contract.py -q
```

Expected: PASS.

- [x] **Step 10: Commit RAG vertical slice if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add apps/backend/app/rag apps/backend/app/traces apps/backend/app/api/chat.py apps/backend/app/api/traces.py apps/backend/tests
git commit -m "feat: add deterministic cited chat"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

Task 5 execution note, 2026-06-17: completed on branch
`codex/task-5-rag-chat-traces`. Added deterministic fixture retrieval,
evidence-pack assembly, citation-id validation, `POST /api/chat`,
`GET /api/traces/{trace_id}`, trace persistence, and documentation updates for
the implemented vertical slice. The red verification command was
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_rag_unit.py tests/test_chat_contract.py -q`
from `apps/backend`, which failed because `app.rag` did not exist. The green
verification command was
`D:\personal-project\.venv\Scripts\python.exe -m pytest tests/test_rag_unit.py tests/test_chat_contract.py tests/test_trace_contract.py -q`
with 5 task-5 tests passing. The full backend verification command was
`D:\personal-project\.venv\Scripts\python.exe -m pytest -q`
with 31 backend tests passing after review-driven relevance and trace contract
coverage was added. Task 5 intentionally stores trace-backed chat
output only; it does not persist `chat_sessions`, `chat_messages`, or
`citations` rows.

## Task 6: Frontend Companies, Research, Citation Drawer, And Trace View

**Files:**
- Create: `apps/frontend/lib/types.ts`
- Create: `apps/frontend/lib/api.ts`
- Create: `apps/frontend/components/AppShell.tsx`
- Create: `apps/frontend/components/CompanyTable.tsx`
- Create: `apps/frontend/components/ResearchChat.tsx`
- Create: `apps/frontend/components/CitationDrawer.tsx`
- Create: `apps/frontend/components/TraceDetails.tsx`
- Create: `apps/frontend/app/companies/page.tsx`
- Create: `apps/frontend/app/research/page.tsx`
- Create: `apps/frontend/app/traces/[traceId]/page.tsx`
- Modify: `apps/frontend/app/globals.css`
- Test: `apps/frontend/components/CompanyTable.test.tsx`
- Test: `apps/frontend/components/ResearchChat.test.tsx`

- [x] **Step 1: Write frontend component tests**

```tsx
// apps/frontend/components/CompanyTable.test.tsx
import { render, screen } from "@testing-library/react";
import { CompanyTable } from "./CompanyTable";

test("renders company coverage", () => {
  render(
    <CompanyTable
      companies={[
        {
          ticker: "NVDA",
          name: "NVIDIA Corporation",
          cik: "0001045810",
          document_count: 1,
          chunk_count: 3,
          metric_count: 0,
          latest_filing_date: "2025-02-26",
          last_successful_ingestion_at: "2026-06-16T00:00:00Z",
          ingestion_status: "succeeded",
        },
      ]}
    />,
  );

  expect(screen.getByText("NVDA")).toBeInTheDocument();
  expect(screen.getByText("NVIDIA Corporation")).toBeInTheDocument();
  expect(screen.getByText("succeeded")).toBeInTheDocument();
});
```

```tsx
// apps/frontend/components/ResearchChat.test.tsx
import { render, screen } from "@testing-library/react";
import { ResearchChat } from "./ResearchChat";

test("renders grounded answer and citation marker", () => {
  render(
    <ResearchChat
      initialAnswer={{
        answer_type: "grounded_answer",
        answer:
          "NVIDIA describes risks related to supply constraints, demand volatility, competition, and regulatory limits on advanced chips.",
        citations: [
          {
            citation_id: "C1",
            chunk_id: "chunk-1",
            ticker: "NVDA",
            company_name: "NVIDIA Corporation",
            filing_type: "10-K",
            filing_date: "2025-02-26",
            section: "Risk Factors",
            source_url: "https://www.sec.gov/fixture",
            excerpt: "We depend on third parties for manufacturing.",
          },
        ],
        trace_id: "trace-1",
      }}
    />,
  );

  expect(screen.getByText(/supply constraints/i)).toBeInTheDocument();
  expect(screen.getByText("C1")).toBeInTheDocument();
  expect(screen.getByText(/trace-1/i)).toBeInTheDocument();
});
```

- [x] **Step 2: Run frontend tests and verify they fail**

Run:

```powershell
npm run frontend:test
```

Expected: FAIL because frontend components do not exist.

- [x] **Step 3: Add frontend types and API client**

Types must mirror backend response contracts:

- `CompanyCoverage`
- `Citation`
- `ChatResponse`
- `TraceDetails`

API methods:

- `getCompanies()`
- `ingestCompany()`
- `sendChatQuestion()`
- `getTrace(traceId)`

Use `process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"` as the base URL.

- [x] **Step 4: Build app shell and companies page**

Layout:

- Left or top navigation: Companies, Research, Traces.
- `/companies` displays a dense table.
- Include an `Ingest NVDA fixture` button that calls `POST /api/ingest/company` and refreshes the table.
- Empty state shows the initial NVDA fixture action.

- [x] **Step 5: Build research page**

Layout:

- Filter panel: ticker fixed to `NVDA`, filing type fixed to `10-K`, section selector default `Risk Factors`.
- Conversation panel: textarea, submit button, answer card.
- Citation drawer: opens when selecting a citation marker.
- Trace link points to `/traces/{trace_id}`.

- [x] **Step 6: Build trace page**

Display:

- Input question.
- Filters.
- Final evidence table.
- Generated answer.
- Citation validation result.
- Latency and cost estimates when present.

- [x] **Step 7: Add restrained analyst-tool styling**

Rules:

- Compact tables and panels.
- 8px or smaller border radii.
- High contrast text.
- No hero, marketing copy, decorative blobs, or nested cards.
- Use text labels for status and trace ids.
- Ensure mobile layout stacks filters, answer, and citations without overlapping.

- [x] **Step 8: Run frontend tests**

Run:

```powershell
npm run frontend:test
```

Expected: PASS.

- [ ] **Step 9: Commit frontend workspace if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add apps/frontend
git commit -m "feat: add analyst workspace vertical slice"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

## Task 7: Docker Compose And Demo Verification

Task 6 execution note, 2026-06-18: completed on branch
`codex/task-6-frontend-analyst-workspace`. Added the compact frontend analyst
workspace, including `/companies`, `/research`, `/traces`, and
`/traces/[traceId]`, plus a shared API client, stable response types, compact
analyst-tool styling, and component tests for company coverage, research chat,
citation inspection, and trace details. The red verification command was
`npm run frontend:test`, which initially failed because `./CompanyTable` and
`./ResearchChat` did not exist yet. The green verification commands were
`npm run frontend:test` with 4 frontend tests passing and
`npm exec tsc -- -p apps/frontend/tsconfig.json --noEmit` with no TypeScript
errors.

**Files:**
- Modify: `docker-compose.yml`
- Create: `apps/backend/Dockerfile`
- Create: `apps/frontend/Dockerfile`
- Create: `README.md`
- Test: manual demo verification

- [x] **Step 1: Add Docker Compose services**

`docker-compose.yml` must include:

- hosted Supabase Postgres with pgvector available.
- `backend` exposing port `8000`.
- `frontend` exposing port `3000`.
- Environment from `.env.example` values.
- `frontend` depends on `backend`; `backend` depends on Supabase credentials in the environment.

- [x] **Step 2: Add backend Dockerfile**

Build requirements:

- Python 3.12 base image.
- Install project dependencies.
- Set `PYTHONPATH=/app/apps/backend`.
- Run `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

- [x] **Step 3: Add frontend Dockerfile**

Build requirements:

- Node LTS base image.
- Install dependencies.
- Build or run the Next.js app for local demo.
- Expose port `3000`.

- [x] **Step 4: Add README vertical slice section**

README must include:

- Product one-liner.
- Local setup commands.
- Required environment variables.
- Demo steps:
  1. Start services.
  2. Open `/companies`.
  3. Ingest NVDA fixture.
  4. Ask `What are NVIDIA's main risks from the latest 10-K?`.
  5. Open citation drawer.
  6. Open trace page.
- Limitations:
  - Fixture data only.
  - No live SEC calls.
  - No investment advice.
  - Mock provider only in the vertical slice.

- [x] **Step 5: Run backend test suite**

Run:

```powershell
cd apps/backend
pytest -q
```

Expected: all backend tests PASS.

- [x] **Step 6: Run frontend test suite**

Run:

```powershell
npm run frontend:test
```

Expected: all frontend tests PASS.

- [ ] **Step 7: Run Docker demo check**

Run:

```powershell
docker compose up --build
```

Expected:

- Backend responds at `http://localhost:8000/api/health`.
- Frontend loads at `http://localhost:3000/companies`.
- Ingesting NVDA fixture succeeds.
- Research page returns a grounded answer with citation `C1`.
- Trace link opens and displays final evidence.

- [ ] **Step 8: Commit Docker and README if git is available**

Run:

```powershell
git rev-parse --is-inside-work-tree
git add docker-compose.yml apps/backend/Dockerfile apps/frontend/Dockerfile README.md
git commit -m "chore: document and dockerize vertical slice"
```

Expected: commit succeeds in a git repo. If the first command fails, skip the commit.

## Acceptance Criteria

- `POST /api/ingest/company` can ingest the NVDA fixture and creates exactly one company, one document, and three chunks.
- `GET /api/companies` shows NVDA coverage and successful ingestion status.
- `POST /api/chat` returns a grounded answer with citations for the risk question.
- Unsupported questions return `answer_type: insufficient_evidence` with no citations.
- `GET /api/traces/{trace_id}` returns final evidence and citation validation details.
- `/companies`, `/research`, and `/traces/[traceId]` render the vertical slice without a landing page.
- Default tests do not require live SEC requests or real model provider calls.
- Docker Compose can start the local demo services.

## Self-Review Notes

- Spec coverage: The plan covers the vertical slice from `docs/design/09-implementation-roadmap.md` and the API/data model contracts from `docs/design/06-api-and-data-model.md`.
- Scope boundary: Reports, evaluation dashboard, real SEC ingestion, vector search, and worker polling are intentionally deferred.
- Placeholder scan: No implementation step relies on unspecified behavior; unsupported scope is explicitly listed.
- Type consistency: API field names match the design docs and are reused consistently across backend and frontend tasks.

Task 7 execution note, 2026-06-18: packaging and documentation updates added on branch
`codex/task-7-docker-demo-verification`. Updated Compose to layer
`.env.example` and optional `.env`, added Docker-safe frontend server-side API
routing via `INTERNAL_API_URL`, switched the frontend image to `npm ci`, added
the root README demo guide, and refreshed local-development and
implementation-status docs for the current vertical slice. The red
verification command was `docker compose config`, which initially failed
because `.env` was required even though only `.env.example` was present. The
green verification commands were `docker compose config`,
`D:\personal-project\.venv\Scripts\python.exe -m pytest -q` from
`apps/backend`, and `npm run frontend:test` from the repo root, with 31
backend tests and 7 frontend tests passing. `docker compose build backend
frontend` could not be completed in this environment because the Docker daemon
was not running, so end-to-end container startup remains a manual follow-up on
a machine with Docker available and valid Supabase credentials.
