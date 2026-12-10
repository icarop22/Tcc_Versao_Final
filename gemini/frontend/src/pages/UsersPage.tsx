import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Modal } from '../components/Modal'
import { ApiError, apiRequest } from '../services/http'
import { PERFIL_LABELS, type Perfil, type Usuario } from '../types'

export function UsersPage() {
  const [items, setItems] = useState<Usuario[]>([])
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Usuario | null>(null)
  const [nome, setNome] = useState('')
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [perfil, setPerfil] = useState<Perfil>('aluno')
  const [modalError, setModalError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const loadData = useCallback(async () => {
    setLoading(true)
    setPageError(null)
    try {
      const data = await apiRequest<Usuario[]>('/usuarios')
      setItems(data)
    } catch (err) {
      setPageError(err instanceof ApiError ? err.message : 'Erro ao carregar usuários.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadData()
  }, [loadData])

  function openCreate() {
    setEditing(null)
    setNome('')
    setEmail('')
    setSenha('')
    setPerfil('aluno')
    setModalError(null)
    setModalOpen(true)
  }

  function openEdit(item: Usuario) {
    setEditing(item)
    setNome(item.nome)
    setEmail(item.email ?? '')
    setSenha('')
    setPerfil(item.perfil)
    setModalError(null)
    setModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setModalError(null)
    setSaving(true)
    try {
      if (editing) {
        const body: Record<string, unknown> = { nome, email, perfil }
        if (senha.length > 0) {
          body.senha = senha
        }
        await apiRequest<Usuario>(`/usuarios/${editing.id}`, {
          method: 'PUT',
          body,
        })
      } else {
        await apiRequest<Usuario>('/usuarios', {
          method: 'POST',
          body: { nome, email, senha, perfil },
        })
      }
      setModalOpen(false)
      await loadData()
    } catch (err) {
      setModalError(err instanceof ApiError ? err.message : 'Erro ao salvar usuário.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="content-section">
      <div className="section-header">
        <div>
          <h1>Usuários</h1>
          <p className="subtitle">Gerencie alunos, orientadores, avaliadores e administradores.</p>
        </div>
        <button type="button" className="btn-primary" onClick={openCreate}>
          Cadastrar usuário
        </button>
      </div>

      {pageError && (
        <div className="alert-error" role="alert">
          {pageError}
        </div>
      )}

      <div className="table-card">
        {loading ? (
          <p className="empty-state">Carregando usuários...</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Nome</th>
                <th>E-mail</th>
                <th>Perfil</th>
                <th>Ações</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td>{item.nome}</td>
                  <td>{item.email ?? '—'}</td>
                  <td>{PERFIL_LABELS[item.perfil]}</td>
                  <td className="actions-cell">
                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={() => openEdit(item)}
                    >
                      Editar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={editing ? 'Editar usuário' : 'Cadastrar usuário'}
          error={modalError}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={(e) => void handleSubmit(e)} className="form-stack">
            <div className="field">
              <label htmlFor="user-nome">Nome</label>
              <input
                id="user-nome"
                type="text"
                required
                value={nome}
                onChange={(e) => setNome(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="user-email">E-mail</label>
              <input
                id="user-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="user-senha">Senha</label>
              <input
                id="user-senha"
                type="password"
                required={!editing}
                placeholder={editing ? 'Deixe em branco para manter a senha atual' : ''}
                value={senha}
                onChange={(e) => setSenha(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="user-perfil">Perfil</label>
              <select
                id="user-perfil"
                value={perfil}
                onChange={(e) => setPerfil(e.target.value as Perfil)}
              >
                <option value="aluno">Aluno</option>
                <option value="orientador">Orientador</option>
                <option value="avaliador">Professor avaliador</option>
                <option value="admin">Administrador</option>
              </select>
            </div>

            <div className="modal-actions">
              <button
                type="button"
                className="btn-secondary"
                onClick={() => setModalOpen(false)}
              >
                Voltar
              </button>
              <button type="submit" className="btn-primary" disabled={saving}>
                Salvar usuário
              </button>
            </div>
          </form>
        </Modal>
      )}
    </section>
  )
}
