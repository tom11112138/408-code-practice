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
            <div className="text-xs text-gray-500">AI 评分</div>
            <div>{data.review_score != null ? `${data.review_score} 分` : '-'}</div>
          </div>
          <div>
            <div className="text-xs text-gray-500">评审模型</div>
            <div>{data.ai_model || '-'}</div>
          </div>
          <div>
            <div className="text-xs text-gray-500">评审方式</div>
            <div>AI 静态分析（不执行代码）</div>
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

      {data.ai_error && (
        <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg p-4 mb-4">
          {data.ai_error}
        </div>
      )}

      {data.review && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">DeepSeek 评审结果</h3>
          <p className="text-sm mb-4">{data.review.summary}</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm mb-4">
            <div className="bg-gray-50 rounded p-3"><div className="text-xs text-gray-500">语法</div><div>{data.review.syntax_valid ? '通过' : '有误'}</div></div>
            <div className="bg-gray-50 rounded p-3"><div className="text-xs text-gray-500">逻辑</div><div>{data.review.logic_correct ? '正确' : '有误'}</div></div>
            <div className="bg-gray-50 rounded p-3"><div className="text-xs text-gray-500">时间复杂度</div><div>{data.review.time_complexity} {data.review.time_optimal ? '（最优）' : '（需优化）'}</div></div>
            <div className="bg-gray-50 rounded p-3"><div className="text-xs text-gray-500">空间复杂度</div><div>{data.review.space_complexity} {data.review.space_optimal ? '（最优）' : '（需优化）'}</div></div>
          </div>
          {data.review.issues.length > 0 && <div className="mb-3"><h4 className="text-sm font-medium text-red-700">发现的问题</h4><ul className="list-disc pl-5 text-sm text-gray-700">{data.review.issues.map((item, i) => <li key={i}>{item}</li>)}</ul></div>}
          {data.review.edge_cases.length > 0 && <div className="mb-3"><h4 className="text-sm font-medium text-amber-700">边界情况</h4><ul className="list-disc pl-5 text-sm text-gray-700">{data.review.edge_cases.map((item, i) => <li key={i}>{item}</li>)}</ul></div>}
          {data.review.suggestions.length > 0 && <div><h4 className="text-sm font-medium text-indigo-700">修改建议</h4><ul className="list-disc pl-5 text-sm text-gray-700">{data.review.suggestions.map((item, i) => <li key={i}>{item}</li>)}</ul></div>}
          <div className="text-xs text-gray-400 mt-4">AI 置信度：{Math.round(data.review.confidence * 100)}%。结果来自静态分析，不代表实际运行验证。</div>
        </div>
      )}
    </div>
  )
}
