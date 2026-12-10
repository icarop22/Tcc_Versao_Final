import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { AuthProvider, useAuth } from './context/AuthContext'
import { DisciplinesPage } from './pages/DisciplinesPage'
import { LoginPage } from './pages/LoginPage'
import { PresentationsPage } from './pages/PresentationsPage'
import { RoomsPage } from './pages/RoomsPage'
import { UsersPage } from './pages/UsersPage'

function AppRoutes() {
  const { user, loading } = useAuth()

  if (loading) {
    return <p className="empty-state">Carregando sessão...</p>
  }

  if (!user) {
    return (
      <Routes>
        <Route path="/" element={<LoginPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    )
  }

  const isAdmin = user.perfil === 'admin'

  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/apresentacoes" element={<PresentationsPage />} />
        {isAdmin && (
          <>
            <Route path="/disciplinas" element={<DisciplinesPage />} />
            <Route path="/salas" element={<RoomsPage />} />
            <Route path="/usuarios" element={<UsersPage />} />
          </>
        )}
        <Route path="*" element={<Navigate to="/apresentacoes" replace />} />
      </Route>
    </Routes>
  )
}

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  )
}
