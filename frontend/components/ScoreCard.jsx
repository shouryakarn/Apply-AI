'use client'

function getScoreColor(score) {
  if (score >= 80) return '#00d9c0'
  if (score >= 60) return '#6378ff'
  if (score >= 40) return '#fbbf24'
  return '#f87171'
}

function getScoreLabel(score) {
  if (score >= 80) return 'Excellent Fit'
  if (score >= 60) return 'Good Match'
  if (score >= 40) return 'Moderate Fit'
  return 'Needs Work'
}

export default function ScoreCard({ score = 0 }) {
  const clampedScore = Math.max(0, Math.min(100, score))
  const color = getScoreColor(clampedScore)
  const label = getScoreLabel(clampedScore)

  // SVG parameters
  const size = 180
  const strokeWidth = 12
  const radius = (size - strokeWidth) / 2
  const circumference = radius * 2 * Math.PI
  const strokeDashoffset = circumference - (clampedScore / 100) * circumference

  return (
    <div className="glass-card" style={{ padding: '32px 24px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', height: '100%', justifyContent: 'center' }}>
      <h3 style={{ marginBottom: '24px', fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Match Score</h3>
      
      <div style={{ position: 'relative', width: size, height: size, marginBottom: '24px' }}>
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} style={{ transform: 'rotate(-90deg)', overflow: 'visible' }}>
          {/* Background track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.06)"
            strokeWidth={strokeWidth}
          />
          {/* Progress circle */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            style={{ 
              transition: 'stroke-dashoffset 1.5s ease-out',
              filter: `drop-shadow(0 0 8px ${color}66)` 
            }}
          />
        </svg>
        
        {/* Score Text */}
        <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <span style={{ fontSize: '3rem', fontWeight: 800, color, fontFamily: 'Space Grotesk, sans-serif', lineHeight: 1 }}>{clampedScore}</span>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '4px', fontWeight: 500 }}>/ 100</span>
        </div>
      </div>

      {/* Status Label & Legend */}
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '16px' }}>
        <div style={{ 
          background: `${color}15`, 
          color, 
          border: `1px solid ${color}40`, 
          fontSize: '0.85rem', 
          padding: '6px 16px', 
          borderRadius: '24px',
          fontWeight: 600,
          letterSpacing: '0.5px',
          textTransform: 'uppercase',
          boxShadow: `0 4px 12px ${color}1a`
        }}>
          {label}
        </div>

        {/* Tier indicator to provide context that this is a category scale */}
        <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
          {['#f87171', '#fbbf24', '#6378ff', '#00d9c0'].map((tierColor, i) => (
            <div key={i} style={{ 
              width: '24px', 
              height: '4px', 
              borderRadius: '2px', 
              background: tierColor,
              opacity: tierColor === color ? 1 : 0.2,
              boxShadow: tierColor === color ? `0 0 8px ${tierColor}` : 'none',
              transition: 'all 0.3s ease'
            }} />
          ))}
        </div>
      </div>
    </div>
  )
}
