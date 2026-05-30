'use client'
import { useState, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import UploadZone from '../components/UploadZone'
import JDInput from '../components/JDInput'
import ProgressStepper from '../components/ProgressStepper'

const STEPS = [
  { id: 'resume_parser',    icon: '📄', label: 'Parsing Resume',      desc: 'Extracting structured data from your resume' },
  { id: 'jd_analyzer',     icon: '🔍', label: 'Analyzing JD',         desc: 'Identifying requirements & ATS keywords' },
  { id: 'gap_scorer',      icon: '📊', label: 'Scoring Fit',          desc: 'Calculating match score & skill gaps' },
  { id: 'resume_rewriter', icon: '✍️', label: 'Rewriting Resume',     desc: 'Optimizing content with JD keywords' },
  { id: 'pdf_generator',   icon: '📑', label: 'Generating PDF',       desc: 'Creating your polished, download-ready resume' },
]

export default function HomePage() {
  const router = useRouter()
  const [file, setFile] = useState(null)
  const [jdText, setJdText] = useState('')
  const [loading, setLoading] = useState(false)
  const [currentStep, setCurrentStep] = useState(-1)
  const [error, setError] = useState('')

  const canSubmit = file && jdText.trim().length > 50

  const handleAnalyze = useCallback(async () => {
    if (!canSubmit) return
    setLoading(true)
    setError('')
    setCurrentStep(0)

    // Simulate step progression (agent runs server-side sequentially)
    const stepInterval = setInterval(() => {
      setCurrentStep(prev => {
        if (prev < STEPS.length - 1) return prev + 1
        clearInterval(stepInterval)
        return prev
      })
    }, 3000)

    try {
      const formData = new FormData()
      formData.append('resume_file', file)
      formData.append('jd_text', jdText)

      const res = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        body: formData,
      })

      clearInterval(stepInterval)

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Server error: ${res.status}`)
      }

      const data = await res.json()
      setCurrentStep(STEPS.length - 1)

      // Small delay so user sees completion
      setTimeout(() => {
        sessionStorage.setItem('resumeai_result', JSON.stringify(data))
        router.push(`/results?session=${data.session_id}`)
      }, 800)
    } catch (err) {
      clearInterval(stepInterval)
      setCurrentStep(-1)
      setError(err.message || 'Something went wrong. Please try again.')
      setLoading(false)
    }
  }, [file, jdText, canSubmit, router])

  return (
    <div className="container" style={{ paddingTop: '32px', paddingBottom: '80px' }}>

      {/* ── Hero ──────────────────────────────────────────────────────────── */}
      <div style={{ textAlign: 'center', marginBottom: '56px' }} className="anim-fade-up">
        <span className="section-label">Powered by LangGraph + Gemini 1.5 Flash</span>
        <h1 style={{ marginTop: '10px', marginBottom: '20px' }}>
          Tailor Your Resume{' '}
          <span className="gradient-text">to Any Job</span>
          <br />in Seconds
        </h1>
        <p style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', maxWidth: '560px', margin: '0 auto', lineHeight: 1.7 }}>
          Upload your resume, paste the job description. Our 5-step AI agent scores the fit,
          rewrites your resume, and delivers a polished PDF — ready to submit.
        </p>

        {/* Feature Pills */}
        <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', flexWrap: 'wrap', marginTop: '28px' }}>
          {['Match Score 0–100', 'Skill Gap Report', 'AI Resume Rewrite', 'ATS-Optimized PDF'].map(f => (
            <span key={f} className="chip chip-info">{f}</span>
          ))}
        </div>
      </div>

      {/* ── Upload + JD Grid ────────────────────────────────────────────── */}
      {!loading && (
        <div
          className="anim-fade-up-1 upload-grid"
          style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginBottom: '32px' }}
        >
          <UploadZone file={file} setFile={setFile} />
          <JDInput value={jdText} onChange={setJdText} />
        </div>
      )}

      {/* ── Error ─────────────────────────────────────────────────────── */}
      {error && (
        <div
          className="glass-card anim-fade-up"
          style={{ padding: '16px 20px', marginBottom: '24px', borderColor: 'rgba(248,113,113,0.3)', background: 'rgba(248,113,113,0.05)' }}
        >
          <p style={{ color: 'var(--error)', margin: 0, fontSize: '0.9rem' }}>
            ⚠️ {error}
          </p>
        </div>
      )}

      {/* ── Progress Stepper (shown during loading) ────────────────────── */}
      {loading && (
        <ProgressStepper steps={STEPS} currentStep={currentStep} />
      )}

      {/* ── CTA Button ────────────────────────────────────────────────── */}
      {!loading && (
        <div className="anim-fade-up-2" style={{ textAlign: 'center', marginTop: '8px' }}>
          <button
            id="btn-analyze"
            className="btn-primary"
            onClick={handleAnalyze}
            disabled={!canSubmit}
            style={{ fontSize: '1.05rem', padding: '16px 48px' }}
          >
            <span>⚡</span>
            Analyze &amp; Optimize Resume
          </button>
          {!canSubmit && (
            <p style={{ marginTop: '12px', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Upload your resume and paste a job description (min. 50 chars) to continue
            </p>
          )}
        </div>
      )}

      {/* ── Stats Bar ─────────────────────────────────────────────────── */}
      {!loading && (
        <div className="anim-fade-up-2" style={{ display: 'flex', justifyContent: 'center', gap: '48px', marginTop: '48px', flexWrap: 'wrap' }}>
          {[
            { value: '5', label: 'AI Agent Nodes' },
            { value: '~20s', label: 'Avg. Processing Time' },
            { value: '0–100', label: 'Match Score Range' },
          ].map(stat => (
            <div key={stat.label} style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '2rem', fontWeight: 800, background: 'var(--gradient)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', backgroundClip: 'text', fontFamily: 'Space Grotesk, sans-serif' }}>
                {stat.value}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '4px' }}>{stat.label}</div>
            </div>
          ))}
        </div>
      )}

      {/* ── How It Works ──────────────────────────────────────────────── */}
      {!loading && (
        <div style={{ marginTop: '80px' }} className="anim-fade-up-3">
          <h2 style={{ textAlign: 'center', marginBottom: '12px' }}>
            How It <span className="gradient-text">Works</span>
          </h2>
          <p style={{ textAlign: 'center', color: 'var(--text-muted)', marginBottom: '40px', fontSize: '0.9rem' }}>
            A fully agentic LangGraph pipeline runs 5 specialized nodes end-to-end
          </p>
          <div className="steps-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px' }}>
            {STEPS.map((step, i) => (
              <div key={step.id} className="glass-card step-card" style={{ padding: '28px 16px', textAlign: 'center' }}>
                <div style={{ fontSize: '2.2rem', marginBottom: '12px' }}>{step.icon}</div>
                <div style={{
                  width: '28px', height: '28px', borderRadius: '50%', background: 'var(--gradient)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '0.75rem', fontWeight: '800', margin: '0 auto 12px', color: 'white',
                  boxShadow: '0 4px 12px rgba(99,120,255,0.4)',
                }}>
                  {i + 1}
                </div>
                <h3 style={{ fontSize: '0.88rem', marginBottom: '8px', color: 'var(--text-primary)' }}>{step.label}</h3>
                <p style={{ fontSize: '0.74rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Footer ────────────────────────────────────────────────────── */}
      {!loading && (
        <div style={{ textAlign: 'center', marginTop: '80px', paddingTop: '32px', borderTop: '1px solid var(--border)' }}>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Built with{' '}
            <span style={{ color: 'var(--accent-1)' }}>LangGraph</span> · {' '}
            <span style={{ color: 'var(--accent-2)' }}>Google Gemini 1.5 Flash</span> · {' '}
            <span style={{ color: 'var(--accent-3)' }}>FastAPI</span> · {' '}
            <span style={{ color: 'var(--text-secondary)' }}>Next.js</span>
          </p>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '6px' }}>
            <a href="/history" style={{ color: 'var(--accent-1)', textDecoration: 'none' }}>📋 View Analysis History</a>
          </p>
        </div>
      )}

      <style jsx>{`
        @media (max-width: 768px) {
          .upload-grid {
            grid-template-columns: 1fr !important;
          }
          .steps-grid {
            grid-template-columns: 1fr 1fr !important;
          }
        }
        @media (max-width: 480px) {
          .steps-grid {
            grid-template-columns: 1fr !important;
          }
        }
        .step-card {
          transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
        }
        .step-card:hover {
          transform: translateY(-4px);
        }
      `}</style>
    </div>
  )
}
