import Link from "next/link";

export default function HomePage() {
  return (
    <main className="page">
      <div className="container">
        <section className="hero">
          <h1 className="heroTitle">Understand any codebase in minutes</h1>

          <p className="heroSubtitle">
            AI-powered repository analysis: architecture, dependencies, auth flow,
            and module mapping—delivered as clean, skimmable output.
          </p>

          <div className="ctaRow">
            <Link className="btn btnPrimary" href="/login">
              Log in
            </Link>
            <Link className="btn" href="/signup">
              Get started
            </Link>
          </div>
        </section>

        <section style={{ padding: "18px 0 90px" }}>
          <div className="gridCards">
            <div className="card" style={{ padding: 18 }}>
              <div className="cardTitle">Repository summary</div>
              <p className="secondary" style={{ margin: "10px 0 0", lineHeight: "26px" }}>
                Get a crisp overview of what the project does, how it’s organized,
                and what matters.
              </p>
            </div>
            <div className="card" style={{ padding: 18 }}>
              <div className="cardTitle">Architecture & dependencies</div>
              <p className="secondary" style={{ margin: "10px 0 0", lineHeight: "26px" }}>
                Understand modules, layering, and dependency shape without digging
                through the entire tree.
              </p>
            </div>
            <div className="card" style={{ padding: 18 }}>
              <div className="cardTitle">Ask targeted questions</div>
              <p className="secondary" style={{ margin: "10px 0 0", lineHeight: "26px" }}>
                Run focused analysis prompts and keep results stored per project for
                quick reference.
              </p>
            </div>
          </div>

          <div className="divider" style={{ margin: "40px 0 18px" }} />
          <footer className="rowBetween" style={{ paddingBottom: 24 }}>
            <div className="muted" style={{ fontSize: 13 }}>
              © {new Date().getFullYear()} CodeBase Brain
            </div>
            <div className="muted" style={{ fontSize: 13 }}>
              Built for clean, fast codebase comprehension.
            </div>
          </footer>
        </section>
      </div>
    </main>
  );
}
