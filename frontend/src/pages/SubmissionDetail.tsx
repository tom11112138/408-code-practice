import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import client from '../api/client'
import type { SubmissionDetail } from '../api/types'
import StatusBadge from '../components/StatusBadge'

export default function SubmissionDetail() {
  const { id } = useParams<{ id: string }>()
  const [data, setData] = useState<SubmissionDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    client
      .get<SubmissionDetail>(`/api/submissions/${id}`)
      .then((res) => setData(res.data))
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="p-8 text-center text-gray-500">加载中...</div>
  if (error || !data) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500">{error || '记录不存在'}</p>
        <Link to="/submissions" className="text-indigo-600 hover:underline">
          返回提交记录
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto p-4">
      <div className="mb-3 flex items-center gap-3">
        <Link to="/submissions" className="text-sm text-gray-500 hover:text-indigo-600">
          ← 返回
        </Link>
        <h1 className="text-lg font-semibold flex-1">
          提交 #{data.id} - {data.problem_title}
        </h1>
        <StatusBadge status={data.status} />
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4 text-sm">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <div>
            <div className="text-xs text-gray-500">题目</div>
            <Link to={`/problems/${data.problem_id}`} className="text-indigo-600 hover:underline">
              {data.problem_title}
            </Link>
          </div>
          <div>
            <div className="text-xs text-gray-500">语言</div>
            <div>{data.language === 'c' ? 'C' : 'C++'}</div>
          </div>
          <div>
            <div className="text-xs text-gray-500">通过测试点</div>
            <div>
              {data.passed_count} / {data.total_count}
            </div>
          </div>
          <div>
            <div className="text-xs text-gray-500">执行时间</div>
            <div>{data.execution_time_ms != null ? `${data.execution_time_ms} ms` : '-'}</div>
          </div>
          <div>
            <div className="text-xs text-gray-500">类型</div>
            <div>{data.is_run_only ? '仅运行' : '提交'}</div>
          </div>
          <div>
            <div className="text-xs text-gray-500">提交时间</div>
            <div>{new Date(data.created_at).toLocaleString('zh-CN')}</div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-2">用户代码</h3>
        <pre className="bg-gray-900 text-gray-100 p-3 rounded text-xs overflow-auto max-h-96">
          {data.source_code}
        </pre>
      </div>

      {data.compile_output && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">编译信息</h3>
          <pre className="bg-gray-900 text-gray-100 p-3 rounded text-xs overflow-auto max-h-60">
            {data.compile_output}
          </pre>
        </div>
      )}

      {data.runtime_output && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">运行输出</h3>
          <pre className="bg-gray-900 text-gray-100 p-3 rounded text-xs overflow-auto max-h-60">
            {data.runtime_output}
          </pre>
        </div>
      )}

      {data.case_results && data.case_results.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">测试点结果</h3>
          <table className="w-full text-sm">
            <thead className="text-gray-600 bg-gray-50">
              <tr>
                <th className="text-left px-3 py-2">编号</th>
                <th className="text-left px-3 py-2">名称</th>
                <th className="text-left px-3 py-2">状态</th>
                <th className="text-left px-3 py-2">耗时</th>
                <th className="text-left px-3 py-2">信息</th>
              </tr>
            </thead>
            <tbody>
              {data.case_results.map((c, i) => (
                <tr key={i} className="border-t border-gray-100">
                  <td className="px-3 py-2">{c.case_id}</td>
                  <td className="px-3 py-2">{c.name || '-'}</td>
                  <td className="px-3 py-2">
                    <StatusBadge status={c.status} />
                  </td>
                  <td className="px-3 py-2">
                    {c.execution_time_ms != null ? `${c.execution_time_ms} ms` : '-'}
                  </td>
                  <td className="px-3 py-2 text-gray-600 text-xs">
                    {c.error_message || c.output || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
