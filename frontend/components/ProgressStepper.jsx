'use client'

export default function ProgressStepper({ steps, currentStep }) {
  return (
    <div className="glass-card anim-fade-up" style={{ padding: '40px 32px', marginBottom: '40px', textAlign: 'center' }}>
      {/* Title */}
      <div style={{ marginBottom: '40px' }}>
        <div className="spinner" style={{ width: '36px', height: '36px', margin: '0 auto 16px', borderWidth: '3px' }} />
        <h2 style={{ fontSize: '1.4rem', marginBottom: '8px' }}>
          AI Agent is Working…
        </h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
          {currentStep >= 0 && currentStep < steps.length
            ? steps[currentStep].desc
            : 'Initializing agent pipeline…'}
        </p>
      </div>

      {/* Steps */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0', flexWrap: 'wrap' }}>
        {steps.map((step, idx) => {
          const status = idx < currentStep ? 'done' : idx === currentStep ? 'active' : 'pending'
          return (
            <div key={step.id} style={{ display: 'flex', alignItems: 'center' }}>
              {/* Step Node */}
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '110px' }}>
                <div style={{
                  width: '52px', height: '52px', borderRadius: '50%',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '1.3rem',
                  background: status === 'done'   ? 'rgba(0,217,192,0.15)'  :
                               status === 'active' ? 'rgba(99,120,255,0.2)'  :
                                                     'rgba(255,255,255,0.04)',
                  border: `2px solid ${
                    status === 'done'   ? 'rgba(0,217,192,0.6)'  :
                    status === 'active' ? 'var(--accent-1)'       :
                                          'var(--border)'
                  }`,
                  boxShadow: status === 'active' ? '0 0 20px rgba(99,120,255,0.4)' : 'none',
                  transition: 'all 0.4s',
                  animation: status === 'active' ? 'pulse-glow 1.5s ease-in-out infinite' : 'none',
                  marginBottom: '10px',
                }}>
                  {status === 'done' ? '✓' : step.icon}
                </div>
                <p style={{
                  fontSize: '0.7rem',
                  fontWeight: status === 'active' ? 700 : 500,
                  color: status === 'done'   ? 'var(--success)'   :
                         status === 'active' ? 'var(--text-primary)' :
                                               'var(--text-muted)',
                  textAlign: 'center',
                  lineHeight: 1.3,
                  transition: 'color 0.4s',
                }}>
                  {step.label}
                </p>
              </div>

              {/* Connector Line */}
              {idx < steps.length - 1 && (
                <div style={{
                  width: '40px', height: '2px',
                  background: idx < currentStep
                    ? 'linear-gradient(90deg, var(--success), var(--accent-1))'
                    : 'var(--border)',
                  marginBottom: '28px',
                  transition: 'background 0.4s',
                  borderRadius: '1px',
                }} />
              )}
            </div>
          )
        })}
      </div>

      <p style={{ marginTop: '28px', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        ⏱ This usually takes 15–30 seconds depending on resume length
      </p>
    </div>
  )
}
