import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'

const emptyAdopter = { full_name: '', document_id: '', phone: '', email: '', address: '', housing_type: 'casa', responsible_commitment: true }

export default function AdoptionsPage() {
  const [catalog, setCatalog] = useState([])
  const [adopters, setAdopters] = useState([])
  const [requests, setRequests] = useState([])
  const [adopter, setAdopter] = useState(emptyAdopter)
  const [request, setRequest] = useState({ animal_id: '', adopter_id: '' })
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    const [c, a, r] = await Promise.all([
      apiFetch('/adoptions/catalog?limit=200'),
      apiFetch('/adoptions/adopters?limit=200'),
      apiFetch('/adoptions/requests?limit=200'),
    ])
    setCatalog(c); setAdopters(a); setRequests(r)
  }

  useEffect(() => { load().catch((e) => setError(e.message)) }, [])

  async function saveAdopter(e) {
    e.preventDefault(); setError(''); setMessage('')
    try {
      const created = await apiFetch('/adoptions/adopters', { method: 'POST', body: adopter })
      setRequest((r) => ({ ...r, adopter_id: created.id }))
      setAdopter(emptyAdopter); setMessage('Adoptante registrado. Ahora puede crear la solicitud.'); load()
    } catch (err) { setError(err.message) }
  }

  async function saveRequest(e) {
    e.preventDefault(); setError(''); setMessage('')
    try {
      await apiFetch('/adoptions/requests', { method: 'POST', body: request })
      setRequest({ animal_id: '', adopter_id: '' }); setMessage('Solicitud de adopción creada'); load()
    } catch (err) { setError(err.message) }
  }

  async function updateStatus(id, status) {
    setError(''); setMessage('')
    try {
      await apiFetch(`/adoptions/requests/${id}`, { method: 'PATCH', body: { status } })
      setMessage('Estado actualizado'); load()
    } catch (err) { setError(err.message) }
  }

  return (
    <div>
      <div className="page-header"><h2>Adopciones y tenencia responsable</h2></div>
      {error && <div className="error">{error}</div>}
      {message && <div className="success">{message}</div>}

      <div className="card">
        <h3>Catálogo de animales aptos ({catalog.length})</h3>
        <table>
          <thead><tr><th>Código</th><th>Especie</th><th>Raza</th><th>Situación</th><th>Comuna</th></tr></thead>
          <tbody>
            {catalog.map((a) => (
              <tr key={a.id}><td>{a.code}</td><td>{a.species}</td><td>{a.breed || '—'}</td><td><span className="tag">{a.situation}</span></td><td>{a.comuna || '—'}</td></tr>
            ))}
            {catalog.length === 0 && <tr><td colSpan="5">No hay animales disponibles para adopción.</td></tr>}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Registrar adoptante</h3>
        <form className="form-grid" onSubmit={saveAdopter}>
          <label>Nombre completo <input value={adopter.full_name} onChange={(e) => setAdopter({ ...adopter, full_name: e.target.value })} required /></label>
          <label>Documento <input value={adopter.document_id} onChange={(e) => setAdopter({ ...adopter, document_id: e.target.value })} required /></label>
          <label>Teléfono <input value={adopter.phone} onChange={(e) => setAdopter({ ...adopter, phone: e.target.value })} /></label>
          <label>Correo <input type="email" value={adopter.email} onChange={(e) => setAdopter({ ...adopter, email: e.target.value })} /></label>
          <label>Dirección <input value={adopter.address} onChange={(e) => setAdopter({ ...adopter, address: e.target.value })} /></label>
          <label>Vivienda <input value={adopter.housing_type} onChange={(e) => setAdopter({ ...adopter, housing_type: e.target.value })} /></label>
          <div><button type="submit">Guardar adoptante</button></div>
        </form>
      </div>

      <div className="card">
        <h3>Nueva solicitud de adopción</h3>
        <form className="form-grid" onSubmit={saveRequest}>
          <label>Animal
            <select value={request.animal_id} onChange={(e) => setRequest({ ...request, animal_id: e.target.value })} required>
              <option value="">Seleccione…</option>
              {catalog.map((a) => <option key={a.id} value={a.id}>{a.code} — {a.species}</option>)}
            </select>
          </label>
          <label>Adoptante
            <select value={request.adopter_id} onChange={(e) => setRequest({ ...request, adopter_id: e.target.value })} required>
              <option value="">Seleccione…</option>
              {adopters.map((a) => <option key={a.id} value={a.id}>{a.full_name} — {a.document_id}</option>)}
            </select>
          </label>
          <div><button type="submit">Crear solicitud</button></div>
        </form>
      </div>

      <div className="card">
        <h3>Solicitudes</h3>
        <table>
          <thead><tr><th>Animal</th><th>Adoptante</th><th>Estado</th><th>Fecha</th><th>Acciones</th></tr></thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.id}>
                <td>{catalog.find((a) => a.id === r.animal_id)?.code || r.animal_id.slice(0, 8)}</td>
                <td>{adopters.find((a) => a.id === r.adopter_id)?.full_name || r.adopter_id.slice(0, 8)}</td>
                <td><span className="tag">{r.status}</span></td>
                <td>{r.request_date}</td>
                <td>
                  <select value="" onChange={(e) => e.target.value && updateStatus(r.id, e.target.value)}>
                    <option value="">Cambiar estado…</option>
                    {['pendiente','en_estudio','aprobada','rechazada'].map((s) => <option key={s} value={s}>{s}</option>)}
                  </select>
                </td>
              </tr>
            ))}
            {requests.length === 0 && <tr><td colSpan="5">No hay solicitudes registradas.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
