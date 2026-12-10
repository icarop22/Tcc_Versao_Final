import { useEffect, useState } from 'react'
import { api, type Disciplina, type Sala, type Usuario } from './api'

const ouvintes = new Set<() => void>()
/** Recarrega todas as listas abertas, depois de uma gravação. */
export const atualizar = () => ouvintes.forEach((recarregar) => recarregar())

export function useDados<T>(caminho: string) {
  const [estado, setEstado] = useState<{ data?: T; erro: Error | null }>({ erro: null })
  const [vez, setVez] = useState(0)
  useEffect(() => {
    const recarregar = () => setVez((v) => v + 1)
    ouvintes.add(recarregar)
    return () => { ouvintes.delete(recarregar) }
  }, [])
  useEffect(() => {
    let ativo = true
    api<T>(caminho).then(
      (data) => { if (ativo) setEstado({ data, erro: null }) },
      (erro: Error) => { if (ativo) setEstado({ erro }) },
    )
    return () => { ativo = false }
  }, [caminho, vez])
  return { ...estado, carregando: estado.data === undefined && !estado.erro }
}

/** Executa uma ação, guardando o erro devolvido pela API. */
export function useEnvio<A>(acao: (entrada: A) => Promise<unknown>) {
  const [erro, setErro] = useState<Error | null>(null)
  const [enviando, setEnviando] = useState(false)
  async function enviar(entrada: A) {
    setErro(null)
    setEnviando(true)
    try {
      await acao(entrada)
    } catch (e) {
      setErro(e as Error)
    } finally {
      setEnviando(false)
    }
  }
  return { enviar, erro, enviando }
}

export const useDisciplinas = () => useDados<Disciplina[]>('/disciplinas')
export const useSalas = () => useDados<Sala[]>('/salas')
export const useUsuarios = () => useDados<Usuario[]>('/usuarios')
