import { type FormEvent, type ReactNode, useEffect, useRef } from 'react'
import { atualizar, useEnvio } from './dados'

export function Dialogo({ titulo, aoFechar, children }: { titulo: string; aoFechar: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => { if (!ref.current?.open) ref.current?.showModal() }, [])
  return (
    <dialog ref={ref} onClose={aoFechar} aria-label={titulo}>
      <h2>{titulo}</h2>
      {children}
    </dialog>
  )
}

/** Formulário em diálogo: envia, mostra o erro da API e atualiza as listas ao concluir. */
export function Formulario({ titulo, acao, enviar, aoFechar, children }: {
  titulo: string; acao: string; enviar: (dados: FormData) => Promise<unknown>; aoFechar: () => void; children: ReactNode
}) {
  const envio = useEnvio(async (dados: FormData) => {
    await enviar(dados)
    atualizar()
    aoFechar()
  })
  function aoEnviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    void envio.enviar(new FormData(e.currentTarget))
  }
  return (
    <Dialogo titulo={titulo} aoFechar={aoFechar}>
      <form onSubmit={aoEnviar}>
        {children}
        {envio.erro && <p className="erro" role="alert">{envio.erro.message}</p>}
        <div className="acoes">
          <button type="button" className="secundario" onClick={aoFechar}>Voltar</button>
          <button type="submit" disabled={envio.enviando}>{envio.enviando ? 'Salvando…' : acao}</button>
        </div>
      </form>
    </Dialogo>
  )
}

export function Campo({ rotulo, children }: { rotulo: string; children: ReactNode }) {
  return <label className="campo"><span>{rotulo}</span>{children}</label>
}

export function Estado({ carregando, erro, vazio, textoVazio, children }: {
  carregando: boolean; erro: Error | null; vazio: boolean; textoVazio: string; children: ReactNode
}) {
  if (carregando) return <p className="aviso">Carregando…</p>
  if (erro) return <p className="erro" role="alert">{erro.message}</p>
  if (vazio) return <p className="aviso">{textoVazio}</p>
  return <div className="rolagem">{children}</div>
}
