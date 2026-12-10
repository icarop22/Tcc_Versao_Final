import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  ConfirmActionModal,
  PresentationFormModal,
  ScheduleModal,
} from '../components/PresentationModals'
import { useAuth } from '../context/AuthContext'
import { ApiError, apiRequest } from '../services/http'
import {
  STATUS_LABELS,
  type Apresentacao,
  type Disciplina,
  type Sala,
  type StatusApresentacao,
  type Usuario,
} from '../types'

type ActiveDialog =
  | { kind: 'create' }
  | { kind: 'edit'; item: Apresentacao }
  | { kind: 'schedule'; item: Apresentacao }
  | { kind: 'cancelar'; item: Apresentacao }
  | { kind: 'concluir'; item: Apresentacao }
  | null

function formatSchedule(item: Apresentacao, salasById: Map<number, Sala>): string {
  if (!item.inicio || !item.fim) {
    return 'Não agendada'
  }
  const dia = item.inicio.slice(0, 10).split('-').reverse().join('/')
  const horaIni = item.inicio.slice(11, 16)
  const horaFim = item.fim.slice(11, 16)
  const sala = item.sala_id ? salasById.get(item.sala_id) : undefined
  const salaTexto = sala ? `${sala.nome} (${sala.modalidade})` : `Sala #${item.sala_id}`
  return `${dia} · ${horaIni}–${horaFim} · ${salaTexto}`
}

