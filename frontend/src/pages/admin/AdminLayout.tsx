import { Outlet, NavLink, Link } from 'react-router-dom'

const navItemClass = ({ isActive }: { isActive: boolean }) =>
  `block px-3 py-2 rounded text-sm ${
    isActive ? 'bg-indigo-600 text-white' : 'text-gray-600 hover:bg-gray-200'
  }`

export default function AdminLayout() {
  return (
    <div className="min-h-[calc(100vh-3.5rem)] flex">
      {/* 侧边栏 */}
      <aside className="w-48 bg-white border-r border-gray-200 p-3 flex-shrink-0">
        <div className="text-xs font-semibold text-gray-400 mb-2 px-3">管理后台</div>
        <nav className="space-y-1">
          <NavLink to="/admin/dashboard" className={navItemClass}>
            仪表盘
          </NavLink>
          <NavLink to="/admin/chapters" className={navItemClass}>
            章节管理
          </NavLink>
          <NavLink to="/admin/images" className={navItemClass}>
            图片切片
          </NavLink>
          <NavLink to="/admin/problems" className={navItemClass}>
            题目管理
          </NavLink>
          <NavLink to="/admin/submissions" className={navItemClass}>
            提交记录
          </NavLink>
        </nav>
        <div className="mt-4 pt-3 border-t border-gray-100">
          <Link to="/" className="block px-3 py-2 text-sm text-gray-500 hover:text-indigo-600">
            ← 返回前台
          </Link>
        </div>
      </aside>
      {/* 内容区 */}
      <main className="flex-1 overflow-auto bg-gray-50">
        <Outlet />
      </main>
    </div>
  )
}
