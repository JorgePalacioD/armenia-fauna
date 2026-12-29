import { useEffect, useState } from 'react'
import { apiFetch } from '../services/api'

const initialForm = {
  code: '', name: '', species: 'canino', breed: '', sex: 'desconocido', birth_month: '', birth_year: '',
  color_marks: '', photo_url: '', health_status: 'desconocido', situation: 'en_calle',
  vulnerability_level: 'media', temperament: 'desconocido',
  latitude: '', longitude: '', neighborhood: '', comuna: '',
}

function calcAgeMonths(month, year) {
  if (!month || !year) return ''
  const now = new Date()
  const m = Number(month)
  const y = Number(year)
  if (!m || !y || m < 1 || m > 12) return ''
  const total = (now.getFullYear() - y) * 12 + (now.getMonth() + 1 - m)
  return total >= 0 ? total : ''
}

export default function AnimalsPage() {
  const [animals, setAnimals] = useState([])
  const [filters, setFilters] = useState({ species: '', situation: '', comuna: '' })
  const [form, setForm] = useState(initialForm)
  const [showForm, setShowForm] = useState(false)
  const [selected, setSelected] = useState(null)
  const [detail, setDetail] = useState({ vaccinations: [], dewormings: [], clinical: [], sterilizations: [], adoptions: [] })
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [editing, setEditing] = useState(null) // { type, id, data }
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function load() {
    const params = new URLSearchParams()
    Object.entries(filters).forEach(([key, value]) => { if (value) params.append(key, value) })
    try {
      setAnimals(await apiFetch(`/animals/?${params}`))
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => { load() }, [filters])

  async function openDetail(animal) {
    setSelected(animal)
    setLoadingDetail(true)
    setEditing(null)
    setDetail({ vaccinations: [], dewormings: [], clinical: [], sterilizations: [], adoptions: [] })
    try {
      const [vaccinations, dewormings, clinical, sterilizations, allAdoptions] = await Promise.all([
        apiFetch(`/health/animals/${animal.id}/vaccinations`).catch(() => []),
        apiFetch(`/health/animals/${animal.id}/dewormings`).catch(() => []),
        apiFetch(`/health/animals/${animal.id}/clinical-records`).catch(() => []),
        apiFetch(`/sterilizations/animals/${animal.id}`).catch(() => []),
        apiFetch('/adoptions/requests?limit=200').catch(() => []),
      ])
      setDetail({
        vaccinations,
        dewormings,
        clinical,
        sterilizations,
        adoptions: allAdoptions.filter((r) => r.animal_id === animal.id),
      })
    } finally {
      setLoadingDetail(false)
    }
  }

  async function deleteRecord(type, id) {
    if (!window.confirm('¿Eliminar esta anotación?')) return
    const paths = {
      vaccination: `/health/vaccinations/${id}`,
      deworming: `/health/dewormings/${id}`,
      clinical: `/health/clinical-records/${id}`,
      sterilization: `/sterilizations/records/${id}`,
    }
    try {
      await apiFetch(paths[type], { method: 'DELETE' })
      setMessage('Anotación eliminada')
      if (selected) openDetail(selected)
    } catch (err) { setError(err.message) }
  }

  async function saveEdit(e) {
    e.preventDefault()
    if (!editing || !selected) return
    const paths = {
      vaccination: `/health/vaccinations/${editing.id}`,
      deworming: `/health/dewormings/${editing.id}`,
      clinical: `/health/clinical-records/${editing.id}`,
      sterilization: `/sterilizations/records/${editing.id}`,
    }
    try {
      const payload = { ...editing.data }
      Object.keys(payload).forEach((k) => { if (payload[k] === '' || payload[k] === null) delete payload[k] })
      await apiFetch(paths[editing.type], { method: 'PATCH', body: payload })
      setMessage('Anotación actualizada')
      setEditing(null)
      openDetail(selected)
    } catch (err) { setError(err.message) }
  }

  async function handlePhoto(e) {
    const file = e.target.files?.[0]
    if (!file) return
    if (file.size > 2 * 1024 * 1024) {
      setError('La foto debe pesar menos de 2 MB')
      return
    }
    const reader = new FileReader()
    reader.onload = () => setForm((f) => ({ ...f, photo_url: reader.result }))
    reader.readAsDataURL(file)
  }

  async function deleteAnimal(animal) {
    if (!window.confirm(`¿Eliminar a ${animal.name || animal.code}? Esta acción no se puede deshacer.`)) return
    setError(''); setMessage('')
    try {
      await apiFetch(`/animals/${animal.id}`, { method: 'DELETE' })
      setMessage(`Animal ${animal.name || animal.code} eliminado`)
      if (selected?.id === animal.id) setSelected(null)
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  async function submit(e) {
    e.preventDefault()
    setError(''); setMessage('')
    const payload = { ...form }
    if (!payload.code) delete payload.code
    const age = calcAgeMonths(payload.birth_month, payload.birth_year)
    delete payload.birth_month
    delete payload.birth_year
    if (age === '') delete payload.estimated_age_months
    else payload.estimated_age_months = age
    ;['latitude', 'longitude'].forEach((k) => {
      if (payload[k] === '') delete payload[k]
      else payload[k] = Number(payload[k])
    })
    Object.keys(payload).forEach((k) => { if (payload[k] === '') delete payload[k] })
    try {
      const created = await apiFetch('/animals/', { method: 'POST', body: payload })
      setMessage(`${created.name || created.code} registrado correctamente`)
      setForm(initialForm)
      setShowForm(false)
      await load()
      openDetail(created)
    } catch (err) {
      setError(err.message)
    }
  }

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }))

  function useMyLocation() {
    if (!navigator.geolocation) {
      setError('Este dispositivo/navegador no soporta geolocalización')
      return
    }
    setError(''); setMessage('Obteniendo ubicación...')
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setForm((f) => ({
          ...f,
          latitude: pos.coords.latitude.toFixed(6),
          longitude: pos.coords.longitude.toFixed(6),
        }))
        setMessage(`Ubicación capturada (precisión ~${Math.round(pos.coords.accuracy)} m)`)
      },
      (err) => {
        setMessage('')
        setError('No se pudo obtener la ubicación: ' + (err.message || 'permiso denegado'))
      },
      { enableHighAccuracy: true, timeout: 10000 }
    )
  }

  return (
    <div>
      <div className="page-header">
        <h2>Ficha única de animales</h2>
        <button onClick={() => setShowForm(!showForm)} className={showForm ? 'secondary' : ''}>
          {showForm ? 'Cancelar' : 'Registrar animal'}
        </button>
      </div>

      {error && <div className="error">{error}</div>}
      {message && <div className="success">{message}</div>}

      {showForm && (
        <form className="card form-grid" onSubmit={submit}>
          <label>Código (automático) <input value={form.code} onChange={set('code')} placeholder="Se genera automáticamente (ej. 00001)" /></label>
          <label>Nombre del animal <input value={form.name} onChange={set('name')} placeholder="Ej. Luna" /></label>
          <label>Especie
            <select value={form.species} onChange={set('species')}>
              <option value="canino">Canino</option><option value="felino">Felino</option>
            </select>
          </label>
          <label>Raza aproximada <input value={form.breed} onChange={set('breed')} /></label>
          <label>Sexo
            <select value={form.sex} onChange={set('sex')}>
              <option value="desconocido">Desconocido</option><option value="macho">Macho</option><option value="hembra">Hembra</option>
            </select>
          </label>
          <label>Mes de nacimiento
            <select value={form.birth_month} onChange={set('birth_month')}>
              <option value="">Seleccione…</option>
              {[['1','Enero'],['2','Febrero'],['3','Marzo'],['4','Abril'],['5','Mayo'],['6','Junio'],['7','Julio'],['8','Agosto'],['9','Septiembre'],['10','Octubre'],['11','Noviembre'],['12','Diciembre']].map(([v,l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </label>
          <label>Año de nacimiento <input type="number" min="2000" max={new Date().getFullYear()} value={form.birth_year} onChange={set('birth_year')} placeholder="Ej. 2024" /></label>
          <label>Edad calculada
            <input value={(() => { const a = calcAgeMonths(form.birth_month, form.birth_year); return a === '' ? '—' : `${a} mes(es) (${Math.floor(a/12)} año(s) y ${a%12} mes(es))`; })()} readOnly />
          </label>
          <label>Color / señas <input value={form.color_marks} onChange={set('color_marks')} /></label>
          <label>Foto del animal
            <input type="file" accept="image/*" onChange={handlePhoto} />
          </label>
          <label>Estado de salud
            <select value={form.health_status} onChange={set('health_status')}>
              {['desconocido','sano','enfermo','en_tratamiento','critico'].map((v) => <option key={v} value={v}>{v}</option>)}
            </select>
          </label>
          <label>Situación
            <select value={form.situation} onChange={set('situation')}>
              {['en_calle','en_hogar_paso','en_centro_bienestar','en_proceso_adopcion','adoptado','fallecido'].map((v) => <option key={v} value={v}>{v}</option>)}
            </select>
          </label>
          <label>Vulnerabilidad
            <select value={form.vulnerability_level} onChange={set('vulnerability_level')}>
              {['baja','media','alta','critica'].map((v) => <option key={v} value={v}>{v}</option>)}
            </select>
          </label>
          <label>Temperamento
            <select value={form.temperament} onChange={set('temperament')}>
              {['desconocido','docil','timido','agresivo'].map((v) => <option key={v} value={v}>{v}</option>)}
            </select>
          </label>
          <label>Latitud <input type="number" step="any" value={form.latitude} onChange={set('latitude')} /></label>
          <label>Longitud <input type="number" step="any" value={form.longitude} onChange={set('longitude')} /></label>
          <div style={{ display: 'flex', alignItems: 'end' }}>
            <button type="button" className="secondary" onClick={useMyLocation}>📍 Usar mi ubicación</button>
          </div>
          <label>Barrio <input value={form.neighborhood} onChange={set('neighborhood')} /></label>
          <label>Comuna <input value={form.comuna} onChange={set('comuna')} /></label>
          {form.photo_url && (
            <div className="photo-preview"><img src={form.photo_url} alt="Vista previa" /></div>
          )}
          <div><button type="submit">Guardar</button></div>
        </form>
      )}

      <div className="card">
        <h3>Filtros</h3>
        <div className="form-grid">
          <label>Especie
            <select value={filters.species} onChange={(e) => setFilters({ ...filters, species: e.target.value })}>
              <option value="">Todas</option><option value="canino">Canino</option><option value="felino">Felino</option>
            </select>
          </label>
          <label>Situación
            <select value={filters.situation} onChange={(e) => setFilters({ ...filters, situation: e.target.value })}>
              <option value="">Todas</option>
              {['en_calle','en_hogar_paso','en_centro_bienestar','en_proceso_adopcion','adoptado','fallecido'].map((v) => <option key={v} value={v}>{v}</option>)}
            </select>
          </label>
          <label>Comuna <input value={filters.comuna} onChange={(e) => setFilters({ ...filters, comuna: e.target.value })} /></label>
        </div>
      </div>

      <div className="card">
        <table>
          <thead>
            <tr><th>Foto</th><th>Nombre</th><th>Código</th><th>Especie</th><th>Situación</th><th>Comuna</th><th></th></tr>
          </thead>
          <tbody>
            {animals.map((a) => (
              <tr key={a.id}>
                <td>{a.photo_url ? <img className="animal-thumb" src={a.photo_url} alt={a.name || a.code} /> : <span className="muted">Sin foto</span>}</td>
                <td>{a.name || '—'}</td>
                <td>{a.code}</td>
                <td>{a.species}</td>
                <td><span className="tag">{a.situation}</span></td>
                <td>{a.comuna || '—'}</td>
                <td>
                  <button className="secondary" onClick={() => openDetail(a)}>Ver</button>{' '}
                  <button className="danger" onClick={() => deleteAnimal(a)}>Eliminar</button>
                </td>
              </tr>
            ))}
            {animals.length === 0 && <tr><td colSpan="7">No hay animales registrados con estos filtros.</td></tr>}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="card animal-detail">
          <button className="close" onClick={() => setSelected(null)}>×</button>
          <div className="detail-photo">
            {selected.photo_url
              ? <img src={selected.photo_url} alt={selected.name || selected.code} />
              : <span className="muted">Sin foto registrada</span>}
          </div>
          <div className="detail-info">
            <h3>{selected.name || 'Animal sin nombre'} <small>({selected.code})</small></h3>
            <table>
              <tbody>
                <tr><th>Especie</th><td>{selected.species}</td></tr>
                <tr><th>Raza</th><td>{selected.breed || '—'}</td></tr>
                <tr><th>Sexo</th><td>{selected.sex}</td></tr>
                <tr><th>Edad</th><td>{selected.estimated_age_months != null ? `${selected.estimated_age_months} mes(es) (${Math.floor(selected.estimated_age_months/12)} año(s) y ${selected.estimated_age_months%12} mes(es))` : '—'}</td></tr>
                <tr><th>Color / señas</th><td>{selected.color_marks || '—'}</td></tr>
                <tr><th>Estado de salud</th><td>{selected.health_status}</td></tr>
                <tr><th>Situación</th><td>{selected.situation}</td></tr>
                <tr><th>Vulnerabilidad</th><td>{selected.vulnerability_level}</td></tr>
                <tr><th>Temperamento</th><td>{selected.temperament}</td></tr>
                <tr><th>Ubicación</th><td>
                  {[selected.neighborhood, selected.comuna].filter(Boolean).join(', ') || '—'}
                  {selected.latitude != null && selected.longitude != null && (<><br /><small>{selected.latitude}, {selected.longitude}</small></>)}
                </td></tr>
                <tr><th>Registrado</th><td>{new Date(selected.created_at).toLocaleString()}</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {selected && (
        <div className="card">
          <h3>Anotaciones del animal: {selected.name || selected.code}</h3>
          {loadingDetail && <p>Cargando historial...</p>}

          {editing && (
            <form className="card form-grid" onSubmit={saveEdit} style={{ background: '#f9fafb' }}>
              <h4 style={{ gridColumn: '1/-1' }}>Editar {editing.type}</h4>
              {editing.type === 'vaccination' && (<>
                <label>Vacuna <input value={editing.data.vaccine_type || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, vaccine_type: e.target.value } })} /></label>
                <label>Fecha aplicación <input type="date" value={editing.data.applied_at || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, applied_at: e.target.value } })} /></label>
                <label>Próximo refuerzo <input type="date" value={editing.data.next_due_at || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, next_due_at: e.target.value } })} /></label>
                <label>Lote <input value={editing.data.lot || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, lot: e.target.value } })} /></label>
                <label>Veterinario <input value={editing.data.veterinarian || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, veterinarian: e.target.value } })} /></label>
              </>)}
              {editing.type === 'deworming' && (<>
                <label>Tipo <select value={editing.data.kind || 'interna'} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, kind: e.target.value } })}><option value="interna">Interna</option><option value="externa">Externa</option></select></label>
                <label>Producto <input value={editing.data.product || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, product: e.target.value } })} /></label>
                <label>Principio activo <input value={editing.data.active_ingredient || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, active_ingredient: e.target.value } })} /></label>
                <label>Fecha aplicación <input type="date" value={editing.data.applied_at || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, applied_at: e.target.value } })} /></label>
                <label>Próximo control <input type="date" value={editing.data.next_due_at || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, next_due_at: e.target.value } })} /></label>
              </>)}
              {editing.type === 'clinical' && (<>
                <label>Diagnóstico <input value={editing.data.diagnosis || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, diagnosis: e.target.value } })} /></label>
                <label>Tratamiento <input value={editing.data.treatment || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, treatment: e.target.value } })} /></label>
                <label>Alerta zoonótica <select value={String(editing.data.zoonotic_alert ?? false)} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, zoonotic_alert: e.target.value === 'true' } })}><option value="false">No</option><option value="true">Sí</option></select></label>
                <label>Zona alerta <input value={editing.data.alert_zone || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, alert_zone: e.target.value } })} /></label>
                <label>Veterinario <input value={editing.data.veterinarian || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, veterinarian: e.target.value } })} /></label>
              </>)}
              {editing.type === 'sterilization' && (<>
                <label>Estado <select value={editing.data.status || 'programado'} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, status: e.target.value } })}><option value="entero">Entero</option><option value="programado">Programado</option><option value="esterilizado">Esterilizado</option></select></label>
                <label>Fecha procedimiento <input type="date" value={editing.data.procedure_date || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, procedure_date: e.target.value } })} /></label>
                <label>Veterinario <input value={editing.data.veterinarian || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, veterinarian: e.target.value } })} /></label>
                <label>Entidad <input value={editing.data.responsible_entity || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, responsible_entity: e.target.value } })} /></label>
                <label>Notas <input value={editing.data.notes || ''} onChange={(e) => setEditing({ ...editing, data: { ...editing.data, notes: e.target.value } })} /></label>
              </>)}
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button type="submit">Guardar cambios</button>
                <button type="button" className="secondary" onClick={() => setEditing(null)}>Cancelar</button>
              </div>
            </form>
          )}

          <div className="detail-sections">
            <section>
              <h4>Sanidad — Vacunas ({detail.vaccinations.length})</h4>
              {detail.vaccinations.length === 0 ? <p className="muted">Sin vacunas registradas.</p> : (
                <table>
                  <thead><tr><th>Vacuna</th><th>Aplicación</th><th>Próximo refuerzo</th><th>Lote</th><th>Veterinario</th><th>Acciones</th></tr></thead>
                  <tbody>
                    {detail.vaccinations.map((v) => (
                      <tr key={v.id}><td>{v.vaccine_type}</td><td>{v.applied_at}</td><td>{v.next_due_at || '—'}</td><td>{v.lot || '—'}</td><td>{v.veterinarian || '—'}</td>
                        <td><button className="secondary" onClick={() => setEditing({ type: 'vaccination', id: v.id, data: { ...v } })}>Editar</button>{' '}<button className="danger" onClick={() => deleteRecord('vaccination', v.id)}>Eliminar</button></td></tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section>
              <h4>Sanidad — Desparasitación ({detail.dewormings.length})</h4>
              {detail.dewormings.length === 0 ? <p className="muted">Sin desparasitaciones registradas.</p> : (
                <table>
                  <thead><tr><th>Tipo</th><th>Producto</th><th>Principio activo</th><th>Aplicación</th><th>Próximo control</th><th>Acciones</th></tr></thead>
                  <tbody>
                    {detail.dewormings.map((d) => (
                      <tr key={d.id}><td>{d.kind}</td><td>{d.product || '—'}</td><td>{d.active_ingredient || '—'}</td><td>{d.applied_at}</td><td>{d.next_due_at || '—'}</td>
                        <td><button className="secondary" onClick={() => setEditing({ type: 'deworming', id: d.id, data: { ...d } })}>Editar</button>{' '}<button className="danger" onClick={() => deleteRecord('deworming', d.id)}>Eliminar</button></td></tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section>
              <h4>Sanidad — Historial clínico ({detail.clinical.length})</h4>
              {detail.clinical.length === 0 ? <p className="muted">Sin registros clínicos.</p> : (
                <table>
                  <thead><tr><th>Fecha</th><th>Diagnóstico</th><th>Tratamiento</th><th>Alerta zoonótica</th><th>Veterinario</th><th>Acciones</th></tr></thead>
                  <tbody>
                    {detail.clinical.map((c) => (
                      <tr key={c.id}><td>{new Date(c.created_at).toLocaleDateString()}</td><td>{c.diagnosis}</td><td>{c.treatment || '—'}</td><td>{c.zoonotic_alert ? 'Sí' : 'No'}{c.alert_zone ? ` (${c.alert_zone})` : ''}</td><td>{c.veterinarian || '—'}</td>
                        <td><button className="secondary" onClick={() => setEditing({ type: 'clinical', id: c.id, data: { ...c } })}>Editar</button>{' '}<button className="danger" onClick={() => deleteRecord('clinical', c.id)}>Eliminar</button></td></tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section>
              <h4>Esterilización ({detail.sterilizations.length})</h4>
              {detail.sterilizations.length === 0 ? <p className="muted">Sin registros de esterilización.</p> : (
                <table>
                  <thead><tr><th>Estado</th><th>Fecha procedimiento</th><th>Veterinario</th><th>Entidad</th><th>Notas</th><th>Acciones</th></tr></thead>
                  <tbody>
                    {detail.sterilizations.map((s) => (
                      <tr key={s.id}><td><span className="tag">{s.status}</span></td><td>{s.procedure_date || '—'}</td><td>{s.veterinarian || '—'}</td><td>{s.responsible_entity || '—'}</td><td>{s.notes || '—'}</td>
                        <td><button className="secondary" onClick={() => setEditing({ type: 'sterilization', id: s.id, data: { ...s } })}>Editar</button>{' '}<button className="danger" onClick={() => deleteRecord('sterilization', s.id)}>Eliminar</button></td></tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section>
              <h4>Adopciones ({detail.adoptions.length})</h4>
              {detail.adoptions.length === 0 ? <p className="muted">Sin solicitudes de adopción.</p> : (
                <table>
                  <thead><tr><th>Fecha solicitud</th><th>Estado</th><th>Fecha entrega</th><th>Acta</th><th>Observaciones</th></tr></thead>
                  <tbody>
                    {detail.adoptions.map((a) => (
                      <tr key={a.id}><td>{a.request_date}</td><td><span className="tag">{a.status}</span></td><td>{a.delivery_date || '—'}</td><td>{a.delivery_act_number || '—'}</td><td>{a.evaluation_notes || '—'}</td></tr>
                    ))}
                  </tbody>
                </table>
              )}
              <p className="muted">Las solicitudes de adopción se editan desde el módulo Adopciones (cambio de estado/acta).</p>
            </section>
          </div>
        </div>
      )}
    </div>
  )
}
