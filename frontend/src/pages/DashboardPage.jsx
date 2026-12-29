import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { user } = useAuth()
  const [kpis, setKpis] = useState(null)
  const [alerts, setAlerts] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    apiFetch('/reports/kpis').then(setKpis).catch((e) => setError(e.message))
    apiFetch('/health/alerts/vaccinations?days_ahead=30')
      .then(setAlerts)
      .catch(() => setAlerts([]))
  }, [])

  return (
    <div>
      <div className="page-header">
        <h2>Bienvenido, {user?.full_name}</h2>
        <p>Rol: {user?.role} · Resumen operativo de fauna callejera en Armenia</p>
      </div>

      {error && <div className="error">No se pudieron cargar los KPIs: {error}</div>}

      {kpis && (
        <div className="grid">
          <div className="kpi"><span>Animales registrados</span><strong>{kpis.total_animals}</strong></div>
          <div className="kpi"><span>Esterilización</span><strong>{kpis.sterilization_rate}%</strong></div>
          <div className="kpi"><span>Cobertura vacunal</span><strong>{kpis.vaccination_coverage}%</strong></div>
          <div className="kpi"><span>Desparasitación vigente</span><strong>{kpis.active_deworming_coverage}%</strong></div>
          <div className="kpi"><span>Adopciones</span><strong>{kpis.adoption_rate}%</strong></div>
        </div>
      )}

      <div className="card" style={{ marginTop: '1.25rem' }}>
        <h3>Alertas de vacunación ({alerts.length})</h3>
        {alerts.length === 0 ? (
          <p>No hay vacunas próximas a vencer.</p>
        ) : (
          <table>
            <thead><tr><th>Código</th><th>Vacuna</th><th>Vencimiento</th><th>Días</th></tr></thead>
            <tbody>
              {alerts.map((a) => (
                <tr key={`${a.animal_id}-${a.vaccine_type}`}>
                  <td>{a.animal_code}</td>
                  <td>{a.vaccine_type}</td>
                  <td>{a.next_due_at}</td>
                  <td>{a.days_overdue > 0 ? `+${a.days_overdue}` : a.days_overdue}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
