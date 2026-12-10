import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: '.',
  workers: 1,
  timeout: 60_000,
  reporter: 'list',
  outputDir: '/tmp/resultados',
  projects: [
    { name: 'claude', use: { baseURL: 'http://web-claude' } },
    { name: 'gemini', use: { baseURL: 'http://web-gemini' } },
  ],
  use: { locale: 'pt-BR', screenshot: 'only-on-failure' },
})
