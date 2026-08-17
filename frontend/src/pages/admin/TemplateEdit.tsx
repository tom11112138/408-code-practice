import { useEffect, useState, FormEvent } from 'react'
import { useParams, Link } from 'react-router-dom'
import client from '../../api/client'
import type { ProblemTemplate, ProblemTemplateCreate, Language, Problem } from '../../api/types'

const EMPTY_FORM: ProblemTemplateCreate = {
  language: 'c',
  public_header_code: '',
  function_declaration: '',
  starter_code: '',
  reference_solution: '',
  optimal_time_complexity: '',
  optimal_space_complexity: '',
  evaluation_criteria: '',
  compiler_standard: 'c11',
  enabled: true,
}

export default function TemplateEdit() {
  const { id } = useParams<{ id: string }>()
  const problemId = Number(id)
  const [problem, setProblem] = useState<Problem | null>(null)
  const [templates, setTemplates] = useState<ProblemTemplate[]>([])
  const [editing, setEditing] = useState<ProblemTemplate | null>(null)
  const [form, setForm] = useState<ProblemTemplateCreate>(EMPTY_FORM)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchTemplates = async () => {
    try {
      const res = await client.get<ProblemTemplate[]>(`/api/admin/problems/${problemId}/templates`)
      setTemplates(res.data)
    } catch {
      setError('加载模板失败')
    }
  }

  useEffect(() => {
    Promise.all([
      client.get<Problem>(`/api/problems/${problemId}`).then((r) => setProblem(r.data)),
      fetchTemplates(),
    ])
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [problemId])

  const resetForm = () => {
    setForm(EMPTY_FORM)
    setEditing(null)
  }

  const handleEdit = (t: ProblemTemplate) => {
    setEditing(t)
    setForm({
      language: t.language,
      public_header_code: t.public_header_code,
      function_declaration: t.function_declaration,
      starter_code: t.starter_code,
      reference_solution: t.reference_solution,
      optimal_time_complexity: t.optimal_time_complexity,
      optimal_space_complexity: t.optimal_space_complexity,
      evaluation_criteria: t.evaluation_criteria,
      compiler_standard: t.compiler_standard,
      enabled: t.enabled,
    })
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      if (editing) {
        await client.put(`/api/admin/templates/${editing.id}`, form)
      } else {
        await client.post(`/api/admin/problems/${problemId}/templates`, form)
      }
      resetForm()
      fetchTemplates()
    } catch (err: any) {
      setError(err.response?.data?.detail || '保存失败')
    }
  }

  const handleDelete = async (t: ProblemTemplate) => {
    if (!confirm(`确定删除 ${t.language === 'c' ? 'C' : 'C++'} 模板吗？`)) return
    try {
      await client.delete(`/api/admin/templates/${t.id}`)
      fetchTemplates()
    } catch (err: any) {
      setError(err.response?.data?.detail || '删除失败')
    }
  }

  if (loading) return <div className="p-8 text-center text-gray-500">加载中...</div>

  return (
    <div className="p-4">
      <div className="mb-3 flex items-center gap-3">
        <Link to="/admin/problems" className="text-sm text-gray-500 hover:text-indigo-600">
          ← 题目列表
        </Link>
        <h1 className="text-lg font-semibold flex-1">
          标准答案管理 - {problem?.title || `#${problemId}`}
        </h1>
      </div>

      {error && (
        <div className="mb-3 text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* 表单 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            {editing ? `编辑 ${editing.language === 'c' ? 'C' : 'C++'} 标准答案` : '新增标准答案'}
          </h3>
          <form onSubmit={handleSubmit} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-gray-500 mb-1">语言</label>
                <select
                  value={form.language}
                  onChange={(e) => {
                    const lang = e.target.value as Language
                    setForm({
                      ...form,
                      language: lang,
                      compiler_standard: lang === 'c' ? 'c11' : 'cpp17',
                    })
                  }}
                  disabled={!!editing}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                >
                  <option value="c">C</option>
                  <option value="cpp">C++</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">编译标准</label>
                <input
                  type="text"
                  value={form.compiler_standard}
                  onChange={(e) => setForm({ ...form, compiler_standard: e.target.value })}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs text-gray-500 mb-1">公开头代码 (public_header_code)</label>
              <textarea
                value={form.public_header_code}
                onChange={(e) => setForm({ ...form, public_header_code: e.target.value })}
                rows={3}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">函数声明 (function_declaration)</label>
              <textarea
                value={form.function_declaration}
                onChange={(e) => setForm({ ...form, function_declaration: e.target.value })}
                rows={3}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">起始代码 (starter_code)</label>
              <textarea
                value={form.starter_code}
                onChange={(e) => setForm({ ...form, starter_code: e.target.value })}
                rows={5}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">标准答案 *</label>
              <textarea
                required
                value={form.reference_solution}
                onChange={(e) => setForm({ ...form, reference_solution: e.target.value })}
                rows={10}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono bg-gray-50"
                placeholder="填写经过确认的最优算法代码"
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-gray-500 mb-1">最优时间复杂度 *</label>
                <input
                  required
                  value={form.optimal_time_complexity}
                  onChange={(e) => setForm({ ...form, optimal_time_complexity: e.target.value })}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                  placeholder="例如 O(n)"
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">最优空间复杂度 *</label>
                <input
                  required
                  value={form.optimal_space_complexity}
                  onChange={(e) => setForm({ ...form, optimal_space_complexity: e.target.value })}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                  placeholder="例如 O(1)"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">额外评审规则</label>
              <textarea
                value={form.evaluation_criteria}
                onChange={(e) => setForm({ ...form, evaluation_criteria: e.target.value })}
                rows={4}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                placeholder="例如必须释放被删除结点、必须原地修改等"
              />
            </div>

            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="tpl-enabled"
                checked={form.enabled}
                onChange={(e) => setForm({ ...form, enabled: e.target.checked })}
              />
              <label htmlFor="tpl-enabled" className="text-sm text-gray-700">
                启用
              </label>
            </div>

            <div className="flex gap-2">
              <button
                type="submit"
                className="px-3 py-1.5 bg-indigo-600 text-white rounded text-sm hover:bg-indigo-700"
              >
                保存
              </button>
              {editing && (
                <button
                  type="button"
                  onClick={resetForm}
                  className="px-3 py-1.5 border border-gray-300 rounded text-sm hover:bg-gray-50"
                >
                  取消
                </button>
              )}
            </div>
          </form>
        </div>

        {/* 模板列表 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">已有标准答案</h3>
          {templates.length === 0 ? (
            <div className="text-sm text-gray-400">暂无模板</div>
          ) : (
            <div className="space-y-3">
              {templates.map((t) => (
                <div key={t.id} className="border border-gray-200 rounded p-3">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-sm">
                        {t.language === 'c' ? 'C' : 'C++'}
                      </span>
                      <span className="text-xs text-gray-500">{t.compiler_standard}</span>
                      <span
                        className={`text-xs px-1.5 py-0.5 rounded ${
                          t.enabled
                            ? 'bg-green-100 text-green-700'
                            : 'bg-gray-100 text-gray-500'
                        }`}
                      >
                        {t.enabled ? '启用' : '禁用'}
                      </span>
                    </div>
                    <div className="space-x-2 text-xs">
                      <button
                        onClick={() => handleEdit(t)}
                        className="text-indigo-600 hover:underline"
                      >
                        编辑
                      </button>
                      <button
                        onClick={() => handleDelete(t)}
                        className="text-red-600 hover:underline"
                      >
                        删除
                      </button>
                    </div>
                  </div>
                  <div className="text-xs text-gray-500 space-y-1">
                    {t.function_declaration && (
                      <div>
                        <span className="text-gray-400">函数：</span>
                        <pre className="bg-gray-50 p-1 rounded mt-0.5 whitespace-pre-wrap font-mono">
                          {t.function_declaration}
                        </pre>
                      </div>
                    )}
                    <div>
                      <span className="text-gray-400">最优复杂度：</span>
                      {t.optimal_time_complexity || '未填写'} / {t.optimal_space_complexity || '未填写'}
                    </div>
                    <div className="text-gray-400">
                      创建于 {new Date(t.created_at).toLocaleString('zh-CN')}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
