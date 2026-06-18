"use client";

import Link from "next/link";
import { useState } from "react";

import { sendChatQuestion } from "../lib/api";
import type { ChatResponse } from "../lib/types";
import { CitationDrawer } from "./CitationDrawer";

type ResearchChatProps = {
  initialAnswer?: ChatResponse | null;
};

const DEFAULT_QUESTION = "What are NVIDIA's main risks from the latest 10-K?";

export function ResearchChat({ initialAnswer = null }: ResearchChatProps) {
  const [question, setQuestion] = useState(DEFAULT_QUESTION);
  const [answer, setAnswer] = useState<ChatResponse | null>(initialAnswer);
  const [selectedCitationId, setSelectedCitationId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const selectedCitation =
    answer?.citations.find((citation) => citation.citation_id === selectedCitationId) ?? null;

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedQuestion = question.trim();
    if (!trimmedQuestion) {
      setError("Enter a research question before submitting.");
      return;
    }

    setError(null);
    setIsSubmitting(true);

    try {
      const response = await sendChatQuestion(trimmedQuestion);
      setAnswer(response);
      setSelectedCitationId(response.citations[0]?.citation_id ?? null);
    } catch (submitError) {
      setError(
        submitError instanceof Error ? submitError.message : "Unable to send the research question.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="research-layout">
      <section className="panel">
        <h2 className="panel__title">Filters</h2>
        <p className="panel__copy">This vertical slice stays pinned to the seeded NVDA risk question path.</p>

        <dl className="metadata-list">
          <div>
            <dt>Ticker</dt>
            <dd>NVDA</dd>
          </div>
          <div>
            <dt>Filing type</dt>
            <dd>10-K</dd>
          </div>
          <div>
            <dt>Section</dt>
            <dd>Risk Factors</dd>
          </div>
        </dl>
      </section>

      <section className="panel">
        <div className="toolbar toolbar--compact">
          <div>
            <h2 className="panel__title">Research chat</h2>
            <p className="panel__copy">Ask a cited question over the indexed fixture filing.</p>
          </div>
        </div>

        <form className="stack" onSubmit={handleSubmit}>
          <label className="label-stack" htmlFor="research-question">
            Question
          </label>
          <textarea
            id="research-question"
            className="textarea"
            rows={5}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />

          <div className="toolbar toolbar--compact">
            <button className="button button--primary" disabled={isSubmitting} type="submit">
              {isSubmitting ? "Running trace..." : "Ask question"}
            </button>
            {error ? <p className="feedback feedback--warning">{error}</p> : null}
          </div>
        </form>

        {answer ? (
          <article
            className={
              answer.answer_type === "grounded_answer"
                ? "answer-card"
                : "answer-card answer-card--insufficient"
            }
          >
            <div className="toolbar toolbar--compact">
              <strong>{answer.answer_type === "grounded_answer" ? "Grounded answer" : "Insufficient evidence"}</strong>
              <span className="status-pill">{answer.answer_type}</span>
            </div>

            <p>{answer.answer}</p>

            <div className="citation-strip" aria-label="Citation markers">
              {answer.citations.length > 0 ? (
                answer.citations.map((citation) => (
                  <button
                    key={citation.citation_id}
                    className="citation-marker"
                    type="button"
                    onClick={() => setSelectedCitationId(citation.citation_id)}
                    aria-label={`Open citation ${citation.citation_id}`}
                  >
                    {citation.citation_id}
                  </button>
                ))
              ) : (
                <span className="muted-text">No citations were returned for this answer.</span>
              )}
            </div>

            <p className="trace-link">
              Trace: <Link href={`/traces/${answer.trace_id}`}>{answer.trace_id}</Link>
            </p>
          </article>
        ) : (
          <div className="empty-state empty-state--tight">
            <p>Submit the seeded risk question or edit it to inspect the trace-backed response.</p>
          </div>
        )}
      </section>

      <CitationDrawer
        citation={selectedCitation}
        open={selectedCitation !== null}
        onClose={() => setSelectedCitationId(null)}
      />
    </div>
  );
}
