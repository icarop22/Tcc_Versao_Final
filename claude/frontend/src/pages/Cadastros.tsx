import { useState } from 'react'
import { api, type Disciplina, type Sala } from '../api'
import { useDisciplinas, useSalas } from '../dados'
import { Campo, Estado, Formulario } from '../ui'

export function Disciplinas() {
  const lista = useDisciplinas()
  const [item, setItem] = useState<Partial<Disciplina> | null>(null)
  return (
    <>
      <div className="titulo"><h1>Disciplinas</h1><button onClick={() => setItem({})}>Cadastrar disciplina</button></div>
      <Estado carregando={lista.carregando} erro={lista.erro} vazio={lista.data?.length === 0} textoVazio="Nenhuma disciplina cadastrada.">
        <table>
          <thead><tr><th>Nome</th><th>Ações</th></tr></thead>
          <tbody>
            {lista.data?.map((d) => (
              <tr key={d.id}><td>{d.nome}</td><td><button className="secundario" onClick={() => setItem(d)}>Editar</button></td></tr>
            ))}
          </tbody>
        </table>
      </Estado>
      {item && (
        <Formulario
          titulo={item.id ? 'Editar disciplina' : 'Cadastrar disciplina'}
          acao="Salvar disciplina"
          aoFechar={() => setItem(null)}
          enviar={(f) => api(item.id ? `/disciplinas/${item.id}` : '/disciplinas', item.id ? 'PUT' : 'POST', { nome: f.get('nome') })}
        >
          <Campo rotulo="Nome"><input name="nome" required maxLength={200} defaultValue={item.nome} /></Campo>
        </Formulario>
      )}
    </>
  )
}

export function Salas() {
  const lista = useSalas()
  const [item, setItem] = useState<Partial<Sala> | null>(null)
  return (
    <>
      <div className="titulo"><h1>Salas</h1><button onClick={() => setItem({})}>Cadastrar sala</button></div>
      <Estado carregando={lista.carregando} erro={lista.erro} vazio={lista.data?.length === 0} textoVazio="Nenhuma sala cadastrada.">
        <table>
          <thead><tr><th>Nome</th><th>Modalidade</th><th>Ações</th></tr></thead>
          <tbody>
            {lista.data?.map((s) => (
              <tr key={s.id}><td>{s.nome}</td><td>{s.modalidade}</td><td><button className="secundario" onClick={() => setItem(s)}>Editar</button></td></tr>
            ))}
          </tbody>
        </table>
      </Estado>
      {item && (
        <Formulario
          titulo={item.id ? 'Editar sala' : 'Cadastrar sala'}
          acao="Salvar sala"
          aoFechar={() => setItem(null)}
          enviar={(f) =>
            api(item.id ? `/salas/${item.id}` : '/salas', item.id ? 'PUT' : 'POST', { nome: f.get('nome'), modalidade: f.get('modalidade') })
          }
        >
          <Campo rotulo="Nome"><input name="nome" required maxLength={200} defaultValue={item.nome} /></Campo>
          <Campo rotulo="Modalidade">
            <select name="modalidade" defaultValue={item.modalidade ?? 'presencial'}>
              <option value="presencial">presencial</option>
              <option value="remota">remota</option>
            </select>
          </Campo>
        </Formulario>
      )}
    </>
  )
}
