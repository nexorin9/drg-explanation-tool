export interface DRGResultData {
  drg_code: string
  drg_name: string
  mdc: string
  weight: number
  avg_cost: number
  confidence: number
  grouping_reason: string
  explanation: string
  alternatives: Array<{ code: string; name: string; weight: number; avg_cost: number }>
}


interface Props {
  result: DRGResultData
}

export default function DRGResultCard({ result }: Props) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {/* 主分组卡片 */}
      <div className="card" style={{ borderLeft: '4px solid var(--color-primary)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
          <div>
            <span style={{ fontSize: '0.875rem', color: 'var(--color-text-muted)' }}>DRG 分组</span>
            <h3 style={{ fontSize: '1.5rem', marginTop: '0.25rem' }}>{result.drg_code} {result.drg_name}</h3>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--color-primary)' }}>
              {result.weight}
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>相对权重</div>
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', marginBottom: '0.75rem' }}>
          <div><span style={{ color: 'var(--color-text-muted)' }}>MDC分类：</span>{result.mdc}</div>
          <div><span style={{ color: 'var(--color-text-muted)' }}>预估费用：</span>{result.avg_cost.toLocaleString()}元</div>
          <div><span style={{ color: 'var(--color-text-muted)' }}>置信度：</span>{(result.confidence * 100).toFixed(0)}%</div>
        </div>
        <div style={{ fontSize: '0.875rem', color: 'var(--color-text-muted)', padding: '0.5rem', background: 'var(--color-bg)', borderRadius: 'var(--radius)' }}>
          {result.grouping_reason}
        </div>
      </div>

      {/* LLM 解释 */}
      <div className="card">
        <h3 style={{ fontSize: '1rem', marginBottom: '0.75rem', color: 'var(--color-text)' }}>LLM 解释</h3>
        <div style={{ lineHeight: 1.7, whiteSpace: 'pre-wrap' }}>{result.explanation}</div>
      </div>

      {/* 备选组对比 */}
      {result.alternatives && result.alternatives.length > 0 && (
        <div className="card">
          <h3 style={{ fontSize: '1rem', marginBottom: '0.75rem', color: 'var(--color-text)' }}>备选组对比</h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--color-border)' }}>
                  <th style={{ textAlign: 'left', padding: '0.5rem' }}>DRG 代码</th>
                  <th style={{ textAlign: 'left', padding: '0.5rem' }}>DRG 名称</th>
                  <th style={{ textAlign: 'right', padding: '0.5rem' }}>权重</th>
                  <th style={{ textAlign: 'right', padding: '0.5rem' }}>预估费用</th>
                </tr>
              </thead>
              <tbody>
                {result.alternatives.map(alt => (
                  <tr key={alt.code} style={{ borderBottom: '1px solid var(--color-border)' }}>
                    <td style={{ padding: '0.5rem' }}>{alt.code}</td>
                    <td style={{ padding: '0.5rem' }}>{alt.name}</td>
                    <td style={{ padding: '0.5rem', textAlign: 'right', color: alt.weight > result.weight ? 'var(--color-success)' : alt.weight < result.weight ? 'var(--color-danger)' : 'inherit' }}>
                      {alt.weight > result.weight ? '+' : ''}{alt.weight}
                    </td>
                    <td style={{ padding: '0.5rem', textAlign: 'right' }}>{alt.avg_cost.toLocaleString()}元</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}