export function PresentationsPage() {
  const { user } = useAuth()
  const isAdmin = user?.perfil === 'admin'

  const [apresentacoes, setApresentacoes] = useState<Apresentacao[]>([])
  const [disciplinas, setDisciplinas] = useState<Disciplina[]>([])
  const [salas, setSalas] = useState<Sala[]>([])
  const [usuarios, setUsuarios] = useState<Usuario[]>([])
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState<string | null>(null)
  const [dialog, setDialog] = useState<ActiveDialog>(null)

  const [statusFilter, setStatusFilter] = useState<string>('')
  const [disciplinaFilter, setDisciplinaFilter] = useState<string>('')
  const [professorFilter, setProfessorFilter] = useState<string>('')
  const [dataFilter, setDataFilter] = useState<string>('')

  const loadReferenceData = useCallback(async () => {
    const [discList, salaList, userList] = await Promise.all([
      apiRequest<Disciplina[]>('/disciplinas'),
      apiRequest<Sala[]>('/salas'),
      apiRequest<Usuario[]>('/usuarios'),
    ])
    setDisciplinas(discList)
    setSalas(salaList)
    setUsuarios(userList)
  }, [])

  const loadPresentations = useCallback(async () => {
    const params = new URLSearchParams()
    if (statusFilter) params.set('status', statusFilter)
    if (disciplinaFilter) params.set('disciplina_id', disciplinaFilter)
    if (professorFilter) params.set('professor_id', professorFilter)
    if (dataFilter) params.set('data', dataFilter)

    const qs = params.toString()
    const path = qs ? `/apresentacoes?${qs}` : '/apresentacoes'
    const list = await apiRequest<Apresentacao[]>(path)
    setApresentacoes(list)
  }, [statusFilter, disciplinaFilter, professorFilter, dataFilter])

  const loadAll = useCallback(async () => {
    setLoading(true)
    setPageError(null)
    try {
      await Promise.all([loadReferenceData(), loadPresentations()])
    } catch (err) {
      setPageError(err instanceof ApiError ? err.message : 'Erro ao carregar apresentações.')
    } finally {
      setLoading(false)
    }
  }, [loadReferenceData, loadPresentations])

  useEffect(() => {
    void loadAll()
  }, [loadAll])

  const disciplinasById = useMemo(
    () => new Map(disciplinas.map((d) => [d.id, d.nome])),
    [disciplinas],
  )
  const salasById = useMemo(() => new Map(salas.map((s) => [s.id, s])), [salas])
  const usuariosById = useMemo(
    () => new Map(usuarios.map((u) => [u.id, u.nome])),
    [usuarios],
  )
  const professores = useMemo(
    () => usuarios.filter((u) => u.perfil === 'orientador' || u.perfil === 'avaliador'),
    [usuarios],
  )

  return (
    <section className="content-section">
      <div className="section-header">
        <div>
          <h1>Apresentações</h1>
          <p className="subtitle">Acompanhe bancas, horários e prevenção de conflitos de agendamento.</p>
        </div>
        {isAdmin && (
          <button
            type="button"
            className="btn-primary"
            onClick={() => setDialog({ kind: 'create' })}
          >
            Cadastrar apresentação
          </button>
        )}
      </div>

      <div className="filters-bar">
        <div className="field">
          <label htmlFor="filtro-status">Situação</label>
          <select
            id="filtro-status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">Todas</option>
            {(Object.keys(STATUS_LABELS) as StatusApresentacao[]).map((st) => (
              <option key={st} value={st}>
                {STATUS_LABELS[st]}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="filtro-disciplina">Disciplina</label>
          <select
            id="filtro-disciplina"
            value={disciplinaFilter}
            onChange={(e) => setDisciplinaFilter(e.target.value)}
          >
            <option value="">Todas</option>
            {disciplinas.map((d) => (
              <option key={d.id} value={d.id}>
                {d.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="filtro-professor">Professor</label>
          <select
            id="filtro-professor"
            value={professorFilter}
            onChange={(e) => setProfessorFilter(e.target.value)}
          >
            <option value="">Todos</option>
            {professores.map((p) => (
              <option key={p.id} value={p.id}>
                {p.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="filtro-data">Data</label>
          <input
            id="filtro-data"
            type="date"
            value={dataFilter}
            onChange={(e) => setDataFilter(e.target.value)}
          />
        </div>
      </div>

      {pageError && (
        <div className="alert-error" role="alert">
          {pageError}
        </div>
      )}

      <div className="table-card">
        {loading ? (
          <p className="empty-state">Carregando apresentações...</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Título</th>
                <th>Disciplina</th>
                <th>Aluno</th>
                <th>Orientador</th>
                <th>Banca</th>
                <th>Agendamento</th>
                <th>Situação</th>
                {isAdmin && <th>Ações</th>}
              </tr>
            </thead>
            <tbody>
              {apresentacoes.length === 0 ? (
                <tr>
                  <td colSpan={isAdmin ? 8 : 7} className="empty-state">
                    Nenhuma apresentação encontrada.
                  </td>
                </tr>
              ) : (
                apresentacoes.map((item) => {
                  const canSchedule = item.status === 'pendente' || item.status === 'cancelada'
                  const isScheduled = item.status === 'agendada'
                  const bancaNames = item.avaliadores_ids
                    .map((id) => usuariosById.get(id) ?? `#${id}`)
                    .join(', ')

                  return (
                    <tr key={item.id}>
                      <td>
                        <strong>{item.titulo}</strong>
                      </td>
                      <td>{disciplinasById.get(item.disciplina_id) ?? `#${item.disciplina_id}`}</td>
                      <td>{usuariosById.get(item.aluno_id) ?? `#${item.aluno_id}`}</td>
                      <td>{usuariosById.get(item.orientador_id) ?? `#${item.orientador_id}`}</td>
                      <td>{bancaNames}</td>
                      <td>{formatSchedule(item, salasById)}</td>
                      <td>
                        <span className={`status-pill status-${item.status}`}>
                          {STATUS_LABELS[item.status]}
                        </span>
                      </td>
                      {isAdmin && (
                        <td className="actions-cell">
                          {canSchedule && (
                            <>
                              <button
                                type="button"
                                className="btn-primary btn-sm"
                                onClick={() => setDialog({ kind: 'schedule', item })}
                              >
                                Agendar
                              </button>
                              <button
                                type="button"
                                className="btn-secondary btn-sm"
                                onClick={() => setDialog({ kind: 'edit', item })}
                              >
                                Editar
                              </button>
                            </>
                          )}
                          {isScheduled && (
                            <>
                              <button
                                type="button"
                                className="btn-secondary btn-sm"
                                onClick={() => setDialog({ kind: 'schedule', item })}
                              >
                                Remarcar
                              </button>
                              <button
                                type="button"
                                className="btn-secondary btn-sm"
                                onClick={() => setDialog({ kind: 'concluir', item })}
                              >
                                Concluir
                              </button>
                              <button
                                type="button"
                                className="btn-danger btn-sm"
                                onClick={() => setDialog({ kind: 'cancelar', item })}
                              >
                                Cancelar
                              </button>
                            </>
                          )}
                        </td>
                      )}
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        )}
      </div>

      {(dialog?.kind === 'create' || dialog?.kind === 'edit') && (
        <PresentationFormModal
          editing={dialog.kind === 'edit' ? dialog.item : null}
          disciplinas={disciplinas}
          usuarios={usuarios}
          onClose={() => setDialog(null)}
          onSaved={loadAll}
        />
      )}

      {dialog?.kind === 'schedule' && (
        <ScheduleModal
          presentation={dialog.item}
          salas={salas}
          onClose={() => setDialog(null)}
          onSaved={loadAll}
        />
      )}

      {(dialog?.kind === 'cancelar' || dialog?.kind === 'concluir') && (
        <ConfirmActionModal
          mode={dialog.kind}
          presentation={dialog.item}
          onClose={() => setDialog(null)}
          onSaved={loadAll}
        />
      )}
    </section>
  )
}
