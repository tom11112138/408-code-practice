import { create } from 'zustand'
import client from '../api/client'
import type { LoginRequest, UserResponse, UserRole } from '../api/types'

interface AuthState {
  token: string | null
  user: UserResponse | null
  loading: boolean
  error: string | null
  login: (req: LoginRequest) => Promise<boolean>
  logout: () => void
  fetchMe: () => Promise<UserResponse | null>
  clearError: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('408_token'),
  user: null,
  loading: false,
  error: null,

  login: async (req) => {
    set({ loading: true, error: null })
    try {
      const res = await client.post('/api/auth/login', req)
      const { access_token } = res.data
      localStorage.setItem('408_token', access_token)
      set({ token: access_token, loading: false })
      // 登录后获取用户信息
      await useAuthStore.getState().fetchMe()
      return true
    } catch (err: any) {
      const msg = err.response?.data?.detail || err.message || '登录失败'
      set({ loading: false, error: typeof msg === 'string' ? msg : '登录失败' })
      return false
    }
  },

  logout: () => {
    localStorage.removeItem('408_token')
    set({ token: null, user: null })
  },

  fetchMe: async () => {
    try {
      const res = await client.get('/api/auth/me')
      set({ user: res.data })
      return res.data as UserResponse
    } catch {
      // 获取失败说明 token 无效
      localStorage.removeItem('408_token')
      set({ token: null, user: null })
      return null
    }
  },

  clearError: () => set({ error: null }),
}))

// 便捷判断是否管理员
export const isAdmin = (role?: UserRole | null): boolean => role === 'admin'
