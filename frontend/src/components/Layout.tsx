import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore, isAdmin } from '../store/auth'

// 顶部导航布局
export default function Layout() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const navItemClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-1.5 rounded text-sm transition-colors ${
      isActive
        ? 'bg-indigo-600 text-white'
        : 'text-gray-600 hover:bg-gray-200'
    }`

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <span className="font-bold text-indigo-700 text-lg">408 刷题</span>
            <nav className="flex items-center gap-1">
              <NavLink to="/" end className={navItemClass}>
                题目列表
              </NavLink>
              <NavLink to="/wrong-problems" className={navItemClass}>
                错题本
              </NavLink>
              <NavLink to="/submissions" className={navItemClass}>
                提交记录
              </NavLink>
              {isAdmin(user?.role) && (
                <NavLink to="/admin/dashboard" className={navItemClass}>
                  管理后台
                </NavLink>
              )}
            </nav>
          </div>
          <div className="flex items-center gap-3">
            {user ? (
              <>
                <span className="text-sm text-gray-600">
                  {user.username}
                  <span className="ml-1 text-xs text-gray-400">
                    ({user.role === 'admin' ? '管理员' : '用户'})
                  </span>
                </span>
                <button
                  onClick={handleLogout}
                  className="px-3 py-1 text-sm text-white bg-red-500 hover:bg-red-600 rounded"
                >
                  退出
                </button>
              </>
            ) : (
              <NavLink to="/login" className="px-3 py-1 text-sm text-white bg-indigo-600 rounded">
                登录
              </NavLink>
            )}
          </div>
        </div>
      </header>
      <main className="flex-1">
        <Outlet />
      </main>
    </div>
  )
}
