import { useState, type ChangeEvent, type FormEvent } from 'react'
import { Modal } from './Modal'
import { ApiError, apiRequest } from '../services/http'
import type { Apresentacao, Disciplina, Sala, Usuario } from '../types'

interface PresentationFormModalProps {
  editing: Apresentacao | null
  disciplinas: Disciplina[]
  usuarios: Usuario[]
  onClose: () => void
  onSaved: () => Promise<void>
}

export function PresentationFormModal({
  editing,
  disciplinas,
  usuarios,
  onClose,
  onSaved,
}: Readonly<PresentationFormModalProps>) {
  const alunos = usuarios.filter((u) => u.perfil === 'aluno')
  const orientadores = usuarios.filter((u) => u.perfil === 'orientador')

  const [titulo, setTitulo] = useState(editing?.titulo ?? '')
  const [disciplinaId, setDisciplinaId] = useState(
    String(editing?.disciplina_id ?? disciplinas[0]?.id ?? ''),
  )
  const [alunoId, setAlunoId] = useState(
    String(editing?.aluno_id ?? alunos[0]?.id ?? ''),
  )
  const [orientadorId, setOrientadorId] = useState(
    String(editing?.orientador_id ?? orientadores[0]?.id ?? ''),
  )
  const [avaliadoresIds, setAvaliadoresIds] = useState<string[]>(
    editing ? editing.avaliadores_ids.map(String) : [],
  )
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const avaliadoresDisponiveis = usuarios.filter(
    (u) =>
      (u.perfil === 'avaliador' || u.perfil === 'orientador') &&
      String(u.id) !== orientadorId,
  )

  function handleAvaliadoresChange(event: ChangeEvent<HTMLSelectElement>) {
    const selected = Array.from(event.target.selectedOptions, (opt) => opt.value)
    setAvaliadoresIds(selected)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setSaving(true)
    const body = {
      titulo,
      disciplina_id: Number(disciplinaId),
      aluno_id: Number(alunoId),
      orientador_id: Number(orientadorId),
      avaliadores_ids: avaliadoresIds.map(Number),
    }

    try {
      if (editing) {
        await apiRequest<Apresentacao>(`/apresentacoes/${editing.id}`, {
          method: 'PUT',
          body,
        })
      } else {
        await apiRequest<Apresentacao>('/apresentacoes', {
          method: 'POST',
          body,
        })
      }
      onClose()
      await onSaved()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Erro ao salvar apresentação.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      title={editing ? 'Editar apresentação' : 'Cadastrar apresentação'}
      error={error}
      onClose={onClose}
    >
      <form onSubmit={(e) => void handleSubmit(e)} className="form-stack">
        <div className="field">
          <label htmlFor="apres-titulo">Título</label>
          <input
            id="apres-titulo"
            type="text"
            required
            value={titulo}
            onChange={(e) => setTitulo(e.target.value)}
          />
        </div>

        <div className="field">
          <label htmlFor="apres-disciplina">Disciplina</label>
          <select
            id="apres-disciplina"
            required
            value={disciplinaId}
            onChange={(e) => setDisciplinaId(e.target.value)}
          >
            <option value="" disabled>
              Selecione...
            </option>
            {disciplinas.map((d) => (
              <option key={d.id} value={d.id}>
                {d.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="apres-aluno">Aluno</label>
          <select
            id="apres-aluno"
            name="aluno_id"
            required
            value={alunoId}
            onChange={(e) => setAlunoId(e.target.value)}
          >
            <option value="" disabled>
              Selecione...
            </option>
            {alunos.map((u) => (
              <option key={u.id} value={u.id}>
                {u.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="apres-orientador">Orientador</label>
          <select
            id="apres-orientador"
            name="orientador_id"
            required
            value={orientadorId}
            onChange={(e) => {
              const nextId = e.target.value
              setOrientadorId(nextId)
              setAvaliadoresIds((prev) => prev.filter((id) => id !== nextId))
            }}
          >
            <option value="" disabled>
              Selecione...
            </option>
            {orientadores.map((u) => (
              <option key={u.id} value={u.id}>
                {u.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="apres-avaliadores">Avaliadores da banca</label>
          <select
            id="apres-avaliadores"
            name="avaliadores_ids"
            multiple
            required
            size={Math.min(Math.max(avaliadoresDisponiveis.length, 3), 6)}
            value={avaliadoresIds}
            onChange={handleAvaliadoresChange}
          >
            {avaliadoresDisponiveis.map((u) => (
              <option key={u.id} value={u.id}>
                {u.nome}
              </option>
            ))}
          </select>
        </div>

        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Voltar
          </button>
          <button type="submit" className="btn-primary" disabled={saving}>
            Salvar apresentação
          </button>
        </div>
      </form>
    </Modal>
  )
}

interface ScheduleModalProps {
  presentation: Apresentacao
  salas: Sala[]
  onClose: () => void
  onSaved: () => Promise<void>
}

function normalizeTime(value: string): string {
  return value.length === 5 ? `${value}:00` : value
}

export function ScheduleModal({
  presentation,
  salas,
  onClose,
  onSaved,
}: Readonly<ScheduleModalProps>) {
  const isReschedule = presentation.status === 'agendada'
  const [data, setData] = useState(presentation.inicio ? presentation.inicio.slice(0, 10) : '')
  const [inicio, setInicio] = useState(presentation.inicio ? presentation.inicio.slice(11, 16) : '')
  const [fim, setFim] = useState(presentation.fim ? presentation.fim.slice(11, 16) : '')
  const [salaId, setSalaId] = useState(String(presentation.sala_id ?? salas[0]?.id ?? ''))
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setSaving(true)
    const body = {
      inicio: `${data}T${normalizeTime(inicio)}`,
      fim: `${data}T${normalizeTime(fim)}`,
      sala_id: Number(salaId),
    }

    try {
      await apiRequest<Apresentacao>(`/apresentacoes/${presentation.id}/agendamento`, {
        method: isReschedule ? 'PUT' : 'POST',
        body,
      })
      onClose()
      await onSaved()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Erro ao salvar horário.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      title={isReschedule ? 'Remarcar apresentação' : 'Agendar apresentação'}
      error={error}
      onClose={onClose}
    >
      <form onSubmit={(e) => void handleSubmit(e)} className="form-stack">
        <p className="modal-context">
          <strong>{presentation.titulo}</strong>
        </p>

        <div className="field">
          <label htmlFor="sched-data">Data</label>
          <input
            id="sched-data"
            type="date"
            required
            value={data}
            onChange={(e) => setData(e.target.value)}
          />
        </div>

        <div className="field-row">
          <div className="field">
            <label htmlFor="sched-inicio">Início</label>
            <input
              id="sched-inicio"
              type="time"
              required
              value={inicio}
              onChange={(e) => setInicio(e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="sched-fim">Fim</label>
            <input
              id="sched-fim"
              type="time"
              required
              value={fim}
              onChange={(e) => setFim(e.target.value)}
            />
          </div>
        </div>

        <div className="field">
          <label htmlFor="sched-sala">Sala</label>
          <select
            id="sched-sala"
            required
            value={salaId}
            onChange={(e) => setSalaId(e.target.value)}
          >
            <option value="" disabled>
              Selecione...
            </option>
            {salas.map((s) => (
              <option key={s.id} value={s.id}>
                {`${s.nome} (${s.modalidade})`}
              </option>
            ))}
          </select>
        </div>

        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Voltar
          </button>
          <button type="submit" className="btn-primary" disabled={saving}>
            Salvar horário
          </button>
        </div>
      </form>
    </Modal>
  )
}

interface ConfirmActionModalProps {
  mode: 'cancelar' | 'concluir'
  presentation: Apresentacao
  onClose: () => void
  onSaved: () => Promise<void>
}

export function ConfirmActionModal({
  mode,
  presentation,
  onClose,
  onSaved,
}: Readonly<ConfirmActionModalProps>) {
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  const isCancel = mode === 'cancelar'
  const title = isCancel ? 'Cancelar agendamento' : 'Concluir apresentação'
  const confirmLabel = isCancel ? 'Confirmar cancelamento' : 'Confirmar conclusão'
  const description = isCancel
    ? `Confirma o cancelamento do agendamento de "${presentation.titulo}"? Os horários e a sala serão liberados.`
    : `Confirma a conclusão da apresentação "${presentation.titulo}"?`

  async function handleConfirm() {
    setError(null)
    setSubmitting(true)
    try {
      if (isCancel) {
        await apiRequest<Apresentacao>(`/apresentacoes/${presentation.id}/agendamento`, {
          method: 'DELETE',
        })
      } else {
        await apiRequest<Apresentacao>(`/apresentacoes/${presentation.id}/concluir`, {
          method: 'POST',
        })
      }
      onClose()
      await onSaved()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Erro ao atualizar apresentação.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title={title} error={error} onClose={onClose}>
      <p className="modal-context">{description}</p>
      <div className="modal-actions">
        <button type="button" className="btn-secondary" onClick={onClose}>
          Voltar
        </button>
        <button
          type="button"
          className={isCancel ? 'btn-danger' : 'btn-primary'}
          disabled={submitting}
          onClick={() => void handleConfirm()}
        >
          {confirmLabel}
        </button>
      </div>
    </Modal>
  )
}
