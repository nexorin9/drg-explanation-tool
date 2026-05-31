import React, { useState } from 'react'

export interface DRGInput {
  primary_diagnosis: string
  diagnosis_name: string
  primary_procedure: string
  procedures: string[]
}


interface Props {
  onSubmit: (input: DRGInput) => void
  loading: boolean
}

export default function DRGInputForm({ onSubmit, loading }: Props) {
  const [diagnosis, setDiagnosis] = useState('')
  const [proc, setProc] = useState('')


  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!diagnosis.trim()) return
    onSubmit({
      primary_diagnosis: diagnosis.trim(),
      diagnosis_name: diagnosis.trim(),
      primary_procedure: proc.trim(),
      procedures: proc.trim() ? [proc.trim()] : []
    })
  }


  return (
    <form onSubmit={handleSubmit} className="card">
      <h2 style={{ marginBottom: '1rem', fontSize: '1.25rem' }}>DRG 分组查询</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <div>
          <label style={{ display: 'block', marginBottom: '0.25rem', fontWeight: 500 }}>
            主诊断 ICD-10 编码 *
          </label>
          <input
            type="text"
            value={diagnosis}
            onChange={e => setDiagnosis(e.target.value)}
            placeholder="例如：E11.9（2型糖尿病 без осложнений）"
            required
            style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: 'var(--radius)', fontSize: '1rem' }}
          />
        </div>
        <div>
          <label style={{ display: 'block', marginBottom: '0.25rem', fontWeight: 500 }}>
            手术 ICD-9-CM-3 编码（选填）
          </label>
          <input
            type="text"
            value={proc}
            onChange={e => setProc(e.target.value)}
            placeholder="例如：47.01（腹腔镜阑尾切除术）"
            style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: 'var(--radius)', fontSize: '1rem' }}
          />
        </div>
        <button
          type="submit"
          disabled={loading || !diagnosis.trim()}
          style={{
            padding: '0.625rem 1rem',
            background: loading ? 'var(--color-text-muted)' : 'var(--color-primary)',
            color: '#fff',
            border: 'none',
            borderRadius: 'var(--radius)',
            fontSize: '1rem',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? '查询中...' : '查询 DRG 分组'}
        </button>
      </div>
    </form>
  )
}