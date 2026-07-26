import { useEffect, useState, FormEvent } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import client from '../../api/client'
import type { Chapter, Problem, Difficulty, ProblemCreate } from '../../api/types'

export default function ProblemEdit() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const isNew = id === 'new' || !id
  const problemId = id ? Number(id) : null

  const [chapters, setChapters] = useState<Chapter[]>([])
  const [form, setForm] = useState<ProblemCreate>({
    title: '',
    description: '',
    image_path: '',
    source_year: null,
    source_number: null,
    chapter_id: null,
    difficulty: 'medium',
    time_limit_ms: 1000,
    memory_limit_mb: 256,
    enabled: true,
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)

  useEffect(() => {
    client.get('/api/chapters').then((r) => setChapters(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (isNew || !problemId) return
    setLoading(true)
    client
      .get<Problem>(`/api/problems/${problemId}`)
      .then((res) => {
        const p = res.data
        setForm({
          title: p.title,
          description: p.description || '',
          image_path: p.image_path || '',
          source_year: p.source_year,
          source_number: p.source_number,
          chapter_id: p.chapter_id,
          difficulty: p.difficulty,
          time_limit_ms: p.time_limit_ms,
          memory_limit_mb: p.memory_limit_mb,
          enabled: p.enabled,
        })
      })
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
  }, [isNew, problemId])

  const handleUploadImage = async () => {
    if (!imageFile) return
    setUploading(true)
    try {
      const fd = new FormData()
      fd.append('file', imageFile)
      const res = await client.post<{ path: string; url: string }>('/api/admin/images/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setForm((f) => ({ ...f, image_path: res.data.path }))
    } catch (err: any) {
      setError(err.response?.data?.detail || '图片上传失败')
    } finally {
      setUploading(false)
    }
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    try {
      if (isNew) {
        const res = await client.post<Problem>('/api/admin/problems', form)
        navigate(`/admin/problems/${res.data.id}/templates`)
      } else if (problemId) {
        await client.put(`/api/admin/problems/${problemId}`, form)
        navigate('/admin/problems')
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || '保存失败')
    }
  }

  if (loading) return <div className="p-8 text-center text-gray-500">加载中...</div>

  return (
    <div className="p-4 max-w-3xl">
      <h1 className="text-xl font-semibold mb-4">{isNew ? '新建题目' : '编辑题目'}</h1>
      {error && (
        <div className="mb-3 text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
          {error}
        </div>
      )}
      <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 space-y-3">
        <div>
          <label className="block text-xs text-gray-500 mb-1">标题 *</label>
          <input
            type="text"
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
          />
        </div>

        <div>
          <label className="block text-xs text-gray-500 mb-1">题目描述</label>
          <textarea
            value={form.description || ''}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            rows={6}
            className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm font-mono"
          />
        </div>

        <div>
          <label className="block text-xs text-gray-500 mb-1">题目图片</label>
          <div className="flex items-center gap-2">
            <input
              type="file"
              accept="image/*"
              onChange={(e) => setImageFile(e.target.files?.[0] || null)}
              className="text-sm flex-1"
            />
            <button
              type="button"
              onClick={handleUploadImage}
              disabled={!imageFile || uploading}
              className="px-3 py-1 text-sm bg-gray-600 text-white rounded disabled:opacity-50"
            >
              {uploading ? '上传中...' : '上传'}
            </button>
          </div>
          {form.image_path && (
            <div className="mt-2">
              <img src={form.image_path} alt="题目" className="max-h-40 border border-gray-200 rounded" />
              <div className="text-xs text-gray-400 mt-1 break-all">{form.image_path}</div>
              <button
                type="button"
                onClick={() => setForm({ ...form, image_path: '' })}
                className="text-xs text-red-600 hover:underline"
              >
                移除图片
              </button>
            </div>
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs text-gray-500 mb-1">章节</label>
            <select
              value={form.chapter_id ?? ''}
              onChange={(e) =>
                setForm({ ...form, chapter_id: e.target.value === '' ? null : Number(e.target.value) })
              }
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            >
              <option value="">无</option>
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
              value={form.difficulty}
              onChange={(e) => setForm({ ...form, difficulty: e.target.value as Difficulty })}
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            >
              <option value="easy">简单</option>
              <option value="medium">中等</option>
              <option value="hard">困难</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">年份</label>
            <input
              type="number"
              value={form.source_year ?? ''}
              onChange={(e) =>
                setForm({ ...form, source_year: e.target.value === '' ? null : Number(e.target.value) })
              }
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">题号</label>
            <input
              type="number"
              value={form.source_number ?? ''}
              onChange={(e) =>
                setForm({ ...form, source_number: e.target.value === '' ? null : Number(e.target.value) })
              }
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">时间限制 (ms)</label>
            <input
              type="number"
              required
              value={form.time_limit_ms}
              onChange={(e) => setForm({ ...form, time_limit_ms: Number(e.target.value) })}
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-500 mb-1">内存限制 (MB)</label>
            <input
              type="number"
              required
              value={form.memory_limit_mb}
              onChange={(e) => setForm({ ...form, memory_limit_mb: Number(e.target.value) })}
              className="w-full px-2 py-1.5 border border-gray-300 rounded text-sm"
            />
          </div>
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

        <div className="flex gap-2 pt-2">
          <button
            type="submit"
            className="px-4 py-1.5 bg-indigo-600 text-white rounded text-sm hover:bg-indigo-700"
          >
            保存
          </button>
          <button
            type="button"
            onClick={() => navigate('/admin/problems')}
            className="px-4 py-1.5 border border-gray-300 rounded text-sm hover:bg-gray-50"
          >
            取消
          </button>
        </div>
      </form>
    </div>
  )
}
