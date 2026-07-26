import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuthStore, isAdmin } from '../store/auth'

// 管理员守卫：非 admin 跳首页
export default function AdminRoute() {
  const user = useAuthStore((s) => s.user)
  const token = useAuthStore((s) => s.token)
  const location = useLocation()

  if (!token) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  if (!isAdmin(user?.role)) {
    return <Navigate to="/" replace />
  }
  return <Outlet />
}
