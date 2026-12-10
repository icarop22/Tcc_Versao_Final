export type Perfil = 'admin' | 'aluno' | 'orientador' | 'avaliador'
export type Modalidade = 'presencial' | 'remota'
export type StatusApresentacao = 'pendente' | 'agendada' | 'concluida' | 'cancelada'

export interface Usuario {
  id: number
  nome: string
  email: string | null
  perfil: Perfil
}

export interface Disciplina {
  id: number
  nome: string
}

export interface Sala {
  id: number
  nome: string
  modalidade: Modalidade
}

export interface Apresentacao {
  id: number
  titulo: string
  aluno_id: number
  orientador_id: number
  disciplina_id: number
  avaliadores_ids: number[]
  status: StatusApresentacao
  inicio: string | null
  fim: string | null
  sala_id: number | null
}

export interface LoginResponse {
  access_token: string
  token_type: 'bearer'
  perfil: Perfil
}

export const PERFIL_LABELS: Record<Perfil, string> = {
  admin: 'Administrador',
  aluno: 'Aluno',
  orientador: 'Orientador',
  avaliador: 'Professor avaliador',
}

export const STATUS_LABELS: Record<StatusApresentacao, string> = {
  pendente: 'Pendente',
  agendada: 'Agendada',
  concluida: 'Concluída',
  cancelada: 'Cancelada',
}

export const MODALIDADE_LABELS: Record<Modalidade, string> = {
  presencial: 'Presencial',
  remota: 'Remota',
}
