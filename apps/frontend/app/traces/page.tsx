import Link from "next/link";

import { AppShell } from "../../components/AppShell";

export default function TracesIndexPage() {
  return (
    <AppShell currentPath="traces">
      <section className="panel">
        <h2 className="panel__title">Trace inspector</h2>
        <p className="panel__copy">
          Open a trace from the research workspace after you ask a question. The trace id link lands on the
          detailed inspector route.
        </p>
        <p className="trace-link">
          Start in <Link href="/research">Research</Link> and follow the trace id from the returned answer.
        </p>
      </section>
    </AppShell>
  );
}
