# Código de referência — frontend

## src/shared/api/http.ts
```ts
import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import { tokenStore } from '@/features/auth/context/tokenStore';

export const http = axios.create({ baseURL: import.meta.env.VITE_API_URL ?? '/api/v1' });

http.interceptors.request.use((config) => {
  const token = tokenStore.getAccess();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing: Promise<string> | null = null;

http.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const original = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    const isAuthRoute = original?.url?.includes('/auth/');
    if (error.response?.status !== 401 || original._retry || isAuthRoute) {
      return Promise.reject(error);
    }
    original._retry = true;
    try {
      refreshing ??= refreshTokens().finally(() => { refreshing = null; });
      const newAccess = await refreshing;
      original.headers.Authorization = `Bearer ${newAccess}`;
      return http(original);
    } catch (e) {
      tokenStore.clear();
      window.location.assign('/login');
      return Promise.reject(e);
    }
  },
);

async function refreshTokens(): Promise<string> {
  const refreshToken = tokenStore.getRefresh();
  const { data } = await axios.post(`${http.defaults.baseURL}/auth/refresh`, { refreshToken });
  tokenStore.set(data.accessToken, data.refreshToken);
  return data.accessToken;
}
```

## src/features/auth/context/tokenStore.ts
```ts
let access: string | null = null;
const KEY = 'rt';
export const tokenStore = {
  getAccess: () => access,
  getRefresh: () => localStorage.getItem(KEY),
  set(a: string, r: string) { access = a; localStorage.setItem(KEY, r); },
  clear() { access = null; localStorage.removeItem(KEY); },
};
```

## src/shared/auth/permissions.ts
```ts
export type Role = 'ADMIN' | 'GESTOR' | 'USUARIO';
export type Permission = 'usuarios:listar' | 'pedidos:criar' | 'pedidos:aprovar';

// Espelho da matriz perfil × permissão (docs/01-requisitos.md)
const MATRIX: Record<Role, Permission[]> = {
  ADMIN: ['usuarios:listar', 'pedidos:criar', 'pedidos:aprovar'],
  GESTOR: ['pedidos:criar', 'pedidos:aprovar'],
  USUARIO: ['pedidos:criar'],
};

export const can = (role: Role | undefined, p: Permission) =>
  !!role && MATRIX[role].includes(p);
```

## src/shared/routes/ProtectedRoute.tsx
```tsx
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '@/features/auth/hooks/useAuth';
import type { Role } from '@/shared/auth/permissions';

export function ProtectedRoute({ allowedRoles }: { allowedRoles?: Role[] }) {
  const { user, isLoading } = useAuth();
  const location = useLocation();
  if (isLoading) return <p>Carregando…</p>;
  if (!user) return <Navigate to="/login" replace state={{ from: location }} />;
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to="/403" replace />;
  return <Outlet />;
}
```

## src/app/router.tsx
```tsx
import { createBrowserRouter } from 'react-router-dom';

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  {
    element: <ProtectedRoute />,                       // qualquer usuário autenticado
    children: [{
      element: <AppLayout />,
      children: [
        { index: true, element: <DashboardPage /> },
        { path: 'pedidos', element: <PedidosPage /> },
        {
          element: <ProtectedRoute allowedRoles={['ADMIN']} />,
          children: [{ path: 'usuarios', element: <UsersPage /> }],
        },
      ],
    }],
  },
  { path: '/403', element: <ForbiddenPage /> },
  { path: '*', element: <NotFoundPage /> },
]);
```

## Hook de dados (TanStack Query)
```ts
export function useUsers(page: number) {
  return useQuery({
    queryKey: ['users', page],
    queryFn: () => usersService.list({ page, limit: 10 }),
    placeholderData: keepPreviousData,
  });
}
```

## vite.config.ts (proxy em desenvolvimento)
```ts
export default defineConfig({
  plugins: [react()],
  resolve: { alias: { '@': path.resolve(__dirname, 'src') } },
  server: { proxy: { '/api': 'http://localhost:3000' } },
});
```
