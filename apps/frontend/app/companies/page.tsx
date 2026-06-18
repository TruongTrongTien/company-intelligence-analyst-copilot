import { AppShell } from "../../components/AppShell";
import { CompanyTable } from "../../components/CompanyTable";
import { getCompanies } from "../../lib/api";
import type { CompanyCoverage } from "../../lib/types";

export default async function CompaniesPage() {
  let companies: CompanyCoverage[] = [];
  let error: string | null = null;

  try {
    companies = await getCompanies();
  } catch (loadError) {
    error =
      loadError instanceof Error
        ? loadError.message
        : "Unable to load company coverage from the backend.";
  }

  return (
    <AppShell currentPath="companies">
      <section className="page-header">
        <div>
          <p className="page-header__eyebrow">Coverage workspace</p>
          <h2>Fixture-backed company index</h2>
          <p>
            Ingest the NVDA filing fixture, confirm chunk coverage, and move into research once the status is
            green.
          </p>
        </div>
      </section>

      <CompanyTable companies={companies} initialError={error} />
    </AppShell>
  );
}
