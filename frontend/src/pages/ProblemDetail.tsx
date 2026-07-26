import { useEffect, useState, useRef, useCallback } from 'react'
import { useParams, Link } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import client from '../api/client'
import type {
  Problem,
  UserTemplate,
  Language,
  SubmissionDetail,
  SubmissionStatus,
} from '../api/types'
import StatusBadge from '../components/StatusBadge'
import { DifficultyBadge } from '../components/StatusBadge'

// 难度映射
const DIFFICULTY_LABEL: Record<string, string> = {
  easy: '简单',
  medium: '中等',
  hard: '困难',
}

export default function ProblemDetail() {
  const { id } = useParams<{ id: string }>()
  const problemId = Number(id)

  const [problem, setProblem] = useState<Problem | null>(null)
  const [template, setTemplate] = useState<UserTemplate | null>(null)
  const [language, setLanguage] = useState<Language>('c')
  const [code, setCode] = useState('')
  const [fontSize, setFontSize] = useState(14)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<SubmissionDetail | null>(null)
  const [savingDraft, setSavingDraft] = useState(false)
  const [draftSaved, setDraftSaved] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  // 分栏宽度
  const [leftWidth, setLeftWidth] = useState(45) // 百分比
  const draggingRef = useRef(false)

  // 草稿自动保存定时器
  const draftTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const codeRef = useRef('')
  const languageRef = useRef<Language>('c')
  codeRef.current = code
  languageRef.current = language

  // 加载题目
  useEffect(() => {
    setLoading(true)
    client
      .get(`/api/problems/${problemId}`)
      .then((res) => setProblem(res.data))
      .catch(() => setError('加载题目失败'))
      .finally(() => setLoading(false))
  }, [problemId])

  // 加载草稿与模板（语言切换时）
  const loadLanguageData = useCallback(
    async (lang: Language) => {
      try {
        // 并行获取模板和草稿
        const [tplRes, draftRes] = await Promise.all([
          client.get<UserTemplate>(`/api/problems/${problemId}/template`, {
            params: { language: lang },
          }),
          client.get<{ source_code: string; found: boolean }>(
            `/api/problems/${problemId}/draft`,
            { params: { language: lang } },
          ),
        ])
        setTemplate(tplRes.data)
        if (draftRes.data.found && draftRes.data.source_code) {
          setCode(draftRes.data.source_code)
        } else {
          // 没有草稿则使用 starter_code
          setCode(tplRes.data.starter_code || '')
        }
      } catch {
        // 模板可能未配置，清空
        setTemplate(null)
        setCode('')
      }
    },
    [problemId],
  )

  useEffect(() => {
    loadLanguageData(language)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [language, problemId])

  // 保存草稿
  const saveDraft = useCallback(
    async (lang?: Language, source?: string) => {
      const useLang = lang || languageRef.current
      const useCode = source !== undefined ? source : codeRef.current
      if (!useCode) return
      setSavingDraft(true)
      try {
        await client.put(`/api/problems/${problemId}/draft`, {
          language: useLang,
          source_code: useCode,
        })
        const time = new Date().toLocaleTimeString('zh-CN', { hour12: false })
        setDraftSaved(time)
      } catch {
        // 静默失败
      } finally {
        setSavingDraft(false)
      }
    },
    [problemId],
  )

  // 代码变化 + 自动保存（停止输入 1 秒后）
  const handleCodeChange = (value: string | undefined) => {
    const v = value || ''
    setCode(v)
    if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
    draftTimerRef.current = setTimeout(() => {
      saveDraft(languageRef.current, v)
    }, 1000)
  }

  // 切换语言：先保存当前草稿
  const handleSwitchLanguage = async (lang: Language) => {
    if (lang === language) return
    // 先保存当前
    if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
    await saveDraft(language, code)
    setLanguage(lang)
  }

  // 卸载时清理
  useEffect(() => {
    return () => {
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
    }
  }, [])

  // 运行
  const handleRun = async () => {
    if (!code.trim()) return
    if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
    await saveDraft(language, code)
    setRunning(true)
    setResult(null)
    try {
      const res = await client.post<SubmissionDetail>(
        `/api/problems/${problemId}/run`,
        { language, source_code: code },
      )
      setResult(res.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || '运行失败')
    } finally {
      setRunning(false)
    }
  }

  // 提交
  const handleSubmit = async () => {
    if (!code.trim()) return
    if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
    await saveDraft(language, code)
    setSubmitting(true)
    setResult(null)
    try {
      const res = await client.post<SubmissionDetail>(
        `/api/problems/${problemId}/submit`,
        { language, source_code: code },
      )
      setResult(res.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || '提交失败')
    } finally {
      setSubmitting(false)
    }
  }

  // 重置代码
  const handleReset = () => {
    if (template?.starter_code && confirm('确定要重置为初始代码吗？')) {
      setCode(template.starter_code)
    }
  }

  // Monaco 编辑器挂载：绑定快捷键
  const handleEditorMount = (editor: any, monaco: any) => {
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, () => {
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current)
      saveDraft(languageRef.current, codeRef.current)
    })
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => {
      handleRun()
    })
  }

  // 拖动分隔条
  useEffect(() => {
    const handleMove = (e: MouseEvent) => {
      if (!draggingRef.current) return
      const container = document.getElementById('split-container')
      if (!container) return
      const rect = container.getBoundingClientRect()
      const percent = ((e.clientX - rect.left) / rect.width) * 100
      if (percent > 20 && percent < 80) setLeftWidth(percent)
    }
    const handleUp = () => {
      draggingRef.current = false
      document.body.style.cursor = ''
    }
    window.addEventListener('mousemove', handleMove)
    window.addEventListener('mouseup', handleUp)
    return () => {
      window.removeEventListener('mousemove', handleMove)
      window.removeEventListener('mouseup', handleUp)
    }
  }, [])

  if (loading) {
    return <div className="p-8 text-center text-gray-500">加载中...</div>
  }
  if (!problem) {
    return (
      <div className="p-8 text-center">
        <p className="text-gray-500 mb-2">题目不存在或加载失败</p>
        <Link to="/" className="text-indigo-600 hover:underline">
          返回列表
        </Link>
      </div>
    )
  }

  return (
    <div className="h-[calc(100vh-3.5rem)] flex flex-col">
      {/* 顶部题目标题条 */}
      <div className="bg-white border-b border-gray-200 px-4 py-2 flex items-center gap-3">
        <Link to="/" className="text-sm text-gray-500 hover:text-indigo-600">
          ← 返回
        </Link>
        <h1 className="font-semibold text-gray-800 flex-1 truncate">
          {problem.id}. {problem.title}
        </h1>
        <DifficultyBadge difficulty={problem.difficulty} />
        {problem.chapter_name && (
          <span className="text-xs text-gray-500">{problem.chapter_name}</span>
        )}
        {problem.source_year && (
          <span className="text-xs text-gray-500">{problem.source_year}年</span>
        )}
      </div>

      {/* 错误提示 */}
      {error && (
        <div className="bg-red-50 text-red-600 text-sm px-4 py-2 border-b border-red-200 flex justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="text-red-400">
            ×
          </button>
        </div>
      )}

      <div id="split-container" className="flex-1 flex overflow-hidden">
        {/* 左侧题目描述 */}
        <div
          style={{ width: `${leftWidth}%` }}
          className="overflow-auto bg-white border-r border-gray-200 p-4"
        >
          <div className="prose prose-sm max-w-none">
            {problem.image_path && (
              <div className="mb-4">
                <img
                  src={problem.image_path}
                  alt="题目图片"
                  className="max-w-full border border-gray-200 rounded"
                />
              </div>
            )}
            {problem.description && (
              <div className="mb-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-1">题目描述</h3>
                <pre className="whitespace-pre-wrap text-sm text-gray-700 bg-gray-50 p-3 rounded border border-gray-100">
                  {problem.description}
                </pre>
              </div>
            )}
            {template?.function_declaration && (
              <div className="mb-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-1">函数声明</h3>
                <pre className="whitespace-pre-wrap text-sm text-gray-800 bg-gray-900 text-gray-100 p-3 rounded">
                  {template.function_declaration}
                </pre>
              </div>
            )}
            {template?.public_header_code && (
              <div className="mb-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-1">公开头文件</h3>
                <pre className="whitespace-pre-wrap text-xs text-gray-800 bg-gray-900 text-gray-100 p-3 rounded">
                  {template.public_header_code}
                </pre>
              </div>
            )}
            <div className="grid grid-cols-2 gap-2 text-xs text-gray-600 mt-4">
              <div>时间限制：{problem.time_limit_ms} ms</div>
              <div>内存限制：{problem.memory_limit_mb} MB</div>
              <div>难度：{DIFFICULTY_LABEL[problem.difficulty]}</div>
              <div>编译标准：{template?.compiler_standard || '-'}</div>
            </div>
          </div>
        </div>

        {/* 拖动分隔条 */}
        <div
          onMouseDown={() => {
            draggingRef.current = true
            document.body.style.cursor = 'col-resize'
          }}
          className="w-1 bg-gray-200 hover:bg-indigo-400 cursor-col-resize flex-shrink-0"
        />

        {/* 右侧编辑器与结果 */}
        <div style={{ width: `${100 - leftWidth}%` }} className="flex flex-col overflow-hidden">
          {/* 编辑器工具栏 */}
          <div className="bg-gray-800 text-white px-3 py-1.5 flex items-center gap-2 text-sm">
            <div className="flex bg-gray-700 rounded overflow-hidden">
              {(['c', 'cpp'] as Language[]).map((lang) => (
                <button
                  key={lang}
                  onClick={() => handleSwitchLanguage(lang)}
                  className={`px-3 py-1 ${
                    language === lang ? 'bg-indigo-600' : 'hover:bg-gray-600'
                  }`}
                >
                  {lang === 'c' ? 'C' : 'C++'}
                </button>
              ))}
            </div>
            <button
              onClick={() => setFontSize((f) => Math.max(10, f - 1))}
              className="px-2 py-1 hover:bg-gray-700 rounded text-xs"
              title="缩小字体"
            >
              A-
            </button>
            <span className="text-xs text-gray-300">{fontSize}</span>
            <button
              onClick={() => setFontSize((f) => Math.min(24, f + 1))}
              className="px-2 py-1 hover:bg-gray-700 rounded text-xs"
              title="放大字体"
            >
              A+
            </button>
            <button
              onClick={handleReset}
              className="px-2 py-1 hover:bg-gray-700 rounded text-xs"
              title="重置为初始代码"
            >
              重置
            </button>
            <div className="flex-1" />
            {savingDraft && <span className="text-xs text-gray-400">保存中...</span>}
            {draftSaved && !savingDraft && (
              <span className="text-xs text-gray-400">已保存 {draftSaved}</span>
            )}
            <button
              onClick={handleRun}
              disabled={running || submitting}
              className="px-3 py-1 bg-emerald-600 hover:bg-emerald-700 rounded text-xs disabled:opacity-50"
              title="Ctrl+Enter"
            >
              {running ? '运行中...' : '运行'}
            </button>
            <button
              onClick={handleSubmit}
              disabled={submitting || running}
              className="px-3 py-1 bg-indigo-600 hover:bg-indigo-700 rounded text-xs disabled:opacity-50"
            >
              {submitting ? '提交中...' : '提交'}
            </button>
          </div>

          {/* Monaco 编辑器 */}
          <div className="flex-1 min-h-0">
            <Editor
              height="100%"
              language={language === 'c' ? 'c' : 'cpp'}
              theme="vs-dark"
              value={code}
              onChange={handleCodeChange}
              onMount={handleEditorMount}
              options={{
                minimap: { enabled: false },
                fontSize,
                tabSize: 4,
                automaticLayout: true,
                scrollBeyondLastLine: false,
                autoIndent: 'advanced',
                tabFocusMode: false,
                insertSpaces: false,
              }}
            />
          </div>

          {/* 结果区 */}
          {result && (
            <div className="bg-gray-50 border-t border-gray-300 max-h-[40%] overflow-auto p-3 text-sm">
              <div className="flex items-center gap-3 mb-2">
                <span className="font-semibold">结果：</span>
                <StatusBadge status={result.status} />
                <span className="text-gray-600">
                  通过 {result.passed_count} / {result.total_count}
                </span>
                {result.execution_time_ms != null && (
                  <span className="text-gray-600">耗时 {result.execution_time_ms} ms</span>
                )}
                <span className="text-gray-500 text-xs">
                  {result.is_run_only ? '（仅运行）' : '（提交）'}
                </span>
              </div>

              {result.compile_output && (
                <div className="mb-2">
                  <div className="text-xs text-gray-500 mb-1">编译信息</div>
                  <pre className="bg-gray-900 text-gray-100 p-2 rounded text-xs overflow-auto max-h-40">
                    {result.compile_output}
                  </pre>
                </div>
              )}

              {result.runtime_output && (
                <div className="mb-2">
                  <div className="text-xs text-gray-500 mb-1">运行输出</div>
                  <pre className="bg-gray-900 text-gray-100 p-2 rounded text-xs overflow-auto max-h-40">
                    {result.runtime_output}
                  </pre>
                </div>
              )}

              {result.case_results && result.case_results.length > 0 && (
                <div>
                  <div className="text-xs text-gray-500 mb-1">测试点结果</div>
                  <table className="w-full text-xs">
                    <thead className="text-gray-600">
                      <tr>
                        <th className="text-left py-1">编号</th>
                        <th className="text-left py-1">名称</th>
                        <th className="text-left py-1">状态</th>
                        <th className="text-left py-1">耗时</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.case_results.map((c, i) => (
                        <tr key={i} className="border-t border-gray-200">
                          <td className="py-1">{c.case_id}</td>
                          <td className="py-1">{c.name || '-'}</td>
                          <td className="py-1">
                            <StatusBadge status={c.status as SubmissionStatus} />
                          </td>
                          <td className="py-1">
                            {c.execution_time_ms != null ? `${c.execution_time_ms} ms` : '-'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
