import { useState } from 'react'
import { api, type Apresentacao, type Status } from '../api'
import { useDados, useDisciplinas, useSalas, useUsuarios } from '../dados'
import { Campo, Estado, Formulario } from '../ui'

const STATUS: Record<Status, string> = { pendente: 'Pendente', agendada: 'Agendada', concluida: 'Concluída', cancelada: 'Cancelada' }
type Aberto = { tipo: 'cadastro' | 'agenda' | 'cancelar' | 'concluir'; item?: Apresentacao }

const dataHora = (v: string | null) => (v ? `${v.slice(8, 10)}/${v.slice(5, 7)}/${v.slice(0, 4)} ${v.slice(11, 16)}` : '')

export function Apresentacoes({ admin }: { admin: boolean }) {
  const [filtros, setFiltros] = useState<Record<string, string>>({})
  const [aberto, setAberto] = useState<Aberto | null>(null)
  const disciplinas = useDisciplinas()
  const salas = useSalas()
  const usuarios = useUsuarios()
  const query = new URLSearchParams(Object.entries(filtros).filter(([, v]) => v)).toString()
  const lista = useDados<Apresentacao[]>(`/apresentacoes${query ? `?${query}` : ''}`)

  const pessoa = (id: number) => usuarios.data?.find((u) => u.id === id)?.nome ?? `Usuário ${id}`
  const disciplina = (id: number) => disciplinas.data?.find((d) => d.id === id)?.nome ?? `Disciplina ${id}`
  const sala = (id: number | null) => (id ? (salas.data?.find((s) => s.id === id)?.nome ?? `Sala ${id}`) : '')
  const filtrar = (campo: string, valor: string) => setFiltros((f) => ({ ...f, [campo]: valor }))
  const opcoesDe = (...perfis: string[]) =>
    usuarios.data?.filter((u) => perfis.includes(u.perfil)).map((u) => <option key={u.id} value={u.id}>{u.nome}</option>)
  const carregandoOpcoes = !disciplinas.data || !salas.data || !usuarios.data

  return (
    <>
      <div className="titulo">
        <h1>Apresentações</h1>
        {admin && <button disabled={carregandoOpcoes} onClick={() => setAberto({ tipo: 'cadastro' })}>Cadastrar apresentação</button>}
      </div>
      <div className="filtros">
        <Campo rotulo="Situação">
          <select onChange={(e) => filtrar('status', e.target.value)}>
            <option value="">Todas</option>
            {Object.entries(STATUS).map(([v, t]) => <option key={v} value={v}>{t}</option>)}
          </select>
        </Campo>
        <Campo rotulo="Disciplina">
          <select onChange={(e) => filtrar('disciplina_id', e.target.value)}>
            <option value="">Todas</option>
            {disciplinas.data?.map((d) => <option key={d.id} value={d.id}>{d.nome}</option>)}
          </select>
        </Campo>
        <Campo rotulo="Professor">
          <select onChange={(e) => filtrar('professor_id', e.target.value)}><option value="">Todos</option>{opcoesDe('orientador', 'avaliador')}</select>
        </Campo>
        <Campo rotulo="Data"><input type="date" onChange={(e) => filtrar('data', e.target.value)} /></Campo>
      </div>
      <Estado carregando={lista.carregando} erro={lista.erro} vazio={lista.data?.length === 0} textoVazio="Nenhuma apresentação encontrada.">
        <table>
          <thead>
            <tr><th>Título</th><th>Disciplina</th><th>Aluno</th><th>Orientador</th><th>Banca</th><th>Quando e onde</th><th>Situação</th>{admin && <th>Ações</th>}</tr>
          </thead>
          <tbody>
            {lista.data?.map((a) => (
              <tr key={a.id}>
                <td>{a.titulo}</td>
                <td>{disciplina(a.disciplina_id)}</td>
                <td>{pessoa(a.aluno_id)}</td>
                <td>{pessoa(a.orientador_id)}</td>
                <td>{a.avaliadores_ids.map(pessoa).join(', ')}</td>
                <td>{a.inicio ? <>{dataHora(a.inicio)} até {a.fim?.slice(11, 16)}<br />{sala(a.sala_id)}</> : '—'}</td>
                <td><span className={`status ${a.status}`}>{STATUS[a.status]}</span></td>
                {admin && (
                  <td>
                    <div className="botoes">
                      {(a.status === 'pendente' || a.status === 'cancelada') && (
                        <>
                          <button disabled={carregandoOpcoes} onClick={() => setAberto({ tipo: 'agenda', item: a })}>Agendar</button>
                          <button disabled={carregandoOpcoes} className="secundario" onClick={() => setAberto({ tipo: 'cadastro', item: a })}>Editar</button>
                        </>
                      )}
                      {a.status === 'agendada' && (
                        <>
                          <button disabled={carregandoOpcoes} onClick={() => setAberto({ tipo: 'agenda', item: a })}>Remarcar</button>
                          <button className="secundario" onClick={() => setAberto({ tipo: 'concluir', item: a })}>Concluir</button>
                          <button className="perigo" onClick={() => setAberto({ tipo: 'cancelar', item: a })}>Cancelar</button>
                        </>
                      )}
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </Estado>

      {aberto?.tipo === 'cadastro' && (
        <Formulario
          titulo={aberto.item ? 'Editar apresentação' : 'Cadastrar apresentação'}
          acao="Salvar apresentação"
          aoFechar={() => setAberto(null)}
          enviar={(f) => {
            const corpo = {
              titulo: f.get('titulo'),
              aluno_id: Number(f.get('aluno_id')),
              orientador_id: Number(f.get('orientador_id')),
              disciplina_id: Number(f.get('disciplina_id')),
              avaliadores_ids: f.getAll('avaliadores_ids').map(Number),
            }
            return aberto.item ? api(`/apresentacoes/${aberto.item.id}`, 'PUT', corpo) : api('/apresentacoes', 'POST', corpo)
          }}
        >
          <Campo rotulo="Título"><input name="titulo" required maxLength={200} defaultValue={aberto.item?.titulo} /></Campo>
          <Campo rotulo="Disciplina">
            <select name="disciplina_id" required defaultValue={aberto.item?.disciplina_id}>
              {disciplinas.data?.map((d) => <option key={d.id} value={d.id}>{d.nome}</option>)}
            </select>
          </Campo>
          <Campo rotulo="Aluno"><select name="aluno_id" required defaultValue={aberto.item?.aluno_id}>{opcoesDe('aluno')}</select></Campo>
          <Campo rotulo="Orientador"><select name="orientador_id" required defaultValue={aberto.item?.orientador_id}>{opcoesDe('orientador')}</select></Campo>
          <Campo rotulo="Banca (Ctrl para escolher mais de um)">
            <select name="avaliadores_ids" multiple required defaultValue={aberto.item?.avaliadores_ids.map(String)}>
              {opcoesDe('avaliador', 'orientador')}
            </select>
          </Campo>
        </Formulario>
      )}

      {aberto?.tipo === 'agenda' && aberto.item && (
        <Formulario
          titulo={`${aberto.item.status === 'agendada' ? 'Remarcar' : 'Agendar'}: ${aberto.item.titulo}`}
          acao="Salvar horário"
          aoFechar={() => setAberto(null)}
          enviar={(f) => {
            const dia = f.get('dia')
            return api(`/apresentacoes/${aberto.item!.id}/agendamento`, aberto.item!.status === 'agendada' ? 'PUT' : 'POST', {
              inicio: `${dia}T${f.get('inicio')}:00`,
              fim: `${dia}T${f.get('fim')}:00`,
              sala_id: Number(f.get('sala_id')),
            })
          }}
        >
          <Campo rotulo="Data"><input name="dia" type="date" required defaultValue={aberto.item.inicio?.slice(0, 10)} /></Campo>
          <Campo rotulo="Início"><input name="inicio" type="time" required defaultValue={aberto.item.inicio?.slice(11, 16)} /></Campo>
          <Campo rotulo="Fim"><input name="fim" type="time" required defaultValue={aberto.item.fim?.slice(11, 16)} /></Campo>
          <Campo rotulo="Sala">
            <select name="sala_id" required defaultValue={aberto.item.sala_id ?? undefined}>
              {salas.data?.map((s) => <option key={s.id} value={s.id}>{s.nome} ({s.modalidade})</option>)}
            </select>
          </Campo>
        </Formulario>
      )}

      {(aberto?.tipo === 'cancelar' || aberto?.tipo === 'concluir') && aberto.item && (
        <Formulario
          titulo={aberto.tipo === 'cancelar' ? 'Cancelar agendamento' : 'Concluir apresentação'}
          acao={aberto.tipo === 'cancelar' ? 'Confirmar cancelamento' : 'Confirmar conclusão'}
          aoFechar={() => setAberto(null)}
          enviar={() =>
            aberto.tipo === 'cancelar'
              ? api(`/apresentacoes/${aberto.item!.id}/agendamento`, 'DELETE')
              : api(`/apresentacoes/${aberto.item!.id}/concluir`, 'POST')
          }
        >
          <p>
            {aberto.tipo === 'cancelar' ? 'O horário, a sala e os participantes serão liberados para' : 'Será marcada como concluída:'}{' '}
            <strong>{aberto.item.titulo}</strong>.
          </p>
        </Formulario>
      )}
    </>
  )
}
