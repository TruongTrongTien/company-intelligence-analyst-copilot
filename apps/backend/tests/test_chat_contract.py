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
    assert body["citations"][0]["company_name"] == "NVIDIA Corporation"
    assert body["trace_id"]


def test_chat_returns_insufficient_evidence_for_out_of_scope_question(
    client: TestClient,
) -> None:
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


def test_chat_returns_insufficient_evidence_when_filtered_chunks_do_not_match_question(
    client: TestClient,
) -> None:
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
            "question": "How many employees work in the Paris office?",
            "tickers": ["NVDA"],
            "filters": {"filing_types": ["10-K"], "sections": ["Risk Factors"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer_type"] == "insufficient_evidence"
    assert body["citations"] == []


def test_chat_returns_insufficient_evidence_for_weak_single_term_overlap(
    client: TestClient,
) -> None:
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
            "question": "What competition awards did NVIDIA win?",
            "tickers": ["NVDA"],
            "filters": {"filing_types": ["10-K"], "sections": ["Risk Factors"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer_type"] == "insufficient_evidence"
    assert body["citations"] == []


def test_chat_section_filter_is_case_insensitive(client: TestClient) -> None:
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
            "filters": {"filing_types": ["10-K"], "sections": ["risk factors"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer_type"] == "grounded_answer"
    assert body["citations"][0]["section"] == "Risk Factors"
