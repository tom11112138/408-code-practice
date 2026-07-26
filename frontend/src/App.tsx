import { useEffect, useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/auth'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import AdminRoute from './components/AdminRoute'

import Login from './pages/Login'
import ProblemList from './pages/ProblemList'
import ProblemDetail from './pages/ProblemDetail'
import SubmissionDetail from './pages/SubmissionDetail'
import SubmissionHistory from './pages/SubmissionHistory'
import WrongProblems from './pages/WrongProblems'

import AdminLayout from './pages/admin/AdminLayout'
import Dashboard from './pages/admin/Dashboard'
import ChapterManage from './pages/admin/ChapterManage'
import ImageSlice from './pages/admin/ImageSlice'
import ProblemManage from './pages/admin/ProblemManage'
import ProblemEdit from './pages/admin/ProblemEdit'
import TemplateEdit from './pages/admin/TemplateEdit'
import TestCaseManage from './pages/admin/TestCaseManage'
import SubmissionView from './pages/admin/SubmissionView'

export default function App() {
  const token = useAuthStore((s) => s.token)
  const fetchMe = useAuthStore((s) => s.fetchMe)
  const [ready, setReady] = useState(false)

  // 启动时如果有 token，先尝试恢复用户信息
  useEffect(() => {
    if (token) {
      fetchMe().finally(() => setReady(true))
    } else {
      setReady(true)
    }
  }, [token, fetchMe])

  if (!ready) {
    return (
      <div className="min-h-screen flex items-center justify-center text-gray-400">
        加载中...
      </div>
    )
  }

  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      {/* 受保护路由（带顶部导航布局） */}
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route path="/" element={<ProblemList />} />
          <Route path="/problems/:id" element={<ProblemDetail />} />
          <Route path="/submissions" element={<SubmissionHistory />} />
          <Route path="/submissions/:id" element={<SubmissionDetail />} />
          <Route path="/wrong-problems" element={<WrongProblems />} />

          {/* 管理后台 */}
          <Route path="/admin" element={<AdminRoute />}>
            <Route element={<AdminLayout />}>
              <Route index element={<Navigate to="/admin/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="chapters" element={<ChapterManage />} />
              <Route path="images" element={<ImageSlice />} />
              <Route path="problems" element={<ProblemManage />} />
              <Route path="problems/new/edit" element={<ProblemEdit />} />
              <Route path="problems/:id/edit" element={<ProblemEdit />} />
              <Route path="problems/:id/templates" element={<TemplateEdit />} />
              <Route path="templates/:id/test-cases" element={<TestCaseManage />} />
              <Route path="submissions" element={<SubmissionView />} />
            </Route>
          </Route>
        </Route>
      </Route>

      {/* 兜底 */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
