import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'

export default function HealthPage() {
  const [animals, setAnimals] = useState([])
  const [alerts, setAlerts] = useState([])
  const [tab, setTab] = useState('vaccination')
  const [form, setForm] = useState({ animal_id: '', applied_at: new Date().toISOString().slice(0, 10), next_due_at: '' })
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    apiFetch('/animals/?limit=200').then(setAnimals).catch((e) => setError(e.message))
    apiFetch('/health/alerts/vaccinations?days_ahead=30').then(setAlerts).catch(() => {})
  }, [])

  async function submit(e) {
    e.preventDefault()
    setError(''); setMessage('')
    const { animal_id, ...rest } = form
    const payload = Object.fromEntries(Object.entries(rest).filter(([, v]) => v !== ''))
    if (payload.zoonotic_alert !== undefined) payload.zoonotic_alert = payload.zoonotic_alert === 'true'
    const paths = {
      vaccination: `/health/animals/${animal_id}/vaccinations`,
      deworming: `/health/animals/${animal_id}/dewormings`,
      clinical: `/health/animals/${animal_id}/clinical-records`,
    }
    try {
      await apiFetch(paths[tab], { method: 'POST', body: payload })
      setMessage('Registro sanitario guardado')
    } catch (err) {
      setError(err.message)
    }
  }

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }))

  return (
    <div>
      <div className="page-header"><h2>Gestión sanitaria</h2></div>
      {error && <div className="error">{error}</div>}
      {message && <div className="success">{message}</div>}

      <div className="card">
        <h3>Nuevo registro clínico</h3>
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
          {[['vaccination','Vacunación'],['deworming','Desparasitación'],['clinical','Historial clínico']].map(([key, label]) => (
            <button key={key} className={tab === key ? '' : 'secondary'} onClick={() => setTab(key)}>{label}</button>
          ))}
        </div>
        <form className="form-grid" onSubmit={submit}>
          <label>Animal
            <select value={form.animal_id} onChange={set('animal_id')} required>
              <option value="">Seleccione…</option>
              {animals.map((a) => <option key={a.id} value={a.id}>{a.code} — {a.species}</option>)}
            </select>
          </label>
          {tab === 'vaccination' && (
            <>
              <label>Vacuna <input placeholder="Rabia, triple, quintuple…" value={form.vaccine_type || ''} onChange={set('vaccine_type')} required /></label>
              <label>Lote <input value={form.lot || ''} onChange={set('lot')} /></label>
            </>
          )}
          {tab === 'deworming' && (
            <>
              <label>Tipo
                <select value={form.kind || 'interna'} onChange={set('kind')}>
                  <option value="interna">Interna</option><option value="externa">Externa</option>
                </select>
              </label>
              <label>Principio activo <input value={form.active_ingredient || ''} onChange={set('active_ingredient')} /></label>
            </>
          )}
          {tab === 'clinical' && (
            <label>Diagnóstico <input value={form.diagnosis || ''} onChange={set('diagnosis')} required /></label>
          )}
          <label>Fecha de aplicación <input type="date" value={form.applied_at} onChange={set('applied_at')} required /></label>
          {tab !== 'clinical' && (
            <label>Próximo refuerzo <input type="date" value={form.next_due_at} onChange={set('next_due_at')} /></label>
          )}
          <label>Veterinario <input value={form.veterinarian || ''} onChange={set('veterinarian')} /></label>
          {tab === 'clinical' && (
            <label>Alerta zoonótica
              <select value={form.zoonotic_alert || 'false'} onChange={set('zoonotic_alert')}>
                <option value="false">No</option><option value="true">Sí</option>
              </select>
            </label>
          )}
          <div><button type="submit">Guardar registro</button></div>
        </form>
      </div>

      <div className="card">
        <h3>Alertas de refuerzo ({alerts.length})</h3>
        <table>
          <thead><tr><th>Código</th><th>Vacuna</th><th>Vence</th><th>Días</th></tr></thead>
          <tbody>
            {alerts.map((a) => (
              <tr key={`${a.animal_id}-${a.vaccine_type}`}>
                <td>{a.animal_code}</td><td>{a.vaccine_type}</td><td>{a.next_due_at}</td><td>{a.days_overdue}</td>
              </tr>
            ))}
            {alerts.length === 0 && <tr><td colSpan="4">Sin alertas activas.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
