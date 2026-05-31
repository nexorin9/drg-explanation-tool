import { useState } from 'react'
import { Toaster, toast } from 'react-hot-toast'
import DRGInputForm, { DRGInput } from './components/DRGInputForm'
import DRGResultCard, { DRGResultData } from './components/DRGResultCard'


export default function App() {
  const [result, setResult] = useState<DRGResultData | null>(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (input: DRGInput) => {
    setLoading(true)
    setResult(null)
    try {
      const res = await fetch('/api/group', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input)
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setResult(data)
    } catch {
      toast.error('查询失败，请检查 DRG 分组服务是否启动')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <Toaster position="top-right" />
      <header style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--color-primary)' }}>
          DRG 分组结果可解释性工具
        </h1>
        <p style={{ color: 'var(--color-text-muted)', marginTop: '0.25rem' }}>
          输入主诊断和手术操作，获取 DRG 分组结果与 LLM 解释
        </p>
      </header>
      <DRGInputForm onSubmit={handleSubmit} loading={loading} />
      {result && <DRGResultCard result={result} />}
      {!result && !loading && (
        <div className="card" style={{ textAlign: 'center', color: 'var(--color-text-muted)', padding: '3rem' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🔍</div>
          <p>输入诊断编码开始查询 DRG 分组</p>
          <p style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
            示例：主诊断 <code>E11.9</code>（2型糖尿病无并发症）
          </p>
        </div>
      )}
    </div>
  )
}