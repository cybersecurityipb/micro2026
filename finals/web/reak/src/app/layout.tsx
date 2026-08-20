import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Healthy Bon',
  description: 'AI Nutrition Monitor',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id">
      <body
        style={{
          margin: 0,
          fontFamily: 'system-ui, Segoe UI, Roboto, sans-serif',
          background: '#f0fdf4',
          color: '#1f2937',
        }}
      >
        {children}
      </body>
    </html>
  )
}
