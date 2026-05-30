'use client'
import { useCallback, useRef } from 'react'

const ACCEPTED = '.pdf,.doc,.docx,.txt'

export default function UploadZone({ file, setFile }) {
  const inputRef = useRef(null)

  const onDrop = useCallback((e) => {
    e.preventDefault()
    const dropped = e.dataTransfer?.files?.[0]
    if (dropped) setFile(dropped)
  }, [setFile])

  const onDragOver = (e) => e.preventDefault()

  const onFileChange = (e) => {
    const selected = e.target.files?.[0]
    if (selected) setFile(selected)
  }

  const clearFile = (e) => {
    e.stopPropagation()
    setFile(null)
    if (inputRef.current) inputRef.current.value = ''
  }

  const ext = file?.name?.split('.').pop()?.toUpperCase()

  return (
    <div
      className="glass-card"
      style={{
        padding: '32px 24px',
        minHeight: '280px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        cursor: 'pointer',
        transition: 'all 0.3s',
        borderColor: file ? 'rgba(99,120,255,0.5)' : undefined,
        background: file ? 'rgba(99,120,255,0.05)' : undefined,
      }}
      onDrop={onDrop}
      onDragOver={onDragOver}
      onClick={() => !file && inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        id="resume-file-input"
        type="file"
        accept={ACCEPTED}
        onChange={onFileChange}
        style={{ display: 'none' }}
      />

      {!file ? (
        <>
          {/* Upload Icon */}
          <div style={{
            width: '72px', height: '72px', borderRadius: '50%',
            background: 'rgba(99,120,255,0.1)', border: '2px dashed rgba(99,120,255,0.4)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1.8rem', marginBottom: '20px',
            animation: 'pulse-glow 2s ease-in-out infinite',
          }}>
            📂
          </div>
          <h3 style={{ marginBottom: '8px', fontSize: '1rem' }}>Drop your resume here</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '20px', textAlign: 'center' }}>
            Drag & drop or click to browse
          </p>
          <span className="chip chip-info">PDF • DOCX • TXT</span>
        </>
      ) : (
        <>
          {/* File Preview */}
          <div style={{
            width: '72px', height: '72px', borderRadius: 'var(--radius-md)',
            background: 'var(--gradient)', display: 'flex', alignItems: 'center',
            justifyContent: 'center', fontSize: '1rem', fontWeight: '800',
            color: 'white', marginBottom: '16px', boxShadow: '0 8px 24px rgba(99,120,255,0.3)',
          }}>
            {ext}
          </div>
          <p style={{ fontWeight: 600, marginBottom: '4px', textAlign: 'center', fontSize: '0.9rem', wordBreak: 'break-all' }}>
            {file.name}
          </p>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '20px' }}>
            {(file.size / 1024).toFixed(1)} KB
          </p>
          <div style={{ display: 'flex', gap: '8px' }}>
            <span className="chip chip-success">✓ Ready to analyze</span>
            <button
              id="btn-clear-file"
              onClick={clearFile}
              style={{ background: 'transparent', border: '1px solid var(--border)', color: 'var(--text-muted)', borderRadius: '50px', padding: '4px 12px', cursor: 'pointer', fontSize: '0.75rem', fontFamily: 'Inter, sans-serif' }}
            >
              Remove
            </button>
          </div>
        </>
      )}
    </div>
  )
}
