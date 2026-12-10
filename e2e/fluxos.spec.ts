// Mesmos fluxos, pela interface, nas duas versões.
import { expect, type Page, test } from '@playwright/test'

const sufixo = Date.now().toString().slice(-6)
// Data distinta por execução e por versão, para não colidir com dados anteriores.
const dia = `20${40 + (Number(sufixo) % 50)}-03-${String(1 + (Number(sufixo) % 27)).padStart(2, '0')}`

async function entrar(page: Page, email: string, senha = 'Senha#123') {
  await page.goto('/')
  await page.getByLabel('E-mail').fill(email)
  await page.getByLabel('Senha').fill(senha)
  await page.getByRole('button', { name: 'Entrar' }).click()
  await expect(page.getByRole('heading', { name: 'Apresentações' })).toBeVisible()
}

const salvar = async (page: Page, botao: string) => {
  await page.getByRole('dialog').getByRole('button', { name: botao }).click()
  await expect(page.getByRole('dialog')).toHaveCount(0)
}

async function cadastrarApresentacao(page: Page, titulo: string) {
  await page.getByRole('button', { name: 'Cadastrar apresentação' }).click()
  const d = page.getByRole('dialog')
  await d.getByLabel('Título').fill(titulo)
  await d.getByLabel('Disciplina').selectOption({ label: `Disciplina ${sufixo}` })
  await d.locator('[name=aluno_id]').selectOption({ label: 'Ana Aluna' })
  await d.locator('[name=orientador_id]').selectOption({ label: 'Carla Orientadora' })
  await d.locator('[name=avaliadores_ids]').selectOption({ label: 'Elisa Avaliadora' })
  await salvar(page, 'Salvar apresentação')
}

async function agendar(page: Page, titulo: string) {
  await page.getByRole('row', { name: titulo }).getByRole('button', { name: 'Agendar', exact: true }).click()
  const d = page.getByRole('dialog')
  await d.getByLabel('Data').fill(dia)
  await d.getByLabel('Início').fill('14:00')
  await d.getByLabel('Fim').fill('15:00')
  await d.getByLabel('Sala').selectOption({ label: `Sala ${sufixo} (presencial)` })
  await d.getByRole('button', { name: 'Salvar horário' }).click()
}

test.describe.configure({ mode: 'serial' })

test('senha errada mostra erro', async ({ page }) => {
  await page.goto('/')
  await page.getByLabel('E-mail').fill('admin@teste.com')
  await page.getByLabel('Senha').fill('errada-123')
  await page.getByRole('button', { name: 'Entrar' }).click()
  await expect(page.getByRole('alert')).toBeVisible()
})

test('admin cadastra, agenda, vê conflito, cancela e conclui', async ({ page }) => {
  await entrar(page, 'admin@teste.com', 'Admin#123')
  await page.getByRole('link', { name: 'Disciplinas' }).click()
  await page.getByRole('button', { name: 'Cadastrar disciplina' }).click()
  await page.getByLabel('Nome').fill(`Disciplina ${sufixo}`)
  await salvar(page, 'Salvar disciplina')

  await page.getByRole('link', { name: 'Salas' }).click()
  await page.getByRole('button', { name: 'Cadastrar sala' }).click()
  await page.getByLabel('Nome').fill(`Sala ${sufixo}`)
  await salvar(page, 'Salvar sala')

  await page.getByRole('link', { name: 'Apresentações' }).click()
  await cadastrarApresentacao(page, `Trabalho A ${sufixo}`)
  await cadastrarApresentacao(page, `Trabalho B ${sufixo}`)

  await agendar(page, `Trabalho A ${sufixo}`)
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` })).toContainText('Agendada')
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` }).getByRole('button', { name: 'Remarcar' })).toBeVisible()

  await agendar(page, `Trabalho B ${sufixo}`)
  await expect(page.getByRole('dialog').getByRole('alert')).toBeVisible()
  await page.getByRole('dialog').getByRole('button', { name: 'Voltar' }).click()

  await page.getByRole('row', { name: `Trabalho A ${sufixo}` }).getByRole('button', { name: 'Cancelar' }).click()
  await salvar(page, 'Confirmar cancelamento')
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` })).toContainText('Cancelada')

  await agendar(page, `Trabalho B ${sufixo}`)
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await page.getByRole('row', { name: `Trabalho B ${sufixo}` }).getByRole('button', { name: 'Concluir' }).click()
  await salvar(page, 'Confirmar conclusão')
  await expect(page.getByRole('row', { name: `Trabalho B ${sufixo}` })).toContainText('Concluída')

  await page.getByLabel('Situação').selectOption('concluida')
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` })).toHaveCount(0)
})

test('aluno só consulta as próprias apresentações', async ({ page }) => {
  await entrar(page, 'aluno1@teste.com')
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Salas' })).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Cadastrar apresentação' })).toHaveCount(0)
  await page.getByRole('button', { name: 'Sair' }).click()

  await entrar(page, 'aluno2@teste.com')
  await expect(page.getByRole('row', { name: `Trabalho A ${sufixo}` })).toHaveCount(0)
})

test('fase 2: admin cadastra usuário e edita disciplina', async ({ page }) => {
  await entrar(page, 'admin@teste.com', 'Admin#123')
  await page.getByRole('link', { name: 'Usuários' }).click()
  await page.getByRole('button', { name: 'Cadastrar usuário' }).click()
  const d = page.getByRole('dialog')
  await d.getByLabel('Nome').fill(`Pessoa ${sufixo}`)
  await d.getByLabel('E-mail').fill(`p${sufixo}@teste.com`)
  await d.getByLabel('Senha').fill('Segredo#123')
  await salvar(page, 'Salvar usuário')
  await expect(page.getByRole('row', { name: `Pessoa ${sufixo}` })).toBeVisible()

  await page.getByRole('link', { name: 'Disciplinas' }).click()
  await page.getByRole('row', { name: `Disciplina ${sufixo}` }).getByRole('button', { name: 'Editar' }).click()
  await page.getByLabel('Nome').fill(`Renomeada ${sufixo}`)
  await salvar(page, 'Salvar disciplina')
  await expect(page.getByRole('row', { name: `Renomeada ${sufixo}` })).toBeVisible()
})

test('painel mostra resultados reais e exporta relatórios', async ({ request }) => {
  const dados = await (await request.get('http://painel:8000/api/dados')).json()
  test.skip(!dados.historico.claude.length, 'rode analisar.ps1 antes')
  for (const nome of ['comparativo.pdf', 'claude.csv']) {
    const r = await request.get(`http://painel:8000/relatorio/${nome}`)
    expect(r.status()).toBe(200)
  }
})
