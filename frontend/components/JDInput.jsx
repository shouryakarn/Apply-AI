'use client'

const SAMPLE_JD = `Software Engineer — Full Stack (Python & React)

We are looking for a passionate Full Stack Engineer to join our growing engineering team. You will work on building scalable web services and beautiful user interfaces.

Responsibilities:
- Design and implement RESTful APIs using Python (FastAPI or Django REST)
- Build responsive frontend components with React and TypeScript
- Write unit and integration tests for all features
- Collaborate with product and design teams in an agile environment
- Optimize application performance and database queries

Requirements:
- 3+ years of experience in full-stack development
- Proficiency in Python, React, and TypeScript
- Experience with PostgreSQL or MongoDB
- Familiarity with Docker, CI/CD pipelines, and cloud services (AWS/GCP)
- Strong understanding of REST API design
- Git version control experience

Preferred:
- Experience with Redis or message queues (Kafka, RabbitMQ)
- Knowledge of Next.js or Vue.js
- Open-source contributions`

export default function JDInput({ value, onChange }) {
  const charCount = value.length
  const isValid = charCount >= 50

  return (
    <div
      className="glass-card"
      style={{ padding: '24px', display: 'flex', flexDirection: 'column', minHeight: '280px' }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '1.2rem' }}>📋</span>
          <h3 style={{ fontSize: '1rem', margin: 0 }}>Job Description</h3>
        </div>
        <div style={{ display: 'flex', align: 'center', gap: '8px' }}>
          {isValid
            ? <span className="chip chip-success" style={{ fontSize: '0.7rem' }}>✓ Valid</span>
            : <span className="chip chip-error" style={{ fontSize: '0.7rem' }}>Min 50 chars</span>
          }
        </div>
      </div>

      <textarea
        id="jd-textarea"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Paste the full job description here…&#10;&#10;Include: role title, responsibilities, required skills, preferred qualifications. The more detail, the better the AI optimization."
        style={{
          flex: 1,
          minHeight: '200px',
          background: 'rgba(255,255,255,0.03)',
          border: `1px solid ${isValid ? 'rgba(0,217,192,0.3)' : 'var(--border)'}`,
          borderRadius: 'var(--radius-sm)',
          color: 'var(--text-primary)',
          fontSize: '0.875rem',
          lineHeight: 1.7,
          padding: '14px',
          resize: 'vertical',
          outline: 'none',
          fontFamily: 'Inter, sans-serif',
          transition: 'border-color 0.3s',
        }}
        onFocus={e => e.target.style.borderColor = 'var(--border-accent)'}
        onBlur={e => e.target.style.borderColor = isValid ? 'rgba(0,217,192,0.3)' : 'var(--border)'}
      />

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '10px' }}>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          {charCount.toLocaleString()} characters
        </span>
        {!value && (
          <button
            id="btn-load-sample-jd"
            onClick={() => onChange(SAMPLE_JD)}
            style={{
              background: 'transparent',
              border: '1px solid var(--border)',
              color: 'var(--text-secondary)',
              borderRadius: '50px',
              padding: '4px 12px',
              cursor: 'pointer',
              fontSize: '0.75rem',
              fontFamily: 'Inter, sans-serif',
              transition: 'all 0.2s',
            }}
            onMouseOver={e => { e.target.style.borderColor = 'var(--border-accent)'; e.target.style.color = 'var(--accent-1)' }}
            onMouseOut={e => { e.target.style.borderColor = 'var(--border)'; e.target.style.color = 'var(--text-secondary)' }}
          >
            Try Sample JD
          </button>
        )}
        {value && (
          <button
            id="btn-clear-jd"
            onClick={() => onChange('')}
            style={{
              background: 'transparent',
              border: '1px solid var(--border)',
              color: 'var(--text-muted)',
              borderRadius: '50px',
              padding: '4px 12px',
              cursor: 'pointer',
              fontSize: '0.75rem',
              fontFamily: 'Inter, sans-serif',
            }}
          >
            Clear
          </button>
        )}
      </div>
    </div>
  )
}
