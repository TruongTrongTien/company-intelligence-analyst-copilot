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
    assert trace["candidates"]
    assert trace["keyword_candidates"]
    assert trace["vector_candidates"] == []
    assert trace["reranked_candidates"]
    assert trace["final_evidence"]
    assert trace["output"]["answer_type"] == "grounded_answer"
    assert trace["citation_validation"]["valid"] is True
    assert trace["metrics"]["candidate_count"] == 2


def test_trace_lookup_returns_not_found_for_missing_trace(client: TestClient) -> None:
    response = client.get("/api/traces/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    assert response.json() == {
        "detail": {
            "code": "not_found",
            "message": "Trace was not found.",
        }
    }
