import { useEffect, useState, FormEvent } from 'react'
import { useParams, Link } from 'react-router-dom'
import client from '../../api/client'
import type { TestCase, TestCaseCreate, TestCaseCategory } from '../../api/types'

const CATEGORIES: TestCaseCategory[] = [
  'normal',
  'empty',
  'single',
  'duplicate',
  'boundary',
  'large',
  'special',
]

const CATEGORY_LABEL: Record<TestCaseCategory, string> = {
  normal: '普通',
  empty: '空',
  single: '单个',
  duplicate: '重复',
  boundary: '边界',
  large: '大规模',
  special: '特殊',
}

const EMPTY_FORM: TestCaseCreate = {
  name: '',
  case_id: 1,
  is_public: true,
  category: 'normal',
  score: 10,
  sort_order: 0,
  enabled: true,
}

export default function TestCaseManage() {
  const { id } = useParams<{ id: string }>()
  const templateId = Number(id)
  const [cases, setCases] = useState<TestCase[]>([])
  const [editing, setEditing] = useState<TestCase | null>(null)
  const [form, setForm] = useState<TestCaseCreate>(EMPTY_FORM)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetch = async () => {
    try {
      const res = await client.get<TestCase[]>(`/api/admin/templates/${templateId}/test-cases`)
      setCases(res.data)
    } catch {
      setError('加载失败')
    }
  }

  useEffect(() => {
    fetch().finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [templateId])

  const resetForm = () => {
    setForm(EMPTY_FORM)
    setEditing(null)
  }

  const handleEdit = (c: TestCase) => {
    setEditing(c)
    setForm({
      name: c.name,
      case_id: c.case_id,
      is_public: c.is_public,
      category: c.category,
      score: c.score,
      sort_order: c.sort_order,
      enabled: c.enabled,
    })
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      if (editing) {
        await client.put(`/api/admin/test-cases/${editing.id}`, form)
      } else {
        await client.post(`/api/admin/templates/${templateId}/test-cases`, form)
      }
      resetForm()
      fetch()
    } catch (err: any) {
      setError(err.response?.data?.detail || '保存失败')
    }
  }

  const handleDelete = async (c: TestCase) => {
    if (!confirm(`确定删除测试点「${c.name}」吗？`)) return
    try {
      await client.delete(`/api/admin/test-cases/${c.id}`)
      fetch()
    } catch (err: any) {
      setError(err.response?.data?.detail || '删除失败')
    }
  }

  const toggleEnabled = async (c: TestCase) => {
    try {
      await client.put(`/api/admin/test-cases/${c.id}`, { enabled: !c.enabled })
      fetch()
    } catch {}
  }

  if (loading) return <div className="p-8 text-center text-gray-500">加载中...</div>

  return (
    <div className="p-4">
      <div className="mb-3 flex items-center gap-3">
        <Link to="/admin/problems" className="text-sm text-gray-500 hover:text-indigo-600">
          ← 题目列表
        </Link>
        <h1 className="text-lg font-semibold">测试点管理（模板 #{templateId}）</h1>
      </div>

      {error && (
        <div className="mb-3 text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* 表单 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            {editing ? '编辑测试点' : '新增测试点'}
          </h3>
          <form onSubmit={handleSubmit} className="space-y-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">名称</label>
              <input
                type="text"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">case_id</label>
              <input
                type="number"
                min={1}
                required
                value={form.case_id}
                onChange={(e) => setForm({ ...form, case_id: Number(e.target.value) })}
                placeholder="如 1、2、3"
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">类别</label>
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value as TestCaseCategory })}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {CATEGORY_LABEL[c]}
                  </option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block text-xs text-gray-500 mb-1">分数</label>
                <input
                  type="number"
                  value={form.score}
                  onChange={(e) => setForm({ ...form, score: Number(e.target.value) })}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">排序</label>
                <input
                  type="number"
                  value={form.sort_order}
                  onChange={(e) => setForm({ ...form, sort_order: Number(e.target.value) })}
                  className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
                />
              </div>
            </div>
            <div className="flex items-center gap-4">
              <label className="flex items-center gap-1 text-sm">
                <input
                  type="checkbox"
                  checked={form.is_public}
                  onChange={(e) => setForm({ ...form, is_public: e.target.checked })}
                />
                公开
              </label>
              <label className="flex items-center gap-1 text-sm">
                <input
                  type="checkbox"
                  checked={form.enabled}
                  onChange={(e) => setForm({ ...form, enabled: e.target.checked })}
                />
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

        {/* 列表 */}
        <div className="lg:col-span-2 bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-gray-600">
              <tr>
                <th className="px-3 py-2 text-left">排序</th>
                <th className="px-3 py-2 text-left">名称</th>
                <th className="px-3 py-2 text-left">case_id</th>
                <th className="px-3 py-2 text-left">类别</th>
                <th className="px-3 py-2 text-left">分数</th>
                <th className="px-3 py-2 text-left">公开</th>
                <th className="px-3 py-2 text-left">状态</th>
                <th className="px-3 py-2 text-left">操作</th>
              </tr>
            </thead>
            <tbody>
              {cases.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-6 text-center text-gray-400">
                    暂无测试点
                  </td>
                </tr>
              ) : (
                cases.map((c) => (
                  <tr key={c.id} className="border-t border-gray-100">
                    <td className="px-3 py-2">{c.sort_order}</td>
                    <td className="px-3 py-2">{c.name}</td>
                    <td className="px-3 py-2 font-mono text-xs">{c.case_id}</td>
                    <td className="px-3 py-2">
                      <span className="text-xs px-1.5 py-0.5 bg-gray-100 rounded">
                        {CATEGORY_LABEL[c.category]}
                      </span>
                    </td>
                    <td className="px-3 py-2">{c.score}</td>
                    <td className="px-3 py-2">
                      {c.is_public ? (
                        <span className="text-green-600 text-xs">是</span>
                      ) : (
                        <span className="text-gray-400 text-xs">否</span>
                      )}
                    </td>
                    <td className="px-3 py-2">
                      <button
                        onClick={() => toggleEnabled(c)}
                        className={`text-xs px-1.5 py-0.5 rounded ${
                          c.enabled
                            ? 'bg-green-100 text-green-700'
                            : 'bg-gray-100 text-gray-500'
                        }`}
                      >
                        {c.enabled ? '启用' : '禁用'}
                      </button>
                    </td>
                    <td className="px-3 py-2 space-x-2 text-xs">
                      <button
                        onClick={() => handleEdit(c)}
                        className="text-indigo-600 hover:underline"
                      >
                        编辑
                      </button>
                      <button
                        onClick={() => handleDelete(c)}
                        className="text-red-600 hover:underline"
                      >
                        删除
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
