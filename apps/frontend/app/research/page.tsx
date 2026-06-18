import { AppShell } from "../../components/AppShell";
import { ResearchChat } from "../../components/ResearchChat";

export default function ResearchPage() {
  return (
    <AppShell currentPath="research">
      <section className="page-header">
        <div>
          <p className="page-header__eyebrow">Research workspace</p>
          <h2>Trace-backed question flow</h2>
          <p>
            This vertical slice stays fixed to NVIDIA risk analysis so the evidence trail stays easy to
            verify.
          </p>
        </div>
      </section>

      <ResearchChat />
    </AppShell>
  );
}
