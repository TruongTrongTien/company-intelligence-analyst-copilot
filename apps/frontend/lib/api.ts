import type {
  ChatResponse,
  CompanyCoverage,
  IngestCompanyRequest,
  TraceDetails,
} from "./types";

type ApiEnvironment = Record<string, string | undefined> & {
  INTERNAL_API_URL?: string;
  NEXT_PUBLIC_API_URL?: string;
};

function normalizeBaseUrl(value: string | undefined): string | null {
  const trimmed = value?.trim();
  return trimmed ? trimmed : null;
}

export function resolveApiBaseUrl(env: ApiEnvironment = process.env): string {
  return normalizeBaseUrl(env.INTERNAL_API_URL)
    ?? normalizeBaseUrl(env.NEXT_PUBLIC_API_URL)
    ?? "http://localhost:8000";
}

function buildUrl(path: string): string {
  return `${resolveApiBaseUrl()}${path}`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(buildUrl(path), {
    cache: "no-store",
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}.`;

    try {
      const body = (await response.json()) as {
        detail?: { message?: string };
      };
      message = body.detail?.message ?? message;
    } catch {
      // Ignore parse failures and keep the generic message.
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

export async function getCompanies(): Promise<CompanyCoverage[]> {
  return request<CompanyCoverage[]>("/api/companies");
}

export async function ingestCompany(
  payload: IngestCompanyRequest = {
    ticker: "NVDA",
    filing_types: ["10-K"],
    start_date: "2025-01-01",
    end_date: "2026-06-16",
  },
): Promise<unknown> {
  return request("/api/ingest/company", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function sendChatQuestion(question: string): Promise<ChatResponse> {
  return request<ChatResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({
      question,
      tickers: ["NVDA"],
      filters: {
        filing_types: ["10-K"],
        sections: ["Risk Factors"],
      },
    }),
  });
}

export async function getTrace(traceId: string): Promise<TraceDetails> {
  return request<TraceDetails>(`/api/traces/${traceId}`);
}
