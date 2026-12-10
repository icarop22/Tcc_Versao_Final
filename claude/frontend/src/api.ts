export type Perfil = 'admin' | 'aluno' | 'orientador' | 'avaliador'
export type Status = 'pendente' | 'agendada' | 'concluida' | 'cancelada'
export interface Usuario { id: number; nome: string; email: string | null; perfil: Perfil }
export interface Disciplina { id: number; nome: string }
export interface Sala { id: number; nome: string; modalidade: 'presencial' | 'remota' }
export interface Apresentacao {
  id: number; titulo: string; aluno_id: number; orientador_id: number; disciplina_id: number
  avaliadores_ids: number[]; status: Status; inicio: string | null; fim: string | null; sala_id: number | null
}

const CHAVE = 'tcc.token'
export const sessao = {
  token: () => sessionStorage.getItem(CHAVE),
  guardar: (t: string) => sessionStorage.setItem(CHAVE, t),
  limpar: () => sessionStorage.removeItem(CHAVE),
}

function mensagemDe(status: number, detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail))
    return detail.map((e) => `${e.loc?.slice(-1)[0] ?? 'campo'}: ${String(e.msg).replace('Value error, ', '')}`).join('; ')
  return `Não foi possível concluir a operação (erro ${status}). Tente novamente.`
}

export async function api<T>(caminho: string, metodo = 'GET', corpo?: unknown): Promise<T> {
  const headers: Record<string, string> = {}
  const token = sessao.token()
  if (token) headers.Authorization = `Bearer ${token}`
  if (corpo !== undefined) headers['Content-Type'] = 'application/json'
  const r = await fetch(`/api${caminho}`, { method: metodo, headers, body: corpo === undefined ? undefined : JSON.stringify(corpo) })
  if (r.status === 204) return undefined as T
  const dados = await r.json().catch(() => null)
  if (!r.ok) {
    if (r.status === 401 && caminho !== '/auth/login') {
      sessao.limpar()
      window.location.assign('/')
    }
    throw new Error(mensagemDe(r.status, dados?.detail))
  }
  return dados as T
}
