import { AppShell } from "../../../components/AppShell";
import { TraceDetails } from "../../../components/TraceDetails";
import { getTrace } from "../../../lib/api";

type TracePageProps = {
  params: Promise<{ traceId: string }>;
};

export default async function TracePage({ params }: TracePageProps) {
  const { traceId } = await params;

  try {
    const trace = await getTrace(traceId);

    return (
      <AppShell currentPath="traces">
        <section className="page-header">
          <div>
            <p className="page-header__eyebrow">Trace inspector</p>
            <h2>{traceId}</h2>
            <p>Inspect the stored question input, final evidence pack, answer payload, and validation state.</p>
          </div>
        </section>

        <TraceDetails trace={trace} />
      </AppShell>
    );
  } catch (error) {
    return (
      <AppShell currentPath="traces">
        <section className="panel">
          <h2 className="panel__title">Trace unavailable</h2>
          <p className="feedback feedback--warning">
            {error instanceof Error ? error.message : "Unable to load the requested trace."}
          </p>
        </section>
      </AppShell>
    );
  }
}
