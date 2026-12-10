import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, NavLink, Route, Routes } from 'react-router-dom'
import { api, type Perfil, sessao } from './api'
import { useDados } from './dados'
import { Apresentacoes } from './pages/Apresentacoes'
import { Disciplinas, Salas } from './pages/Cadastros'
import { Login } from './pages/Login'
import { Usuarios } from './pages/Usuarios'
import './styles.css'

interface Eu { perfil: Perfil; nome: string }
const NOMES: Record<Perfil, string> = { admin: 'Administrador', aluno: 'Aluno', orientador: 'Orientador', avaliador: 'Avaliador' }

function useVersao() {
  const [versao, setVersao] = useState('')
  useEffect(() => {
    void fetch('/config.json').then((r) => r.json()).then((c: { versao: string }) => setVersao(c.versao))
  }, [])
  return versao
}

function App() {
  const [token, setToken] = useState(sessao.token())
  const versao = useVersao()

  function entrar(novo: string) {
    sessao.guardar(novo)
    setToken(novo)
  }
  async function sair() {
    await api('/auth/logout', 'POST').catch(() => undefined)
    sessao.limpar()
    setToken(null)
  }

  if (!token) return <Login versao={versao} aoEntrar={entrar} />
  return <Area key={token} versao={versao} sair={sair} />
}

function Area({ versao, sair }: { versao: string; sair: () => void }) {
  const eu = useDados<Eu>('/auth/me')
  if (eu.erro) return <p className="erro" role="alert">{eu.erro.message}</p>
  if (!eu.data) return <p className="aviso">Carregando…</p>
  const admin = eu.data.perfil === 'admin'

  return (
    <>
      <header>
        <strong>Agenda de TCC</strong>
        <span className="etiqueta">Versão {versao}</span>
        <nav>
          <NavLink to="/apresentacoes">Apresentações</NavLink>
          {admin && <NavLink to="/disciplinas">Disciplinas</NavLink>}
          {admin && <NavLink to="/salas">Salas</NavLink>}
          {admin && <NavLink to="/usuarios">Usuários</NavLink>}
        </nav>
        <span className="quem">{eu.data.nome}{eu.data.nome !== NOMES[eu.data.perfil] && ` · ${NOMES[eu.data.perfil]}`}</span>
        <button className="secundario" onClick={sair}>Sair</button>
      </header>
      <main>
        <Routes>
          <Route path="/apresentacoes" element={<Apresentacoes admin={admin} />} />
          {admin && <Route path="/disciplinas" element={<Disciplinas />} />}
          {admin && <Route path="/salas" element={<Salas />} />}
          {admin && <Route path="/usuarios" element={<Usuarios />} />}
          <Route path="*" element={<Navigate to="/apresentacoes" replace />} />
        </Routes>
      </main>
    </>
  )
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
