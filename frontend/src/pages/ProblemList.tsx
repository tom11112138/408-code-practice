import { useEffect, useState, useCallback } from 'react'
import { Link } from 'react-router-dom'
import client from '../api/client'
import type { Chapter, Problem, ProblemListResponse, Difficulty } from '../api/types'
import { DifficultyBadge } from '../components/StatusBadge'

export default function ProblemList() {
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [items, setItems] = useState<Problem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [loading, setLoading] = useState(false)

  // 筛选条件
  const [chapterId, setChapterId] = useState<number | ''>('')
  const [difficulty, setDifficulty] = useState<Difficulty | ''>('')
  const [keyword, setKeyword] = useState('')

  // 加载章节列表
  useEffect(() => {
    client.get('/api/chapters').then((res) => setChapters(res.data)).catch(() => {})
  }, [])

  const fetchProblems = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, string | number | boolean> = {
        page,
        page_size: pageSize,
        enabled: true,
      }
      if (chapterId !== '') params.chapter_id = chapterId
      if (difficulty !== '') params.difficulty = difficulty
      if (keyword.trim()) params.keyword = keyword.trim()
      const res = await client.get<ProblemListResponse>('/api/problems', { params })
      setItems(res.data.items)
      setTotal(res.data.total)
    } catch {
      setItems([])
      setTotal(0)
    } finally {
      setLoading(false)
    }
  }, [page, pageSize, chapterId, difficulty, keyword])

  useEffect(() => {
    fetchProblems()
  }, [fetchProblems])

  const totalPages = Math.max(1, Math.ceil(total / pageSize))

  const handleSearch = () => {
    setPage(1)
    fetchProblems()
  }

  return (
    <div className="max-w-7xl mx-auto p-4">
      {/* 筛选区 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4">
        <div className="flex flex-wrap items-end gap-3">
          <div>
            <label className="block text-xs text-gray-500 mb-1">章节</label>
            <select
              value={chapterId}
              onChange={(e) => setChapterId(e.target.value === '' ? '' : Number(e.target.value))}
              className="px-2 py-1.5 border border-gray-300 rounded text-sm"
            >
              <option value="">全部</option>
              {chapters.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">难度</label>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value as Difficulty | '')}
              className="px-2 py-1.5 border border-gray-300 rounded text-sm"
            >
              <option value="">全部</option>
              <option value="easy">简单</option>
              <option value="medium">中等</option>
              <option value="hard">困难</option>
            </select>
          </div>
          <div className="flex-1 min-w-[200px]">
            <label className="block text-xs text-gray-500 mb-1">关键词</label>
            <input
              type="text"
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="搜索题目标题"
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            />
          </div>
          <button
            onClick={handleSearch}
            className="px-4 py-1.5 bg-indigo-600 text-white rounded text-sm hover:bg-indigo-700"
          >
            搜索
          </button>
        </div>
      </div>

      {/* 题目列表 */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-4 py-2 text-left w-16">#</th>
              <th className="px-4 py-2 text-left">题目</th>
              <th className="px-4 py-2 text-left w-32">章节</th>
              <th className="px-4 py-2 text-left w-20">难度</th>
              <th className="px-4 py-2 text-left w-24">年份</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                  加载中...
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                  暂无题目
                </td>
              </tr>
            ) : (
              items.map((p) => (
                <tr
                  key={p.id}
                  className="border-t border-gray-100 hover:bg-gray-50"
                >
                  <td className="px-4 py-2 text-gray-500">{p.id}</td>
                  <td className="px-4 py-2">
                    <Link
                      to={`/problems/${p.id}`}
                      className="text-indigo-600 hover:text-indigo-800 hover:underline"
                    >
                      {p.title}
                    </Link>
                    {p.source_number && (
                      <span className="ml-2 text-xs text-gray-400">#{p.source_number}</span>
                    )}
                  </td>
                  <td className="px-4 py-2 text-gray-600">{p.chapter_name || '-'}</td>
                  <td className="px-4 py-2">
                    <DifficultyBadge difficulty={p.difficulty} />
                  </td>
                  <td className="px-4 py-2 text-gray-600">
                    {p.source_year ? `${p.source_year}年` : '-'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* 分页 */}
      <div className="flex items-center justify-between mt-4 text-sm">
        <span className="text-gray-500">共 {total} 题</span>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-3 py-1 border border-gray-300 rounded disabled:opacity-40 hover:bg-gray-50"
          >
            上一页
          </button>
          <span className="text-gray-600">
            {page} / {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="px-3 py-1 border border-gray-300 rounded disabled:opacity-40 hover:bg-gray-50"
          >
            下一页
          </button>
        </div>
      </div>
    </div>
  )
}
