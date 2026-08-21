import { readFileSync } from 'node:fs'

export const dynamic = 'force-dynamic'

function getFlag() {
  const flagFile = process.env.FLAG_FILE
  if (!flagFile) {
    throw new Error('FLAG_FILE is not set')
  }

  const flag = readFileSync(flagFile, 'utf8').trim()
  if (!flag) {
    throw new Error('dynamic flag file is empty')
  }
  return flag
}

export default function AdminDashboard() {
  const flag = getFlag()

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
