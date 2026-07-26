import { useEffect, useState, FormEvent } from 'react'
import client from '../../api/client'
import type { Chapter, ChapterCreate } from '../../api/types'

export default function ChapterManage() {
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState<Chapter | null>(null)
  const [form, setForm] = useState<ChapterCreate>({ name: '', sort_order: 0, enabled: true })
  const [error, setError] = useState<string | null>(null)

  const fetch = async () => {
    setLoading(true)
    try {
      const res = await client.get<Chapter[]>('/api/chapters')
      setChapters(res.data)
    } catch {
      setError('加载失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetch()
  }, [])

  const resetForm = () => {
    setForm({ name: '', sort_order: 0, enabled: true })
    setEditing(null)
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      if (editing) {
        await client.put(`/api/admin/chapters/${editing.id}`, form)
      } else {
        await client.post('/api/admin/chapters', form)
      }
      resetForm()
      fetch()
    } catch (err: any) {
      setError(err.response?.data?.detail || '保存失败')
    }
  }

  const handleEdit = (c: Chapter) => {
    setEditing(c)
    setForm({ name: c.name, sort_order: c.sort_order, enabled: c.enabled })
  }

  const handleDelete = async (c: Chapter) => {
    if (!confirm(`确定删除章节「${c.name}」吗？`)) return
    try {
      await client.delete(`/api/admin/chapters/${c.id}`)
      fetch()
    } catch (err: any) {
      setError(err.response?.data?.detail || '删除失败')
    }
  }

  const toggleEnabled = async (c: Chapter) => {
    try {
      await client.put(`/api/admin/chapters/${c.id}`, { enabled: !c.enabled })
      fetch()
    } catch {}
  }

  return (
    <div className="p-4">
      <h1 className="text-xl font-semibold mb-4">章节管理</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* 表单 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">
            {editing ? '编辑章节' : '新增章节'}
          </h3>
          <form onSubmit={handleSubmit} className="space-y-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">名称</label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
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
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="enabled"
                checked={form.enabled}
                onChange={(e) => setForm({ ...form, enabled: e.target.checked })}
              />
              <label htmlFor="enabled" className="text-sm text-gray-700">
                启用
              </label>
            </div>
            {error && <div className="text-xs text-red-600">{error}</div>}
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
        <div className="md:col-span-2 bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-gray-600">
              <tr>
                <th className="px-4 py-2 text-left">ID</th>
                <th className="px-4 py-2 text-left">名称</th>
                <th className="px-4 py-2 text-left">排序</th>
                <th className="px-4 py-2 text-left">状态</th>
                <th className="px-4 py-2 text-left">操作</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-4 py-6 text-center text-gray-400">
                    加载中...
                  </td>
                </tr>
              ) : chapters.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-6 text-center text-gray-400">
                    暂无章节
                  </td>
                </tr>
              ) : (
                chapters.map((c) => (
                  <tr key={c.id} className="border-t border-gray-100">
                    <td className="px-4 py-2">{c.id}</td>
                    <td className="px-4 py-2">{c.name}</td>
                    <td className="px-4 py-2">{c.sort_order}</td>
                    <td className="px-4 py-2">
                      <button
                        onClick={() => toggleEnabled(c)}
                        className={`px-2 py-0.5 rounded text-xs ${
                          c.enabled
                            ? 'bg-green-100 text-green-700'
                            : 'bg-gray-100 text-gray-500'
                        }`}
                      >
                        {c.enabled ? '启用' : '禁用'}
                      </button>
                    </td>
                    <td className="px-4 py-2 space-x-2">
                      <button
                        onClick={() => handleEdit(c)}
                        className="text-indigo-600 hover:underline text-xs"
                      >
                        编辑
                      </button>
                      <button
                        onClick={() => handleDelete(c)}
                        className="text-red-600 hover:underline text-xs"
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
