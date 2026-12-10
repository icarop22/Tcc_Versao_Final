import { test, type Page } from '@playwright/test'
import * as fs from 'node:fs'

// Captura as mesmas telas, com os mesmos dados de demonstração, nas duas versões.
// Não valida nada: se uma tela não puder ser capturada, registra a falha e segue.
const SAIDA = process.env.SAIDA ?? '/saida'
const ADMIN = { email: 'admin@teste.com', senha: 'Admin#123' }
const ALUNO = { email: 'aluno1@teste.com', senha: 'Senha#123' }

async function entrar(page: Page, u: { email: string; senha: string }) {
  await page.goto('/')
  await page.getByLabel('E-mail').fill(u.email)
  await page.getByLabel('Senha').fill(u.senha)
  await page.getByRole('button', { name: 'Entrar' }).click()
  await page.getByRole('link', { name: 'Apresentações' }).waitFor()
}

async function foto(page: Page, pasta: string, nome: string) {
  await page.waitForLoadState('networkidle')
  await page.screenshot({ path: `${pasta}/${nome}.png`, fullPage: true, animations: 'disabled' })
}

const ROTEIRO: { nome: string; passos: (page: Page) => Promise<void> }[] = [
  { nome: '01_login', passos: async (p) => { await p.goto('/') } },
  { nome: '02_login_erro', passos: async (p) => {
      await p.goto('/')
      await p.getByLabel('E-mail').fill(ADMIN.email)
      await p.getByLabel('Senha').fill('senha-incorreta')
      await p.getByRole('button', { name: 'Entrar' }).click()
      await p.getByRole('alert').waitFor()
    } },
  { nome: '03_apresentacoes_admin', passos: async (p) => { await entrar(p, ADMIN) } },
  { nome: '04_apresentacoes_filtro_agendada', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByLabel('Situação').selectOption('agendada')
    } },
  { nome: '05_cadastrar_apresentacao', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('button', { name: 'Cadastrar apresentação' }).click()
      await p.getByRole('button', { name: 'Salvar apresentação' }).waitFor()
    } },
  { nome: '06_agendar_apresentacao', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('button', { name: 'Agendar' }).first().click()
      await p.getByRole('button', { name: 'Salvar horário' }).waitFor()
    } },
  { nome: '07_disciplinas', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('link', { name: 'Disciplinas' }).click()
      await p.getByRole('heading', { name: 'Disciplinas' }).waitFor()
    } },
  { nome: '08_salas', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('link', { name: 'Salas' }).click()
      await p.getByRole('heading', { name: 'Salas' }).waitFor()
    } },
  { nome: '09_usuarios', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('link', { name: 'Usuários' }).click()
      await p.getByRole('heading', { name: 'Usuários' }).waitFor()
    } },
  { nome: '10_usuarios_cadastrar', passos: async (p) => {
      await entrar(p, ADMIN)
      await p.getByRole('link', { name: 'Usuários' }).click()
      await p.getByRole('button', { name: 'Cadastrar usuário' }).click()
      await p.getByRole('button', { name: 'Salvar usuário' }).waitFor()
    } },
  { nome: '11_apresentacoes_aluno', passos: async (p) => { await entrar(p, ALUNO) } },
]

test('capturar telas', async ({ browser }, info) => {
  const projeto = info.project.name
  const pasta = `${SAIDA}/telas_${projeto}`
  fs.mkdirSync(pasta, { recursive: true })
  const falhas: string[] = []
  for (const etapa of ROTEIRO) {
    const ctx = await browser.newContext({
      baseURL: info.project.use.baseURL,
      locale: 'pt-BR',
      timezoneId: 'America/Sao_Paulo',
      viewport: { width: 1366, height: 768 },
      reducedMotion: 'reduce',
    })
    const page = await ctx.newPage()
    try {
      await etapa.passos(page)
      await foto(page, pasta, etapa.nome)
    } catch (erro) {
      falhas.push(`${etapa.nome}: ${String(erro).split('\n')[0]}`)
      await page.screenshot({ path: `${pasta}/FALHA_${etapa.nome}.png`, fullPage: true }).catch(() => {})
    }
    await ctx.close()
  }
  fs.writeFileSync(`${pasta}/_resumo.txt`,
    `Capturas de ${projeto}: ${ROTEIRO.length - falhas.length}/${ROTEIRO.length}\n${falhas.join('\n')}\n`)
})
