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

export type Difficulty = 'easy' | 'medium' | 'hard'

export type TestCaseCategory =
  | 'normal'
  | 'empty'
  | 'single'
  | 'duplicate'
  | 'boundary'
  | 'large'
  | 'special'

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
  judge_code: string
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
  judge_code: string
  compiler_standard?: string
  enabled: boolean
}

export interface ProblemTemplateUpdate {
  language?: Language
  public_header_code?: string
  internal_header_code?: string
  function_declaration?: string
  starter_code?: string
  judge_code?: string
  compiler_standard?: string
  enabled?: boolean
}

// 用户获取的模板（不含 judge_code）
export interface UserTemplate {
  id: number
  problem_id: number
  language: Language
  public_header_code: string
  function_declaration: string
  starter_code: string
  compiler_standard: string
}

// ===== 测试点 =====
export interface TestCase {
  id: number
  problem_template_id: number
  name: string
  case_id: number
  is_public: boolean
  category: TestCaseCategory
  score: number
  sort_order: number
  enabled: boolean
  created_at: string
}

export interface TestCaseCreate {
  name: string
  case_id: number
  is_public: boolean
  category: TestCaseCategory
  score: number
  sort_order: number
  enabled: boolean
}

export interface TestCaseUpdate {
  name?: string
  case_id?: number
  is_public?: boolean
  category?: TestCaseCategory
  score?: number
  sort_order?: number
  enabled?: boolean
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

// ===== 判题 =====
export interface CaseResult {
  id: number
  test_case_id: number
  case_id: number | null
  name?: string
  category?: TestCaseCategory
  is_public?: boolean
  status: SubmissionStatus
  execution_time_ms: number
  exit_code: number
  output: string
  error_message: string
}

export interface SubmissionDetail {
  id: number
  user_id: number
  problem_id: number
  problem_title: string
  problem_template_id: number | null
  language: Language
  source_code: string
  status: SubmissionStatus
  compile_output: string | null
  runtime_output: string | null
  execution_time_ms: number | null
  passed_count: number
  total_count: number
  is_run_only: boolean
  created_at: string
  case_results: CaseResult[]
}

export interface SubmissionBrief {
  id: number
  problem_id: number
  problem_title: string
  language: Language
  status: SubmissionStatus
  passed_count: number
  total_count: number
  execution_time_ms: number | null
  is_run_only: boolean
  created_at: string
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
  judge: string
}
