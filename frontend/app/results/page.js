'use client'
import { useEffect, useState, Suspense } from 'react'
import { useSearchParams, useRouter } from 'next/navigation'
import ScoreCard from '../../components/ScoreCard'
import ResumePreview from '../../components/ResumePreview'
import DownloadButton from '../../components/DownloadButton'

function formatValue(value) {
  if (value == null) return ''
  if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') return String(value)
  if (Array.isArray(value)) return value.map(formatValue).filter(Boolean).join(', ')
  if (typeof value === 'object') return Object.values(value).map(formatValue).filter(Boolean).join(' - ')
  return String(value)
}

function ResultsContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const sessionId = searchParams.get('session')

  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState('optimized')

  useEffect(() => {
    if (!sessionId) { router.push('/'); return }

    // Try sessionStorage first (immediate, no extra fetch)
    const cached = sessionStorage.getItem('resumeai_result')
    if (cached) {
      try {
        const parsed = JSON.parse(cached)
        if (parsed.session_id === sessionId) {
          setData(parsed)
          setLoading(false)
        }
      } catch {}
    }

    // Fallback: fetch from API
    fetch(`http://localhost:8000/api/session/${sessionId}`)
      .then(r => {
        if (!r.ok) throw new Error('Session not found')
        return r.json()
      })
      .then(d => {
        sessionStorage.setItem('resumeai_result', JSON.stringify(d))
        setData(d)
        setLoading(false)
      })
      .catch(e => { setError(e.message); setLoading(false) })
  }, [sessionId, router])

  if (loading) return <ResultsSkeleton />
  if (error) return (
    <div className="container" style={{ paddingTop: '60px', textAlign: 'center' }}>
      <div className="glass-card" style={{ padding: '40px', display: 'inline-block', borderColor: 'rgba(248,113,113,0.3)' }}>
        <p style={{ fontSize: '3rem' }}>😕</p>
        <h2 style={{ marginBottom: '12px' }}>Session Not Found</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '24px' }}>{error}</p>
        <a href="/" className="btn-primary">← Start New Analysis</a>
      </div>
    </div>
  )

  const gap = { matched_skills: data.matched_skills, missing_skills: data.missing_skills, suggestions: data.suggestions }
  const jdAnalysis = data.jd_analysis || {}

  return (
    <div className="container" style={{ paddingTop: '48px', paddingBottom: '80px' }}>

      {/* ── Header ──────────────────────────────────────────────────────── */}
      <div className="anim-fade-up" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '20px', marginBottom: '40px' }}>
        <div>
          <span className="section-label">Analysis Complete</span>
          <h1 style={{ marginTop: '6px' }}>
            Your Resume <span className="gradient-text">Report</span>
          </h1>
          {jdAnalysis.role && (
            <p style={{ marginTop: '8px', color: 'var(--text-secondary)' }}>
              Target Role: <strong style={{ color: 'var(--text-primary)' }}>{jdAnalysis.role}</strong>
              {jdAnalysis.domain && <span style={{ marginLeft: '8px', color: 'var(--text-muted)' }}>• {jdAnalysis.domain}</span>}
            </p>
          )}
        </div>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
          <DownloadButton sessionId={sessionId} />
          <a href="/history" className="btn-outline" style={{ fontSize: '0.88rem' }}>📋 History</a>
          <a href="/" className="btn-outline" style={{ fontSize: '0.88rem' }}>← New Analysis</a>
        </div>
      </div>

      {/* ── Top Cards Grid ────────────────────────────────────────────── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(260px, 300px) 1fr', gap: '24px', marginBottom: '32px' }} className="anim-fade-up-1 results-top-grid">
        <ScoreCard score={data.match_score} />
        <GapReport gap={gap} jdAnalysis={jdAnalysis} />
      </div>

      {/* ── Suggestions ───────────────────────────────────────────────── */}
      {gap.suggestions?.length > 0 && (
        <div className="glass-card anim-fade-up-2" style={{ padding: '28px', marginBottom: '32px' }}>
          <h3 style={{ marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span>💡</span> AI Improvement Suggestions
          </h3>
          <div style={{ display: 'grid', gap: '10px' }}>
            {gap.suggestions.map((s, i) => (
              <div key={i} style={{
                display: 'flex', gap: '12px', padding: '12px 16px',
                background: 'rgba(99,120,255,0.05)', borderRadius: 'var(--radius-sm)',
                border: '1px solid rgba(99,120,255,0.15)',
              }}>
                <span style={{ color: 'var(--accent-1)', fontWeight: 700, minWidth: '20px' }}>{i + 1}.</span>
                <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.9rem', lineHeight: 1.6 }}>{formatValue(s)}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Resume Tab Switcher ────────────────────────────────────────── */}
      <div className="anim-fade-up-3">
        <div style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
          {[
            { id: 'optimized', label: '✨ Optimized Resume' },
            { id: 'original',  label: '📄 Original Resume' },
            { id: 'jd',        label: '📋 JD Analysis' },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                padding: '10px 20px',
                borderRadius: '50px',
                border: '1px solid',
                borderColor: activeTab === tab.id ? 'var(--accent-1)' : 'var(--border)',
                background: activeTab === tab.id ? 'rgba(99,120,255,0.15)' : 'transparent',
                color: activeTab === tab.id ? 'var(--accent-1)' : 'var(--text-secondary)',
                cursor: 'pointer',
                fontSize: '0.875rem',
                fontWeight: 500,
                transition: 'all 0.2s',
                fontFamily: 'Inter, sans-serif',
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {activeTab === 'optimized' && <ResumePreview resume={data.optimized_resume} title="Optimized Resume" accent />}
        {activeTab === 'original'  && <ResumePreview resume={data.parsed_resume}    title="Original Resume" />}
        {activeTab === 'jd'        && <JDAnalysisView jd={data.jd_analysis} />}
      </div>

    </div>
  )
}

// ── Gap Report Card ────────────────────────────────────────────────────────────
function GapReport({ gap, jdAnalysis }) {
  return (
    <div className="glass-card" style={{ padding: '28px' }}>
      <h3 style={{ marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
        <span>🎯</span> Skills Gap Analysis
      </h3>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <p style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--success)', marginBottom: '10px' }}>
            ✅ Matched Skills
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {gap.matched_skills?.length > 0
              ? gap.matched_skills.map((s, i) => <span key={i} className="chip chip-success">{formatValue(s)}</span>)
              : <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>None matched</span>
            }
          </div>
        </div>
        <div>
          <p style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--error)', marginBottom: '10px' }}>
            ❌ Missing Skills
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {gap.missing_skills?.length > 0
              ? gap.missing_skills.map((s, i) => <span key={i} className="chip chip-error">{formatValue(s)}</span>)
              : <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>None missing 🎉</span>
            }
          </div>
        </div>
      </div>

      {jdAnalysis.keywords?.length > 0 && (
        <>
          <div className="divider" />
          <p style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--accent-1)', marginBottom: '10px' }}>
            🏷️ JD Keywords
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {jdAnalysis.keywords.slice(0, 12).map((k, i) => <span key={i} className="chip chip-info">{formatValue(k)}</span>)}
          </div>
        </>
      )}
    </div>
  )
}

// ── JD Analysis View ───────────────────────────────────────────────────────────
function JDAnalysisView({ jd }) {
  if (!jd) return <p style={{ color: 'var(--text-muted)' }}>No JD analysis available.</p>
  return (
    <div className="glass-card" style={{ padding: '28px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        <InfoBlock title="Required Skills" items={jd.required_skills} chipClass="chip-error" />
        <InfoBlock title="Preferred Skills" items={jd.preferred_skills} chipClass="chip-warning" />
        <InfoBlock title="ATS Keywords" items={jd.keywords} chipClass="chip-info" />
        <InfoBlock title="Key Responsibilities" items={jd.responsibilities} list />
      </div>
    </div>
  )
}

function InfoBlock({ title, items, chipClass, list }) {
  return (
    <div>
      <p style={{ fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--text-secondary)', marginBottom: '10px' }}>
        {title}
      </p>
      {list
        ? <ul style={{ paddingLeft: '16px', color: 'var(--text-secondary)', fontSize: '0.875rem', lineHeight: 1.8 }}>
            {(items || []).map((item, i) => <li key={i}>{formatValue(item)}</li>)}
          </ul>
        : <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {(items || []).map((s, i) => <span key={i} className={`chip ${chipClass}`}>{formatValue(s)}</span>)}
          </div>
      }
    </div>
  )
}

// ── Skeleton ───────────────────────────────────────────────────────────────────
function ResultsSkeleton() {
  return (
    <div className="container" style={{ paddingTop: '60px' }}>
      <div className="skeleton" style={{ height: '40px', width: '300px', marginBottom: '16px' }} />
      <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: '24px' }}>
        <div className="skeleton" style={{ height: '280px', borderRadius: '20px' }} />
        <div className="skeleton" style={{ height: '280px', borderRadius: '20px' }} />
      </div>
    </div>
  )
}

// ── Page Export ────────────────────────────────────────────────────────────────
export default function ResultsPage() {
  return (
    <Suspense fallback={<ResultsSkeleton />}>
      <ResultsContent />
    </Suspense>
  )
}
