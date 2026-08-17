import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import client from '../../api/client'
import type { Chapter, Problem, ProblemListResponse, Difficulty } from '../../api/types'
import { DifficultyBadge } from '../../components/StatusBadge'

export default function ProblemManage() {
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [items, setItems] = useState<Problem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [loading, setLoading] = useState(false)
  const [chapterFilter, setChapterFilter] = useState<number | ''>('')

  useEffect(() => {
    client.get('/api/chapters').then((r) => setChapters(r.data)).catch(() => {})
  }, [])

  const fetch = async () => {
    setLoading(true)
    try {
      const params: Record<string, string | number | boolean> = { page, page_size: pageSize }
      if (chapterFilter !== '') params.chapter_id = chapterFilter
      const res = await client.get<ProblemListResponse>('/api/problems', { params })
      setItems(res.data.items)
      setTotal(res.data.total)
    } catch {
      setItems([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetch()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, chapterFilter])

  const handleDelete = async (p: Problem) => {
    if (!confirm(`确定删除题目「${p.title}」吗？`)) return
    try {
      await client.delete(`/api/admin/problems/${p.id}`)
      fetch()
    } catch (err: any) {
      alert(err.response?.data?.detail || '删除失败')
    }
  }

  const toggleEnabled = async (p: Problem) => {
    try {
      await client.put(`/api/admin/problems/${p.id}`, { enabled: !p.enabled })
      fetch()
    } catch {}
  }

  const totalPages = Math.max(1, Math.ceil(total / pageSize))

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-xl font-semibold">题目管理</h1>
        <Link
          to="/admin/problems/new/edit"
          className="px-3 py-1.5 bg-indigo-600 text-white rounded text-sm hover:bg-indigo-700"
        >
          + 新建题目
        </Link>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-3 mb-4">
        <select
          value={chapterFilter}
          onChange={(e) => {
            setPage(1)
            setChapterFilter(e.target.value === '' ? '' : Number(e.target.value))
          }}
          className="px-2 py-1.5 border border-gray-300 rounded text-sm"
        >
          <option value="">全部分章</option>
          {chapters.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-4 py-2 text-left w-16">ID</th>
              <th className="px-4 py-2 text-left">标题</th>
              <th className="px-4 py-2 text-left w-28">章节</th>
              <th className="px-4 py-2 text-left w-20">难度</th>
              <th className="px-4 py-2 text-left w-20">状态</th>
              <th className="px-4 py-2 text-left w-72">操作</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-gray-400">
                  加载中...
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-gray-400">
                  暂无题目
                </td>
              </tr>
            ) : (
              items.map((p) => (
                <tr key={p.id} className="border-t border-gray-100 hover:bg-gray-50">
                  <td className="px-4 py-2">{p.id}</td>
                  <td className="px-4 py-2">
                    <Link to={`/problems/${p.id}`} className="text-indigo-600 hover:underline">
                      {p.title}
                    </Link>
                  </td>
                  <td className="px-4 py-2 text-gray-600">{p.chapter_name || '-'}</td>
                  <td className="px-4 py-2">
                    <DifficultyBadge difficulty={p.difficulty as Difficulty} />
                  </td>
                  <td className="px-4 py-2">
                    <button
                      onClick={() => toggleEnabled(p)}
                      className={`px-2 py-0.5 rounded text-xs ${
                        p.enabled
                          ? 'bg-green-100 text-green-700'
                          : 'bg-gray-100 text-gray-500'
                      }`}
                    >
                      {p.enabled ? '启用' : '禁用'}
                    </button>
                  </td>
                  <td className="px-4 py-2 space-x-2 text-xs">
                    <Link
                      to={`/admin/problems/${p.id}/edit`}
                      className="text-indigo-600 hover:underline"
                    >
                      编辑
                    </Link>
                    <Link
                      to={`/admin/problems/${p.id}/templates`}
                      className="text-blue-600 hover:underline"
                    >
                      标准答案
                    </Link>
                    <button
                      onClick={() => handleDelete(p)}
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

      <div className="flex items-center justify-between mt-4 text-sm">
        <span className="text-gray-500">共 {total} 题</span>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-3 py-1 border border-gray-300 rounded disabled:opacity-40"
          >
            上一页
          </button>
          <span>
            {page} / {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="px-3 py-1 border border-gray-300 rounded disabled:opacity-40"
          >
            下一页
          </button>
        </div>
      </div>
    </div>
  )
}
