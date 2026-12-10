import { defineConfig } from '@playwright/test'

// Mesma configuração para as duas versões: só muda o endereço de cada uma.
// Locale, fuso e tamanho da janela são definidos no próprio roteiro (capturas.spec.ts).
export default defineConfig({
  testDir: '.',
  workers: 1,
  timeout: 120_000,
  reporter: 'list',
  outputDir: '/tmp/resultados-capturas',
  projects: [
    { name: 'claude', use: { baseURL: 'http://web-claude' } },
    { name: 'gemini', use: { baseURL: 'http://web-gemini' } },
  ],
})
