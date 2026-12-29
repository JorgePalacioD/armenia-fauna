import { Navigate, NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import AnimalsPage from './pages/AnimalsPage'
import HealthPage from './pages/HealthPage'
import SterilizationsPage from './pages/SterilizationsPage'
import AdoptionsPage from './pages/AdoptionsPage'
import SightingsPage from './pages/SightingsPage'
import ReportsPage from './pages/ReportsPage'

function Layout({ children }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const links = [
    ['/', 'Dashboard'],
    ['/animales', 'Animales'],
    ['/sanidad', 'Sanidad'],
    ['/esterilizacion', 'Esterilización'],
    ['/adopciones', 'Adopciones'],
    ['/avistamientos', 'Avistamientos'],
    ['/reportes', 'Reportes'],
  ]

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>Armenia Fauna 🐾</h1>
        {links.map(([to, label]) => (
          <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>
        ))}
        <button
          className="logout"
          onClick={() => { logout(); navigate('/login') }}
        >Cerrar sesión ({user?.role})</button>
      </aside>
      <main className="main">{children}</main>
    </div>
  )
}

function Protected({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div>Cargando…</div>
  if (!user) return <Navigate to="/login" replace />
  return <Layout>{children}</Layout>
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<Protected><DashboardPage /></Protected>} />
      <Route path="/animales" element={<Protected><AnimalsPage /></Protected>} />
      <Route path="/sanidad" element={<Protected><HealthPage /></Protected>} />
      <Route path="/esterilizacion" element={<Protected><SterilizationsPage /></Protected>} />
      <Route path="/adopciones" element={<Protected><AdoptionsPage /></Protected>} />
      <Route path="/avistamientos" element={<Protected><SightingsPage /></Protected>} />
      <Route path="/reportes" element={<Protected><ReportsPage /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
