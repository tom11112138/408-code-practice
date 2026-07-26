import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import client from '../../api/client'
import type { SubmissionBrief } from '../../api/types'
import StatusBadge from '../../components/StatusBadge'

export default function SubmissionView() {
  const [items, setItems] = useState<SubmissionBrief[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    client
      .get<SubmissionBrief[]>('/api/submissions')
      .then((res) => setItems(res.data))
      .catch(() => setItems([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-4">
      <h1 className="text-xl font-semibold mb-4">所有提交记录</h1>
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-4 py-2 text-left">ID</th>
              <th className="px-4 py-2 text-left">提交时间</th>
              <th className="px-4 py-2 text-left">题目</th>
              <th className="px-4 py-2 text-left">语言</th>
              <th className="px-4 py-2 text-left">状态</th>
              <th className="px-4 py-2 text-left">通过</th>
              <th className="px-4 py-2 text-left">耗时</th>
              <th className="px-4 py-2 text-left">类型</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-gray-400">
                  加载中...
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-gray-400">
                  暂无提交记录
                </td>
              </tr>
            ) : (
              items.map((s) => (
                <tr key={s.id} className="border-t border-gray-100 hover:bg-gray-50">
                  <td className="px-4 py-2">{s.id}</td>
                  <td className="px-4 py-2 text-gray-600">
                    {new Date(s.created_at).toLocaleString('zh-CN')}
                  </td>
                  <td className="px-4 py-2">
                    <Link
                      to={`/problems/${s.problem_id}`}
                      className="text-indigo-600 hover:underline"
                    >
                      {s.problem_title}
                    </Link>
                  </td>
                  <td className="px-4 py-2">{s.language === 'c' ? 'C' : 'C++'}</td>
                  <td className="px-4 py-2">
                    <Link to={`/submissions/${s.id}`}>
                      <StatusBadge status={s.status} />
                    </Link>
                  </td>
                  <td className="px-4 py-2">
                    {s.passed_count} / {s.total_count}
                  </td>
                  <td className="px-4 py-2">
                    {s.execution_time_ms != null ? `${s.execution_time_ms} ms` : '-'}
                  </td>
                  <td className="px-4 py-2 text-gray-500">
                    {s.is_run_only ? '运行' : '提交'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
