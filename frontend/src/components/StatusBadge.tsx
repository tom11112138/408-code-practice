import type { SubmissionStatus } from '../api/types'

// 状态对应的颜色与中文标签
const STATUS_MAP: Record<SubmissionStatus, { label: string; className: string }> = {
  PENDING: { label: '等待中', className: 'bg-slate-200 text-slate-700' },
  COMPILING: { label: '编译中', className: 'bg-slate-300 text-slate-800' },
  RUNNING: { label: '运行中', className: 'bg-slate-300 text-slate-800' },
  ACCEPTED: { label: '通过', className: 'bg-green-100 text-green-700' },
  WRONG_ANSWER: { label: '答案错误', className: 'bg-red-100 text-red-700' },
  COMPILATION_ERROR: { label: '编译错误', className: 'bg-orange-100 text-orange-700' },
  RUNTIME_ERROR: { label: '运行错误', className: 'bg-purple-100 text-purple-700' },
  TIME_LIMIT_EXCEEDED: { label: '超时', className: 'bg-yellow-100 text-yellow-700' },
  MEMORY_LIMIT_EXCEEDED: { label: '超内存', className: 'bg-yellow-100 text-yellow-700' },
  OUTPUT_LIMIT_EXCEEDED: { label: '输出超限', className: 'bg-yellow-100 text-yellow-700' },
  SYSTEM_ERROR: { label: '系统错误', className: 'bg-gray-300 text-gray-800' },
  AI_REVIEWING: { label: 'AI 评审中', className: 'bg-blue-100 text-blue-700' },
  AI_ACCEPTED: { label: 'AI 评审通过', className: 'bg-green-100 text-green-700' },
  AI_NEEDS_IMPROVEMENT: { label: '需要优化', className: 'bg-yellow-100 text-yellow-700' },
  AI_REJECTED: { label: '答案有误', className: 'bg-red-100 text-red-700' },
  AI_ERROR: { label: 'AI 服务错误', className: 'bg-gray-300 text-gray-800' },
}

export default function StatusBadge({ status }: { status: SubmissionStatus }) {
  const info = STATUS_MAP[status] || { label: status, className: 'bg-gray-100 text-gray-700' }
  return (
    <span
      className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${info.className}`}
    >
      {info.label}
    </span>
  )
}

// 难度徽章
export function DifficultyBadge({ difficulty }: { difficulty: 'easy' | 'medium' | 'hard' }) {
  const map = {
    easy: { label: '简单', className: 'bg-green-100 text-green-700' },
    medium: { label: '中等', className: 'bg-yellow-100 text-yellow-700' },
    hard: { label: '困难', className: 'bg-red-100 text-red-700' },
  }
  const info = map[difficulty]
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${info.className}`}>
      {info.label}
    </span>
  )
}
