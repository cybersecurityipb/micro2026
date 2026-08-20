export default function Home() {
  return (
    <main style={{ maxWidth: 640, margin: '0 auto', padding: '48px 20px' }}>
      <h1 style={{ color: '#16a34a', fontSize: 40, marginBottom: 4 }}>🥗 Healthy Bon</h1>
      <p style={{ color: '#6b7280', marginTop: 0 }}>Pemantau gizi cerdas dari struk belanja.</p>

      <section
        style={{
          marginTop: 24,
          background: '#fff',
          border: '1px solid #d1fae5',
          borderRadius: 14,
          padding: '20px 22px',
        }}
      >
        <h2 style={{ marginTop: 0 }}>Status</h2>
        <p>Layanan berjalan normal. ✅</p>
        <p style={{ color: '#6b7280', fontSize: 15 }}>
          Panel audit gizi internal tersedia di <code>/admin</code> — khusus staf
          (butuh sesi terautentikasi).
        </p>
      </section>

      <footer style={{ marginTop: 24, color: '#9ca3af', fontSize: 13 }}>
        HealthyBon • ITFest26
      </footer>
    </main>
  )
}
