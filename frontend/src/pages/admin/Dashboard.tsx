import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import client from '../../api/client'
import type { Chapter, Problem, SubmissionBrief, HealthResponse } from '../../api/types'

export default function Dashboard() {
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [problemCount, setProblemCount] = useState(0)
  const [submissions, setSubmissions] = useState<SubmissionBrief[]>([])
  const [health, setHealth] = useState<HealthResponse | null>(null)

  useEffect(() => {
    client.get('/api/chapters').then((r) => setChapters(r.data)).catch(() => {})
    client
      .get('/api/problems', { params: { page: 1, page_size: 1 } })
      .then((r) => setProblemCount(r.data.total))
      .catch(() => {})
    client.get('/api/submissions').then((r) => setSubmissions(r.data)).catch(() => {})
    client.get('/api/health').then((r) => setHealth(r.data)).catch(() => {})
  }, [])

  const accepted = submissions.filter((s) => s.status === 'AI_ACCEPTED').length

  const cards = [
    { label: '章节数', value: chapters.length, color: 'bg-blue-500' },
    { label: '题目数', value: problemCount, color: 'bg-indigo-500' },
    { label: '提交数', value: submissions.length, color: 'bg-emerald-500' },
    { label: '通过数', value: accepted, color: 'bg-green-500' },
  ]

  return (
    <div className="p-4">
      <h1 className="text-xl font-semibold mb-4">仪表盘</h1>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {cards.map((c) => (
          <div key={c.label} className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <div className={`w-2 h-2 rounded-full ${c.color} mb-2`} />
            <div className="text-2xl font-bold text-gray-800">{c.value}</div>
            <div className="text-sm text-gray-500">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-2">系统状态</h3>
        {health ? (
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-gray-500">状态：</span>
              <span className="text-green-600">{health.status}</span>
            </div>
            <div>
              <span className="text-gray-500">数据库：</span>
              <span className={health.database === 'ok' ? 'text-green-600' : 'text-red-600'}>
                {health.database}
              </span>
            </div>
            <div>
              <span className="text-gray-500">AI 评审：</span>
              <span className={health.ai_review === 'configured' ? 'text-green-600' : 'text-red-600'}>
                {health.ai_review === 'configured' ? `已配置（${health.ai_model}）` : '缺少 API Key'}
              </span>
            </div>
          </div>
        ) : (
          <div className="text-gray-400 text-sm">加载中...</div>
        )}
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-gray-700">最近提交</h3>
          <Link to="/admin/submissions" className="text-xs text-indigo-600 hover:underline">
            查看全部
          </Link>
        </div>
        <div className="text-sm text-gray-500">
          共 {submissions.length} 条提交记录，其中 {accepted} 条通过
        </div>
      </div>
    </div>
  )
}
