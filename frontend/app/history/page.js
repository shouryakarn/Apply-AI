'use client'
import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const d = new Date(dateStr)
  return d.toLocaleString('en-US', {
    month: 'short', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function ScoreBadge({ score }) {
  const color =
    score >= 80 ? '#00d9c0' :
    score >= 60 ? '#6378ff' :
    score >= 40 ? '#fbbf24' : '#f87171'
  const label =
    score >= 80 ? 'Excellent' :
    score >= 60 ? 'Good' :
    score >= 40 ? 'Moderate' : 'Needs Work'
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: '6px',
      padding: '4px 12px', borderRadius: '50px',
      background: `${color}1a`, color,
      border: `1px solid ${color}4d`,
      fontSize: '0.78rem', fontWeight: 600,
    }}>
      <span style={{ fontFamily: 'Space Grotesk, sans-serif', fontWeight: 800 }}>{score}</span>
      <span style={{ opacity: 0.8 }}>{label}</span>
    </span>
  )
}

export default function HistoryPage() {
  const router = useRouter()
  const [sessions, setSessions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('http://localhost:8000/api/history?limit=50')
      .then(r => {
        if (!r.ok) throw new Error('Could not fetch history')
        return r.json()
      })
      .then(data => {
        setSessions(data.sessions || [])
        setLoading(false)
      })
      .catch(e => {
        setError(e.message)
        setLoading(false)
      })
  }, [])

  return (
    <div className="container" style={{ paddingTop: '40px', paddingBottom: '80px' }}>

      {/* ── Header ── */}
      <div className="anim-fade-up" style={{ marginBottom: '40px' }}>
        <span className="section-label">Session Archive</span>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px', marginTop: '8px' }}>
          <h1>
            Analysis <span className="gradient-text">History</span>
          </h1>
          <a href="/" className="btn-primary" style={{ fontSize: '0.9rem', padding: '12px 28px' }}>
            <span>⚡</span> New Analysis
          </a>
        </div>
        <p style={{ color: 'var(--text-secondary)', marginTop: '8px', fontSize: '0.9rem' }}>
          All past resume optimization sessions are stored locally. Click any session to view the full report.
        </p>
      </div>

      {/* ── Content ── */}
      {loading && (
        <div style={{ display: 'grid', gap: '12px' }}>
          {[1,2,3,4].map(i => (
            <div key={i} className="skeleton" style={{ height: '80px', borderRadius: '14px' }} />
          ))}
        </div>
      )}

      {error && (
        <div className="glass-card" style={{ padding: '32px', textAlign: 'center', borderColor: 'rgba(248,113,113,0.3)' }}>
          <p style={{ fontSize: '2rem', marginBottom: '12px' }}>⚠️</p>
          <h3 style={{ marginBottom: '8px' }}>Could not load history</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '20px' }}>{error}</p>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Make sure the backend is running at <code style={{ color: 'var(--accent-1)' }}>localhost:8000</code></p>
        </div>
      )}

      {!loading && !error && sessions.length === 0 && (
        <div className="glass-card" style={{ padding: '60px 32px', textAlign: 'center' }}>
          <p style={{ fontSize: '3rem', marginBottom: '16px' }}>📭</p>
          <h2 style={{ marginBottom: '12px' }}>No analyses yet</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '28px', maxWidth: '400px', margin: '0 auto 28px' }}>
            You haven't run any resume analyses. Start by uploading your resume and a job description.
          </p>
          <a href="/" className="btn-primary">
            <span>⚡</span> Start Your First Analysis
          </a>
        </div>
      )}

      {!loading && !error && sessions.length > 0 && (
        <div className="anim-fade-up-1">
          <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              {sessions.length} session{sessions.length !== 1 ? 's' : ''} found
            </p>
          </div>

          <div style={{ display: 'grid', gap: '12px' }}>
            {sessions.map((s, i) => (
              <div
                key={s.session_id}
                className="glass-card"
                style={{ padding: '20px 24px', cursor: 'pointer', animation: `fadeUp 0.4s ${i * 0.05}s ease both` }}
                onClick={() => router.push(`/results?session=${s.session_id}`)}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', flexWrap: 'wrap' }}>
                  {/* Left: File info */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '14px', flex: 1, minWidth: 0 }}>
                    <div style={{
                      width: '42px', height: '42px', borderRadius: '10px',
                      background: s.status === 'completed' ? 'rgba(99,120,255,0.15)' : 'rgba(248,113,113,0.1)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontSize: '1.2rem', flexShrink: 0,
                    }}>
                      {s.status === 'completed' ? '📄' : '⚠️'}
                    </div>
                    <div style={{ minWidth: 0 }}>
                      <p style={{
                        fontWeight: 600, fontSize: '0.9rem', marginBottom: '3px',
                        whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis',
                      }}>
                        {s.original_filename || 'Unknown file'}
                      </p>
                      <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        {formatDate(s.created_at)}
                        <span style={{ margin: '0 8px', opacity: 0.4 }}>•</span>
                        <span style={{ color: s.status === 'completed' ? 'var(--success)' : 'var(--error)' }}>
                          {s.status}
                        </span>
                        <span style={{ margin: '0 8px', opacity: 0.4 }}>•</span>
                        ID: <code style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{s.session_id.slice(0, 8)}…</code>
                      </p>
                    </div>
                  </div>

                  {/* Right: Score + actions */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexShrink: 0 }}>
                    {s.match_score !== null && s.match_score !== undefined && (
                      <ScoreBadge score={s.match_score} />
                    )}
                    {s.pdf_url && (
                      <a
                        href={`http://localhost:8000${s.pdf_url}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={e => e.stopPropagation()}
                        className="btn-outline"
                        style={{ padding: '8px 16px', fontSize: '0.8rem' }}
                      >
                        ⬇ PDF
                      </a>
                    )}
                    <span style={{ color: 'var(--text-muted)', fontSize: '1rem' }}>→</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
