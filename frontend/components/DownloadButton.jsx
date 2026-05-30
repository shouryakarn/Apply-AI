'use client'
import { useState } from 'react'

export default function DownloadButton({ sessionId }) {
  const [loading, setLoading] = useState(false)
  const [done, setDone] = useState(false)

  const handleDownload = async () => {
    if (!sessionId || loading) return
    setLoading(true)
    try {
      const res = await fetch(`http://localhost:8000/api/download/${sessionId}`)
      if (!res.ok) throw new Error('Download failed')
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `optimized_resume_${sessionId.slice(0, 8)}.pdf`
      a.click()
      URL.revokeObjectURL(url)
      setDone(true)
      setTimeout(() => setDone(false), 3000)
    } catch (e) {
      alert('Download failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <button
      id="btn-download-pdf"
      className="btn-primary"
      onClick={handleDownload}
      disabled={loading}
      style={{ gap: '8px' }}
    >
      {loading ? (
        <><span className="spinner" /> Downloading…</>
      ) : done ? (
        <><span>✓</span> Downloaded!</>
      ) : (
        <><span>⬇</span> Download PDF</>
      )}
    </button>
  )
}
