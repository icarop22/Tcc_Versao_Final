import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Modal } from '../components/Modal'
import { ApiError, apiRequest } from '../services/http'
import type { Disciplina } from '../types'

export function DisciplinesPage() {
  const [items, setItems] = useState<Disciplina[]>([])
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Disciplina | null>(null)
  const [nome, setNome] = useState('')
  const [modalError, setModalError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const loadData = useCallback(async () => {
    setLoading(true)
    setPageError(null)
    try {
      const data = await apiRequest<Disciplina[]>('/disciplinas')
      setItems(data)
    } catch (err) {
      setPageError(err instanceof ApiError ? err.message : 'Erro ao carregar disciplinas.')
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
    setModalError(null)
    setModalOpen(true)
  }

  function openEdit(item: Disciplina) {
    setEditing(item)
    setNome(item.nome)
    setModalError(null)
    setModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setModalError(null)
    setSaving(true)
    try {
      if (editing) {
        await apiRequest<Disciplina>(`/disciplinas/${editing.id}`, {
          method: 'PUT',
          body: { nome },
        })
      } else {
        await apiRequest<Disciplina>('/disciplinas', {
          method: 'POST',
          body: { nome },
        })
      }
      setModalOpen(false)
      await loadData()
    } catch (err) {
      setModalError(err instanceof ApiError ? err.message : 'Erro ao salvar disciplina.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="content-section">
      <div className="section-header">
        <div>
          <h1>Disciplinas</h1>
          <p className="subtitle">Organize as disciplinas vinculadas às bancas de TCC.</p>
        </div>
        <button type="button" className="btn-primary" onClick={openCreate}>
          Cadastrar disciplina
        </button>
      </div>

      {pageError && (
        <div className="alert-error" role="alert">
          {pageError}
        </div>
      )}

      <div className="table-card">
        {loading ? (
          <p className="empty-state">Carregando disciplinas...</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Nome</th>
                <th>Ações</th>
              </tr>
            </thead>
            <tbody>
              {items.length === 0 ? (
                <tr>
                  <td colSpan={3} className="empty-state">
                    Nenhuma disciplina cadastrada.
                  </td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.nome}</td>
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
                ))
              )}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={editing ? 'Editar disciplina' : 'Cadastrar disciplina'}
          error={modalError}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={(e) => void handleSubmit(e)} className="form-stack">
            <div className="field">
              <label htmlFor="disc-nome">Nome</label>
              <input
                id="disc-nome"
                type="text"
                required
                value={nome}
                onChange={(e) => setNome(e.target.value)}
              />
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
                Salvar disciplina
              </button>
            </div>
          </form>
        </Modal>
      )}
    </section>
  )
}
