import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'

const empty = { species: 'canino', description: '', latitude: '', longitude: '', neighborhood: '', comuna: '' }

export default function SightingsPage() {
  const [list, setList] = useState([])
  const [form, setForm] = useState(empty)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    try { setList(await apiFetch('/sightings/?limit=200')) } catch (e) { setError(e.message) }
  }
  useEffect(() => { load() }, [])

  function useMyLocation() {
    if (!navigator.geolocation) { setError('Geolocalización no soportada'); return }
    setMessage('Obteniendo ubicación...')
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setForm((f) => ({ ...f, latitude: pos.coords.latitude.toFixed(6), longitude: pos.coords.longitude.toFixed(6) }))
        setMessage(`Ubicación capturada (precisión ~${Math.round(pos.coords.accuracy)} m)`)
      },
      (err) => { setMessage(''); setError('No se pudo obtener ubicación: ' + (err.message || 'permiso denegado')) },
      { enableHighAccuracy: true, timeout: 10000 }
    )
  }

  async function submit(e) {
    e.preventDefault(); setError(''); setMessage('')
    const payload = { ...form }
    ;['latitude', 'longitude'].forEach((k) => {
      if (payload[k] === '') delete payload[k]
      else payload[k] = Number(payload[k])
    })
    Object.keys(payload).forEach((k) => { if (payload[k] === '') delete payload[k] })
    try {
      await apiFetch('/sightings/', { method: 'POST', body: payload })
      setForm(empty); setMessage('Avistamiento reportado'); load()
    } catch (err) { setError(err.message) }
  }

  async function setStatus(id, status) {
    try {
      await apiFetch(`/sightings/${id}`, { method: 'PATCH', body: { status } })
      load()
    } catch (err) { setError(err.message) }
  }

  return (
    <div>
      <div className="page-header"><h2>Reportes de avistamiento</h2></div>
      {error && <div className="error">{error}</div>}
      {message && <div className="success">{message}</div>}

      <form className="card form-grid" onSubmit={submit}>
        <label>Especie
          <select value={form.species} onChange={(e) => setForm({ ...form, species: e.target.value })}>
            <option value="canino">Canino</option><option value="felino">Felino</option>
          </select>
        </label>
        <label>Descripción <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
        <label>Latitud <input type="number" step="any" value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} /></label>
        <label>Longitud <input type="number" step="any" value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} /></label>
        <div style={{ display: 'flex', alignItems: 'end' }}><button type="button" className="secondary" onClick={useMyLocation}>📍 Usar mi ubicación</button></div>
        <label>Barrio <input value={form.neighborhood} onChange={(e) => setForm({ ...form, neighborhood: e.target.value })} /></label>
        <label>Comuna <input value={form.comuna} onChange={(e) => setForm({ ...form, comuna: e.target.value })} /></label>
        <div><button type="submit">Reportar avistamiento</button></div>
      </form>

      <div className="card">
        <table>
          <thead><tr><th>Especie</th><th>Barrio</th><th>Comuna</th><th>Estado</th><th>Fecha</th><th>Acción</th></tr></thead>
          <tbody>
            {list.map((s) => (
              <tr key={s.id}>
                <td>{s.species}</td><td>{s.neighborhood || '—'}</td><td>{s.comuna || '—'}</td>
                <td><span className="tag">{s.status}</span></td><td>{new Date(s.created_at).toLocaleDateString()}</td>
                <td>
                  <select value="" onChange={(e) => e.target.value && setStatus(s.id, e.target.value)}>
                    <option value="">Actualizar…</option>
                    {['nuevo','atendido','descartado'].map((v) => <option key={v} value={v}>{v}</option>)}
                  </select>
                </td>
              </tr>
            ))}
            {list.length === 0 && <tr><td colSpan="6">No hay reportes registrados.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
