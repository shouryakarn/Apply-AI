'use client'

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: '20px' }}>
      <p style={{ fontSize: '0.7rem', fontWeight: 700, letterSpacing: '0.12em', textTransform: 'uppercase', color: 'var(--text-muted)', marginBottom: '6px' }}>
        {title}
      </p>
      {children}
    </div>
  )
}

function formatValue(value) {
  if (value == null) return ''
  if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') {
    return String(value)
  }
  if (Array.isArray(value)) {
    return value.map(formatValue).filter(Boolean).join(', ')
  }
  if (typeof value === 'object') {
    return Object.values(value).map(formatValue).filter(Boolean).join(' - ')
  }
  return String(value)
}

export default function ResumePreview({ resume, title, accent }) {
  if (!resume) return (
    <div className="glass-card" style={{ padding: '32px', color: 'var(--text-muted)', textAlign: 'center' }}>
      No resume data available.
    </div>
  )

  const accentStyle = accent ? { borderColor: 'rgba(99,120,255,0.35)' } : {}

  return (
    <div className="glass-card" style={{ padding: '32px', ...accentStyle }}>
      <div style={{ marginBottom: '24px', paddingBottom: '20px', borderBottom: '1px solid var(--border)' }}>
        <h2 style={{ fontSize: '1.5rem', marginBottom: '6px' }}>
          {formatValue(resume.name) || 'Candidate'}
          {accent && <span className="chip chip-info" style={{ marginLeft: '12px', fontSize: '0.65rem', verticalAlign: 'middle' }}>AI Optimized</span>}
        </h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
          {resume.email && <span>Email: {formatValue(resume.email)}</span>}
          {resume.phone && <span>Phone: {formatValue(resume.phone)}</span>}
          {resume.location && <span>Location: {formatValue(resume.location)}</span>}
          {resume.linkedin && <a href={formatValue(resume.linkedin)} style={{ color: 'var(--accent-1)' }} target="_blank" rel="noopener noreferrer">LinkedIn</a>}
        </div>
      </div>

      {resume.key_qualifications?.length > 0 && (
        <Section title="Key Qualifications">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
            {resume.key_qualifications.map((q, i) => (
              <div key={i} style={{ padding: '8px 12px', borderRadius: 'var(--radius-sm)', background: 'rgba(99,120,255,0.07)', border: '1px solid rgba(99,120,255,0.15)', fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                {formatValue(q)}
              </div>
            ))}
          </div>
        </Section>
      )}

      {resume.summary && (
        <Section title="Professional Summary">
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.8 }}>{formatValue(resume.summary)}</p>
        </Section>
      )}

      {resume.skills?.length > 0 && (
        <Section title="Technical Skills">
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {resume.skills.map((skill, i) => <span key={i} className="chip chip-info" style={{ fontSize: '0.78rem' }}>{formatValue(skill)}</span>)}
          </div>
        </Section>
      )}

      {resume.experience?.length > 0 && (
        <Section title="Work Experience">
          {resume.experience.map((job, i) => (
            <div key={i} style={{ marginBottom: '18px', paddingLeft: '12px', borderLeft: '2px solid var(--border-accent)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '4px', marginBottom: '6px' }}>
                <p style={{ fontWeight: 700, color: 'var(--text-primary)', fontSize: '0.95rem' }}>
                  {formatValue(job.title)}
                  {job.company && <span style={{ color: 'var(--text-secondary)', fontWeight: 400 }}> - {formatValue(job.company)}</span>}
                </p>
                {job.duration && <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>{formatValue(job.duration)}</span>}
              </div>
              <ul style={{ paddingLeft: '16px', listStyle: 'disc', color: 'var(--text-secondary)', fontSize: '0.85rem', lineHeight: 1.8 }}>
                {(job.responsibilities || []).map((r, j) => <li key={j}>{formatValue(r)}</li>)}
              </ul>
            </div>
          ))}
        </Section>
      )}

      {resume.education?.length > 0 && (
        <Section title="Education">
          {resume.education.map((edu, i) => (
            <div key={i} style={{ marginBottom: '10px' }}>
              <p style={{ fontWeight: 600, fontSize: '0.9rem' }}>
                {formatValue(edu.degree)}
                {edu.institution && <span style={{ color: 'var(--text-secondary)', fontWeight: 400 }}> - {formatValue(edu.institution)}</span>}
              </p>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                {[formatValue(edu.year), edu.gpa && `GPA: ${formatValue(edu.gpa)}`].filter(Boolean).join(' | ')}
              </p>
            </div>
          ))}
        </Section>
      )}

      {resume.projects?.length > 0 && (
        <Section title="Projects">
          {resume.projects.map((proj, i) => (
            <div key={i} style={{ marginBottom: '12px' }}>
              <p style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: '3px' }}>{formatValue(proj.name)}</p>
              {proj.description && <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '4px' }}>{formatValue(proj.description)}</p>}
              {proj.technologies?.length > 0 && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                  {proj.technologies.map((t, j) => <span key={j} className="chip chip-warning" style={{ fontSize: '0.7rem' }}>{formatValue(t)}</span>)}
                </div>
              )}
            </div>
          ))}
        </Section>
      )}

      {resume.certifications?.length > 0 && (
        <Section title="Certifications">
          <ul style={{ paddingLeft: '16px', color: 'var(--text-secondary)', fontSize: '0.85rem', lineHeight: 1.8 }}>
            {resume.certifications.map((c, i) => <li key={i}>{formatValue(c)}</li>)}
          </ul>
        </Section>
      )}
    </div>
  )
}
