from fastapi.testclient import TestClient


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


def test_get_ingest_job_returns_persisted_fixture_job(client: TestClient) -> None:
    ingest = client.post(
        "/api/ingest/company",
        json={
            "ticker": "NVDA",
            "filing_types": ["10-K"],
            "start_date": "2025-01-01",
            "end_date": "2026-06-16",
        },
    ).json()

    response = client.get(f"/api/ingest/jobs/{ingest['job_id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["job_id"] == ingest["job_id"]
    assert body["ticker"] == "NVDA"
    assert body["status"] == "succeeded"


def test_get_ingest_job_returns_404_for_missing_job(client: TestClient) -> None:
    response = client.get("/api/ingest/jobs/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "not_found"
