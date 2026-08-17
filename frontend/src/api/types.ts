// 全部 API 相关的 TypeScript 类型定义

// ===== 枚举类型 =====
export type SubmissionStatus =
  | 'PENDING'
  | 'COMPILING'
  | 'RUNNING'
  | 'ACCEPTED'
  | 'WRONG_ANSWER'
  | 'COMPILATION_ERROR'
  | 'RUNTIME_ERROR'
  | 'TIME_LIMIT_EXCEEDED'
  | 'MEMORY_LIMIT_EXCEEDED'
  | 'OUTPUT_LIMIT_EXCEEDED'
  | 'SYSTEM_ERROR'
  | 'AI_REVIEWING'
  | 'AI_ACCEPTED'
  | 'AI_NEEDS_IMPROVEMENT'
  | 'AI_REJECTED'
  | 'AI_ERROR'

export type Difficulty = 'easy' | 'medium' | 'hard'

export type Language = 'c' | 'cpp'

export type UserRole = 'admin' | 'user'

// ===== 认证 =====
export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  role: UserRole
  username: string
}

export interface RegisterRequest {
  username: string
  password: string
  email?: string
}

export interface UserResponse {
  id: number
  username: string
  email: string | null
  role: UserRole
  is_active: boolean
  created_at: string
}

export interface ChangePasswordRequest {
  old_password: string
  new_password: string
}

// ===== 章节 =====
export interface Chapter {
  id: number
  name: string
  sort_order: number
  enabled: boolean
  created_at: string
  updated_at: string
}

export interface ChapterCreate {
  name: string
  sort_order: number
  enabled: boolean
}

export interface ChapterUpdate {
  name?: string
  sort_order?: number
  enabled?: boolean
}

// ===== 题目 =====
export interface ProblemTemplateBrief {
  id: number
  language: Language
  compiler_standard: string
  enabled: boolean
}

export interface Problem {
  id: number
  title: string
  description: string | null
  image_path: string | null
  source_year: number | null
  source_number: number | null
  chapter_id: number | null
  chapter_name: string | null
  difficulty: Difficulty
  time_limit_ms: number
  memory_limit_mb: number
  enabled: boolean
  created_at: string
  updated_at: string
  templates: ProblemTemplateBrief[]
}

export interface ProblemListResponse {
  items: Problem[]
  total: number
  page: number
  page_size: number
}

export interface ProblemCreate {
  title: string
  description: string | null
  image_path?: string | null
  source_year?: number | null
  source_number?: number | null
  chapter_id?: number | null
  difficulty: Difficulty
  time_limit_ms: number
  memory_limit_mb: number
  enabled: boolean
}

export interface ProblemUpdate {
  title?: string
  description?: string | null
  image_path?: string | null
  source_year?: number | null
  source_number?: number | null
  chapter_id?: number | null
  difficulty?: Difficulty
  time_limit_ms?: number
  memory_limit_mb?: number
  enabled?: boolean
}

// 题目列表项（含做题状态）
export interface ProblemListItem extends Problem {
  // 用户做题状态（由后端统计接口附带，若后端未提供则为 undefined）
  user_status?: 'accepted' | 'wrong' | 'unattempted'
}

// ===== 模板 =====
export interface ProblemTemplate {
  id: number
  problem_id: number
  language: Language
  public_header_code: string
  internal_header_code: string
  function_declaration: string
  starter_code: string
  reference_solution: string
  optimal_time_complexity: string
  optimal_space_complexity: string
  evaluation_criteria: string
  compiler_standard: string
  enabled: boolean
  created_at: string
  updated_at: string
}

export interface ProblemTemplateCreate {
  language: Language
  public_header_code: string
  internal_header_code?: string
  function_declaration: string
  starter_code: string
  reference_solution: string
  optimal_time_complexity: string
  optimal_space_complexity: string
  evaluation_criteria: string
  compiler_standard?: string
  enabled: boolean
}

export interface ProblemTemplateUpdate {
  language?: Language
  public_header_code?: string
  internal_header_code?: string
  function_declaration?: string
  starter_code?: string
  reference_solution?: string
  optimal_time_complexity?: string
  optimal_space_complexity?: string
  evaluation_criteria?: string
  compiler_standard?: string
  enabled?: boolean
}

// 用户获取的模板（不含标准答案和内部评审规则）
export interface UserTemplate {
  id: number
  problem_id: number
  language: Language
  public_header_code: string
  function_declaration: string
  starter_code: string
  compiler_standard: string
}

// ===== 图片与切片 =====
export interface ImageUploadResponse {
  path: string
  width: number
  height: number
  url: string
}

export interface ProblemSlice {
  id: number
  source_image_path: string
  cropped_image_path: string
  original_width: number
  original_height: number
  x: number
  y: number
  width: number
  height: number
  created_at: string
}

export interface ProblemSliceCreate {
  source_image_path: string
  original_width: number
  original_height: number
  x: number
  y: number
  width: number
  height: number
}

// ===== 草稿 =====
export interface DraftResponse {
  source_code: string
  found: boolean
}

export interface DraftUpdate {
  language: Language
  source_code: string
}

// ===== AI 静态评审 =====
export interface SubmissionDetail {
  id: number
  user_id: number
  problem_id: number
  problem_title: string
  problem_template_id: number
  language: Language
  source_code: string
  status: SubmissionStatus
  review_score: number | null
  review: AIReview | null
  ai_model: string
  ai_error: string
  created_at: string
}

export interface SubmissionBrief {
  id: number
  problem_id: number
  problem_title: string
  language: Language
  status: SubmissionStatus
  review_score: number | null
  created_at: string
}

export interface AIReview {
  verdict: 'PASS' | 'NEEDS_IMPROVEMENT' | 'FAIL'
  score: number
  syntax_valid: boolean
  requirements_met: boolean
  logic_correct: boolean
  time_complexity: string
  time_optimal: boolean
  space_complexity: string
  space_optimal: boolean
  summary: string
  issues: string[]
  suggestions: string[]
  edge_cases: string[]
  confidence: number
}

export interface RunSubmitRequest {
  language: Language
  source_code: string
}

// ===== 错题 =====
export interface WrongProblem {
  problem_id: number
  title: string
  chapter_id: number | null
  chapter_name: string | null
  difficulty: Difficulty
  attempt_count: number
  wrong_attempt_count: number
  accepted: boolean
  last_status: SubmissionStatus | null
  last_submission_id: number | null
  updated_at: string
}

// ===== 健康 =====
export interface HealthResponse {
  status: string
  database: string
  ai_review: string
  ai_model: string
}
