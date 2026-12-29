import { useEffect, useState } from 'react'
import { apiFetch, getToken } from '../services/api'

export default function ReportsPage() {
  const [kpis, setKpis] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => { apiFetch('/reports/kpis').then(setKpis).catch((e) => setError(e.message)) }, [])

  async function downloadCsv() {
    const response = await fetch('/api/v1/reports/kpis/export.csv', {
      headers: { Authorization: `Bearer ${getToken()}` },
    })
    if (!response.ok) { setError('No se pudo descargar el CSV'); return }
    const blob = await response.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'kpis_armenia_fauna.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div>
      <div className="page-header">
        <h2>Analítica y reportes</h2>
        <button onClick={downloadCsv}>Descargar CSV</button>
      </div>
      {error && <div className="error">{error}</div>}

      {kpis && (
        <>
          <div className="grid">
            <div className="kpi"><span>Total animales</span><strong>{kpis.total_animals}</strong></div>
            <div className="kpi"><span>Esterilizados</span><strong>{kpis.sterilized_count}</strong></div>
            <div className="kpi"><span>Vacunados</span><strong>{kpis.vaccinated_animals}</strong></div>
            <div className="kpi"><span>Desparasitados vigentes</span><strong>{kpis.dewormed_animals}</strong></div>
            <div className="kpi"><span>Adoptados</span><strong>{kpis.adopted_count}</strong></div>
          </div>

          <div className="card" style={{ marginTop: '1.25rem' }}>
            <h3>Distribución por comuna</h3>
            <table>
              <thead><tr><th>Comuna</th><th>Animales</th></tr></thead>
              <tbody>
                {kpis.total_by_comuna.map((c) => <tr key={c.comuna || 'na'}><td>{c.comuna || 'Sin comuna'}</td><td>{c.total}</td></tr>)}
                {kpis.total_by_comuna.length === 0 && <tr><td colSpan="2">Sin datos por comuna.</td></tr>}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Distribución por situación</h3>
            <table>
              <thead><tr><th>Estado</th><th>Animales</th></tr></thead>
              <tbody>
                {Object.entries(kpis.total_by_situation).map(([k, v]) => <tr key={k}><td>{k}</td><td>{v}</td></tr>)}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}
