import './globals.css'

export const metadata = {
  title: 'ResumeAI — Agentic Resume Optimizer',
  description: 'Upload your resume and a job description. Our 5-step AI agent scores the fit, identifies gaps, rewrites your resume, and generates a polished PDF — all in seconds.',
  keywords: 'resume optimizer, AI resume, job description filter, ATS resume, career AI',
  openGraph: {
    title: 'ResumeAI — Agentic Resume Optimizer',
    description: 'AI-powered resume tailoring using LangGraph + Gemini',
    type: 'website',
  },
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>
        {/* Navbar */}
        <nav className="navbar">
          <a href="/" className="navbar-logo">
            ResumeAI
            <span className="navbar-badge">AGENTIC</span>
          </a>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <a href="/history" className="navbar-link">
              📋 History
            </a>
            <a href="/" className="btn-outline" style={{ padding: '8px 20px', fontSize: '0.85rem' }}>
              ✦ New Analysis
            </a>
          </div>
        </nav>

        {/* Page content */}
        <main style={{ paddingTop: '70px', position: 'relative', zIndex: 1 }}>
          {children}
        </main>
      </body>
    </html>
  )
}
