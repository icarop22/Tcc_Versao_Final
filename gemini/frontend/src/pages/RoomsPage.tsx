import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { Modal } from '../components/Modal'
import { ApiError, apiRequest } from '../services/http'
import { MODALIDADE_LABELS, type Modalidade, type Sala } from '../types'

export function RoomsPage() {
  const [items, setItems] = useState<Sala[]>([])
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Sala | null>(null)
  const [nome, setNome] = useState('')
  const [modalidade, setModalidade] = useState<Modalidade>('presencial')
  const [modalError, setModalError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const loadData = useCallback(async () => {
    setLoading(true)
    setPageError(null)
    try {
      const data = await apiRequest<Sala[]>('/salas')
      setItems(data)
    } catch (err) {
      setPageError(err instanceof ApiError ? err.message : 'Erro ao carregar salas.')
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
    setModalidade('presencial')
    setModalError(null)
    setModalOpen(true)
  }

  function openEdit(item: Sala) {
    setEditing(item)
    setNome(item.nome)
    setModalidade(item.modalidade)
    setModalError(null)
    setModalOpen(true)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setModalError(null)
    setSaving(true)
    try {
      if (editing) {
        await apiRequest<Sala>(`/salas/${editing.id}`, {
          method: 'PUT',
          body: { nome, modalidade },
        })
      } else {
        await apiRequest<Sala>('/salas', {
          method: 'POST',
          body: { nome, modalidade },
        })
      }
      setModalOpen(false)
      await loadData()
    } catch (err) {
      setModalError(err instanceof ApiError ? err.message : 'Erro ao salvar sala.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="content-section">
      <div className="section-header">
        <div>
          <h1>Salas</h1>
          <p className="subtitle">Cadastre salas presenciais ou ambientes remotos de apresentação.</p>
        </div>
        <button type="button" className="btn-primary" onClick={openCreate}>
          Cadastrar sala
        </button>
      </div>

      {pageError && (
        <div className="alert-error" role="alert">
          {pageError}
        </div>
      )}

      <div className="table-card">
        {loading ? (
          <p className="empty-state">Carregando salas...</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Nome</th>
                <th>Modalidade</th>
                <th>Ações</th>
              </tr>
            </thead>
            <tbody>
              {items.length === 0 ? (
                <tr>
                  <td colSpan={4} className="empty-state">
                    Nenhuma sala cadastrada.
                  </td>
                </tr>
              ) : (
                items.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{item.nome}</td>
                    <td>{MODALIDADE_LABELS[item.modalidade]}</td>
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
          title={editing ? 'Editar sala' : 'Cadastrar sala'}
          error={modalError}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={(e) => void handleSubmit(e)} className="form-stack">
            <div className="field">
              <label htmlFor="sala-nome">Nome</label>
              <input
                id="sala-nome"
                type="text"
                required
                value={nome}
                onChange={(e) => setNome(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="sala-modalidade">Modalidade</label>
              <select
                id="sala-modalidade"
                value={modalidade}
                onChange={(e) => setModalidade(e.target.value as Modalidade)}
              >
                <option value="presencial">Presencial</option>
                <option value="remota">Remota</option>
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
                Salvar sala
              </button>
            </div>
          </form>
        </Modal>
      )}
    </section>
  )
}
