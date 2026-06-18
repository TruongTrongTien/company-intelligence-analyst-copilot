import Link from "next/link";
import type { ReactNode } from "react";

type AppShellProps = {
  currentPath: "companies" | "research" | "traces";
  children: ReactNode;
};

const NAV_ITEMS = [
  { href: "/companies", label: "Companies", key: "companies" },
  { href: "/research", label: "Research", key: "research" },
  { href: "/traces", label: "Traces", key: "traces" },
] as const;

export function AppShell({ currentPath, children }: AppShellProps) {
  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="app-brand">
          <p className="app-brand__eyebrow">Company Intelligence</p>
          <h1>Analyst Workspace</h1>
          <p className="app-brand__copy">
            Verify coverage, inspect evidence, and follow the trace trail.
          </p>
        </div>

        <nav className="app-nav" aria-label="Primary">
          {NAV_ITEMS.map((item) => {
            const isActive = currentPath === item.key;

            return (
              <Link
                key={item.href}
                href={item.href}
                className={isActive ? "app-nav__link app-nav__link--active" : "app-nav__link"}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </aside>

      <main className="workspace">{children}</main>
    </div>
  );
}
