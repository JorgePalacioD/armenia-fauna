import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'

export default function SterilizationsPage() {
  const [animals, setAnimals] = useState([])
  const [campaigns, setCampaigns] = useState([])
  const [summary, setSummary] = useState([])
  const [record, setRecord] = useState({ animal_id: '', status: 'programado', procedure_date: '', veterinarian: '', responsible_entity: '' })
  const [campaign, setCampaign] = useState({ name: '', comuna: '', neighborhood: '', campaign_date: '', animals_sterilized: 0 })
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    const [a, c, s] = await Promise.all([
      apiFetch('/animals/?limit=200'),
      apiFetch('/sterilizations/campaigns?limit=200'),
      apiFetch('/sterilizations/campaigns/summary'),
    ])
    setAnimals(a); setCampaigns(c); setSummary(s)
  }

  useEffect(() => { load().catch((e) => setError(e.message)) }, [])

  async function saveRecord(e) {
    e.preventDefault(); setError(''); setMessage('')
    const { animal_id, ...payload } = record
    try {
      await apiFetch(`/sterilizations/animals/${animal_id}`, { method: 'POST', body: Object.fromEntries(Object.entries(payload).filter(([, v]) => v !== '')) })
      setMessage('Estado reproductivo registrado'); load()
    } catch (err) { setError(err.message) }
  }

  async function saveCampaign(e) {
    e.preventDefault(); setError(''); setMessage('')
    try {
      await apiFetch('/sterilizations/campaigns', { method: 'POST', body: campaign })
      setMessage('Campaña registrada'); setCampaign({ name: '', comuna: '', neighborhood: '', campaign_date: '', animals_sterilized: 0 }); load()
    } catch (err) { setError(err.message) }
  }

  return (
    <div>
      <div className="page-header"><h2>Control de sobrepoblación</h2></div>
      {error && <div className="error">{error}</div>}
      {message && <div className="success">{message}</div>}

      <div className="card">
        <h3>Registro reproductivo por animal</h3>
        <form className="form-grid" onSubmit={saveRecord}>
          <label>Animal
            <select value={record.animal_id} onChange={(e) => setRecord({ ...record, animal_id: e.target.value })} required>
              <option value="">Seleccione…</option>
              {animals.map((a) => <option key={a.id} value={a.id}>{a.code} — {a.species}</option>)}
            </select>
          </label>
          <label>Estado
            <select value={record.status} onChange={(e) => setRecord({ ...record, status: e.target.value })}>
              <option value="entero">Entero</option><option value="programado">Programado</option><option value="esterilizado">Esterilizado</option>
            </select>
          </label>
          <label>Fecha procedimiento <input type="date" value={record.procedure_date} onChange={(e) => setRecord({ ...record, procedure_date: e.target.value })} /></label>
          <label>Veterinario <input value={record.veterinarian} onChange={(e) => setRecord({ ...record, veterinarian: e.target.value })} /></label>
          <label>Entidad responsable <input value={record.responsible_entity} onChange={(e) => setRecord({ ...record, responsible_entity: e.target.value })} /></label>
          <div><button type="submit">Guardar</button></div>
        </form>
      </div>

      <div className="card">
        <h3>Campañas y brigadas</h3>
        <form className="form-grid" onSubmit={saveCampaign}>
          <label>Nombre <input value={campaign.name} onChange={(e) => setCampaign({ ...campaign, name: e.target.value })} required /></label>
          <label>Comuna <input value={campaign.comuna} onChange={(e) => setCampaign({ ...campaign, comuna: e.target.value })} /></label>
          <label>Barrio <input value={campaign.neighborhood} onChange={(e) => setCampaign({ ...campaign, neighborhood: e.target.value })} /></label>
          <label>Fecha <input type="date" value={campaign.campaign_date} onChange={(e) => setCampaign({ ...campaign, campaign_date: e.target.value })} required /></label>
          <label>Animales esterilizados <input type="number" min="0" value={campaign.animals_sterilized} onChange={(e) => setCampaign({ ...campaign, animals_sterilized: Number(e.target.value) })} /></label>
          <div><button type="submit">Guardar campaña</button></div>
        </form>
      </div>

      <div className="grid">
        {summary.map((s) => (
          <div className="kpi" key={s.comuna || 'sin-comuna'}>
            <span>{s.comuna || 'Sin comuna'}</span>
            <strong>{s.animals_sterilized}</strong>
            <small>{s.campaigns} campaña(s)</small>
          </div>
        ))}
      </div>

      <div className="card" style={{ marginTop: '1.25rem' }}>
        <table>
          <thead><tr><th>Campaña</th><th>Comuna</th><th>Fecha</th><th>Animales</th></tr></thead>
          <tbody>
            {campaigns.map((c) => (
              <tr key={c.id}><td>{c.name}</td><td>{c.comuna || '—'}</td><td>{c.campaign_date}</td><td>{c.animals_sterilized}</td></tr>
            ))}
            {campaigns.length === 0 && <tr><td colSpan="4">No hay campañas registradas.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
