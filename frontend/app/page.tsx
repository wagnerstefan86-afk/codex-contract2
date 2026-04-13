async function fetchJson(path: string) {
  const base = process.env.BACKEND_URL || 'http://backend:8001';
  const res = await fetch(`${base}${path}`, { cache: 'no-store' });
  return res.json();
}

export default async function HomePage() {
  const contracts = await fetchJson('/api/contracts');
  const findings = await fetchJson('/api/findings');
  const topRisks = await fetchJson('/api/management/top-risks');

  return (
    <main>
      <h1>InfoSec Vertragsprüfung (PoC)</h1>
      <section>
        <h2>Vertragsübersicht</h2>
        <ul>{contracts.map((c: any) => <li key={c.id}>{c.title}</li>)}</ul>
      </section>

      <section>
        <h2>Findings-Liste</h2>
        <ul>
          {findings.map((f: any) => (
            <li key={f.id}>
              <strong>{f.title}</strong> – {f.severity}
              <div>Kategorie: {f.category}</div>
              <div>Fundstelle: {f.evidence_references?.[0]?.quote || 'n/a'}</div>
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Management-Sicht: Top-Risiken</h2>
        <ul>
          {topRisks.map((r: any, idx: number) => (
            <li key={idx}>{r.thema}: {r.anzahl} ({r.schweregrad})</li>
          ))}
        </ul>
      </section>
    </main>
  );
}
