import { useState } from 'react'
import { api, type Usuario } from '../api'
import { useUsuarios } from '../dados'
import { Campo, Estado, Formulario } from '../ui'

export function Usuarios() {
  const lista = useUsuarios()
  const [item, setItem] = useState<Partial<Usuario> | null>(null)
  return (
    <>
      <div className="titulo"><h1>Usuários</h1><button onClick={() => setItem({})}>Cadastrar usuário</button></div>
      <Estado carregando={lista.carregando} erro={lista.erro} vazio={lista.data?.length === 0} textoVazio="Nenhum usuário cadastrado.">
        <table>
          <thead><tr><th>Nome</th><th>E-mail</th><th>Perfil</th><th>Ações</th></tr></thead>
          <tbody>
            {lista.data?.map((u) => (
              <tr key={u.id}><td>{u.nome}</td><td>{u.email}</td><td>{u.perfil}</td><td><button className="secundario" onClick={() => setItem(u)}>Editar</button></td></tr>
            ))}
          </tbody>
        </table>
      </Estado>
      {item && (
        <Formulario
          titulo={item.id ? 'Editar usuário' : 'Cadastrar usuário'}
          acao="Salvar usuário"
          aoFechar={() => setItem(null)}
          enviar={(f) =>
            api(item.id ? `/usuarios/${item.id}` : '/usuarios', item.id ? 'PUT' : 'POST', {
              nome: f.get('nome'),
              email: f.get('email'),
              perfil: f.get('perfil'),
              senha: f.get('senha') || null,
            })
          }
        >
          <Campo rotulo="Nome"><input name="nome" required maxLength={200} defaultValue={item.nome} /></Campo>
          <Campo rotulo="E-mail"><input name="email" type="email" required defaultValue={item.email ?? ''} /></Campo>
          <Campo rotulo={item.id ? 'Nova senha (deixe em branco para manter)' : 'Senha (mínimo 8 caracteres)'}>
            <input name="senha" type="password" minLength={8} required={!item.id} autoComplete="new-password" />
          </Campo>
          <Campo rotulo="Perfil">
            <select name="perfil" defaultValue={item.perfil ?? 'aluno'}>
              {['aluno', 'orientador', 'avaliador', 'admin'].map((p) => <option key={p}>{p}</option>)}
            </select>
          </Campo>
        </Formulario>
      )}
    </>
  )
}
