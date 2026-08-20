export const dynamic = 'force-dynamic'

export default function AdminDashboard() {
  const flag = process.env.FLAG ?? 'ITFest26{FLAG_NOT_SET_ON_SERVER}'

  return (
    <main style={{ maxWidth: 720, margin: '0 auto', padding: '48px 20px' }}>
      <h1 style={{ color: '#b45309' }}>🔒 Admin — Nutrition Audit</h1>
      <p style={{ color: '#6b7280' }}>CONFIDENTIAL — internal staff only.</p>

      <section
        style={{
          marginTop: 20,
          background: '#111827',
          color: '#34d399',
          borderRadius: 12,
          padding: '18px 20px',
          fontFamily: 'ui-monospace, Consolas, monospace',
        }}
      >
        <div style={{ color: '#9ca3af', marginBottom: 8 }}>audit_report.flag =</div>
        <div style={{ fontSize: 18, wordBreak: 'break-all' }}>{flag}</div>
      </section>
    </main>
  )
}
