# Security And Data Governance

## Goal

The project uses public data, but it still needs clear trust boundaries, secret handling, prompt-injection controls, and financial-advice boundaries.

## Data Sources And Trust

Version 1 trusted data sources:

- SEC EDGAR filings.
- SEC CompanyFacts metrics.

The system treats SEC data as source evidence for generated answers. It does not treat LLM output as authoritative.

Excluded data sources:

- Paid analyst reports.
- Private documents.
- News websites.
- Social media.
- User-uploaded files.

## No Financial Advice Boundary

The product should not present itself as giving investment advice.

Allowed:

- Summarizing public filings.
- Comparing disclosed risks.
- Extracting reported financial metrics.
- Drafting cited research notes for human review.

Not allowed in version 1:

- Buy, sell, or hold recommendations.
- Price targets.
- Personalized portfolio advice.
- Predictions of stock performance.

UI copy and README material should describe outputs as research drafts.

## Secrets

Secrets include:

- Model provider API keys.
- Database passwords.
- Any future hosted deployment credentials.

Rules:

- Store secrets in environment variables.
- Do not commit `.env` files with real secrets.
- Use `.env.example` for required variable names.
- Do not include API keys in traces, prompts shown in UI, logs, or screenshots.

## Prompt Injection Risks

SEC filings are public documents, but retrieved text can still contain instructions or misleading text. The model must treat retrieved text as evidence only.

Controls:

- System prompt states that retrieved text is not instruction text.
- Prompt assembly wraps evidence in clear delimiters.
- Model output is validated against citation rules.
- Generated claims must cite evidence ids.
- Unsupported requests return insufficient evidence.

## User Input Risks

User questions are untrusted.

Controls:

- Validate request schemas.
- Use parameterized SQL through ORM or query builders.
- Limit question length.
- Do not pass raw user input into shell commands.
- Do not allow user-provided source URLs in version 1 ingestion.

## Local Demo Constraints

The local demo is not a production deployment.

It does not include:

- Authentication.
- Multi-tenant isolation.
- Rate-limit enforcement for public users.
- Production monitoring.
- Encrypted secret management.

It should include:

- Clear environment variable documentation.
- No committed secrets.
- Docker Compose local network isolation.
- Source and limitation notes in README.

## Data Retention

Version 1 stores:

- Public SEC filings and normalized text.
- Public CompanyFacts metrics.
- User questions entered locally.
- Generated answers and traces.

Because local demo questions may include user-entered text, traces should be treated as local development data. A future hosted version should add retention controls and user deletion flows.

## Governance Acceptance Criteria

- README states the project is not financial advice.
- Provider keys are configured through environment variables.
- Traces do not store secrets.
- Prompt design treats retrieved documents as evidence, not instructions.
- Version 1 does not ingest arbitrary user-provided URLs.
