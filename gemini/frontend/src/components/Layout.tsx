import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { PERFIL_LABELS } from '../types'

export function Layout() {
  const { user, versionLabel, logout } = useAuth()
  const isAdmin = user?.perfil === 'admin'

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-title">Agenda de TCC</span>
          <span className="version-badge">Versão {versionLabel}</span>
        </div>

        <nav className="main-nav" aria-label="Navegação principal">
          <NavLink to="/apresentacoes">Apresentações</NavLink>
          {isAdmin && (
            <>
              <NavLink to="/disciplinas">Disciplinas</NavLink>
              <NavLink to="/salas">Salas</NavLink>
              <NavLink to="/usuarios">Usuários</NavLink>
            </>
          )}
        </nav>

        <div className="user-bar">
          {user && (
            <div className="user-meta">
              <strong>{user.nome}</strong>
              <span>{PERFIL_LABELS[user.perfil]}</span>
            </div>
          )}
          <button type="button" className="btn-secondary" onClick={() => void logout()}>
            Sair
          </button>
        </div>
      </header>

      <main className="page-container">
        <Outlet />
      </main>
    </div>
  )
}
