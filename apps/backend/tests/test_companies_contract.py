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
