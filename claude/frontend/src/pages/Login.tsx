import type { FormEvent } from 'react'
import { api } from '../api'
import { useEnvio } from '../dados'
import { Campo } from '../ui'

export function Login({ versao, aoEntrar }: { versao: string; aoEntrar: (token: string) => void }) {
  const login = useEnvio(async (corpo: { email: string; senha: string }) => {
    const resposta = await api<{ access_token: string }>('/auth/login', 'POST', corpo)
    aoEntrar(resposta.access_token)
  })
  function aoEnviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    void login.enviar({ email: String(f.get('email')), senha: String(f.get('senha')) })
  }
  return (
    <main className="login">
      <form onSubmit={aoEnviar}>
        <h1>Agenda de TCC</h1>
        <p className="etiqueta">Versão {versao}</p>
        <Campo rotulo="E-mail"><input name="email" type="email" required autoComplete="username" autoFocus /></Campo>
        <Campo rotulo="Senha"><input name="senha" type="password" required autoComplete="current-password" /></Campo>
        {login.erro && <p className="erro" role="alert">{login.erro.message}</p>}
        <button type="submit" disabled={login.enviando}>Entrar</button>
      </form>
    </main>
  )
}
