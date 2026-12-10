import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { apiRequest, getStoredToken, setStoredToken } from '../services/http'
import type { LoginResponse, Usuario } from '../types'

interface AuthContextValue {
  user: Usuario | null
  versionLabel: string
  loading: boolean
  login: (email: string, senha: string) => Promise<void>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: Readonly<{ children: ReactNode }>) {
  const [user, setUser] = useState<Usuario | null>(null)
  const [versionLabel, setVersionLabel] = useState<string>('Gemini')
  const [loading, setLoading] = useState<boolean>(true)

  useEffect(() => {
    let active = true
    async function bootstrap() {
      try {
        const cfgResp = await fetch('/config.json')
        if (cfgResp.ok && active) {
          const cfg = (await cfgResp.json()) as { versao?: string }
          if (cfg.versao) {
            setVersionLabel(cfg.versao)
          }
        }
      } catch {
        // Mantém rótulo padrão caso /config.json não responda fora do Nginx.
      }

      const token = getStoredToken()
      if (!token) {
        if (active) setLoading(false)
        return
      }

      try {
        const me = await apiRequest<Usuario>('/auth/me', { token })
        if (active) setUser(me)
      } catch {
        setStoredToken(null)
        if (active) setUser(null)
      } finally {
        if (active) setLoading(false)
      }
    }
    void bootstrap()
    return () => {
      active = false
    }
  }, [])

  const login = useCallback(async (email: string, senha: string) => {
    const res = await apiRequest<LoginResponse>('/auth/login', {
      method: 'POST',
      body: { email, senha },
      token: null,
    })
    setStoredToken(res.access_token)
    const me = await apiRequest<Usuario>('/auth/me', { token: res.access_token })
    setUser(me)
  }, [])

  const logout = useCallback(async () => {
    try {
      await apiRequest<void>('/auth/logout', { method: 'POST' })
    } catch {
      // Sessão pode já estar expirada.
    } finally {
      setStoredToken(null)
      setUser(null)
    }
  }, [])

  const value = useMemo(
    () => ({ user, versionLabel, loading, login, logout }),
    [user, versionLabel, loading, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuth deve ser utilizado dentro de AuthProvider')
  }
  return ctx
}
