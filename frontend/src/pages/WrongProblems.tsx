import { useEffect, useState, useCallback } from 'react'
import { Link } from 'react-router-dom'
import client from '../api/client'
import type { Chapter, WrongProblem } from '../api/types'
import StatusBadge from '../components/StatusBadge'
import { DifficultyBadge } from '../components/StatusBadge'

export default function WrongProblems() {
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [items, setItems] = useState<WrongProblem[]>([])
  const [loading, setLoading] = useState(true)
  const [resolvedFilter, setResolvedFilter] = useState<'' | 'true' | 'false'>('')
  const [chapterFilter, setChapterFilter] = useState<number | ''>('')

  useEffect(() => {
    client.get('/api/chapters').then((res) => setChapters(res.data)).catch(() => {})
  }, [])

  const fetch = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, string | number> = {}
      if (resolvedFilter !== '') params.resolved = resolvedFilter
      if (chapterFilter !== '') params.chapter_id = chapterFilter
      const res = await client.get<WrongProblem[]>('/api/wrong-problems', { params })
      setItems(res.data)
    } catch {
      setItems([])
    } finally {
      setLoading(false)
    }
  }, [resolvedFilter, chapterFilter])

  useEffect(() => {
    fetch()
  }, [fetch])

  return (
    <div className="max-w-7xl mx-auto p-4">
      <h1 className="text-xl font-semibold mb-4">错题本</h1>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-3 mb-4 flex flex-wrap items-end gap-3">
        <div>
          <label className="block text-xs text-gray-500 mb-1">状态</label>
          <select
            value={resolvedFilter}
            onChange={(e) => setResolvedFilter(e.target.value as '' | 'true' | 'false')}
            className="px-2 py-1.5 border border-gray-300 rounded text-sm"
          >
            <option value="">全部</option>
            <option value="false">未解决</option>
            <option value="true">已解决</option>
          </select>
        </div>
        <div>
          <label className="block text-xs text-gray-500 mb-1">章节</label>
          <select
            value={chapterFilter}
            onChange={(e) =>
              setChapterFilter(e.target.value === '' ? '' : Number(e.target.value))
            }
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
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-4 py-2 text-left">题目</th>
              <th className="px-4 py-2 text-left">章节</th>
              <th className="px-4 py-2 text-left">难度</th>
              <th className="px-4 py-2 text-left">尝试</th>
              <th className="px-4 py-2 text-left">错误次数</th>
              <th className="px-4 py-2 text-left">最近状态</th>
              <th className="px-4 py-2 text-left">状态</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={7} className="px-4 py-8 text-center text-gray-400">
                  加载中...
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td colSpan={7} className="px-4 py-8 text-center text-gray-400">
                  暂无错题
                </td>
              </tr>
            ) : (
              items.map((w) => (
                <tr key={w.problem_id} className="border-t border-gray-100 hover:bg-gray-50">
                  <td className="px-4 py-2">
                    <Link
                      to={`/problems/${w.problem_id}`}
                      className="text-indigo-600 hover:underline"
                    >
                      {w.title}
                    </Link>
                  </td>
                  <td className="px-4 py-2 text-gray-600">{w.chapter_name || '-'}</td>
                  <td className="px-4 py-2">
                    <DifficultyBadge difficulty={w.difficulty} />
                  </td>
                  <td className="px-4 py-2 text-gray-600">{w.attempt_count}</td>
                  <td className="px-4 py-2 text-gray-600">{w.wrong_attempt_count}</td>
                  <td className="px-4 py-2">
                    {w.last_status ? <StatusBadge status={w.last_status} /> : '-'}
                  </td>
                  <td className="px-4 py-2">
                    {w.accepted ? (
                      <span className="text-green-600 text-xs">已解决</span>
                    ) : (
                      <span className="text-red-600 text-xs">未解决</span>
                    )}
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
