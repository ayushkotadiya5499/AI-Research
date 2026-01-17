// ============== Session Types ==============
export interface Session {
  id: string
  title: string
  is_archived: boolean
  created_at: string
  updated_at: string | null
  message_count?: number
}

// ============== Message Types ==============
export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
  citations?: Citation[]
  tool_calls?: ToolCallInfo[]
  isStreaming?: boolean
}

export interface Citation {
  ref: number
  type: 'code' | 'research' | 'memory'
  source: string
  content: string
}

export interface ToolCallInfo {
  server: string
  tool: string
  success: boolean
  latency_ms: number
}

// ============== Chat Types ==============
export interface ChatRequest {
  message: string
  session_id?: string
  stream?: boolean
}

export interface ChatResponse {
  session_id: string
  message_id: string
  response: string
  citations: Citation[]
  tool_calls: ToolCallInfo[]
  model?: string
  usage?: {
    prompt_tokens: number
    completion_tokens: number
    total_tokens: number
  }
}

// ============== Memory Types ==============
export interface Memory {
  id: string
  content: string
  namespace: string
  created_at: string
  relevance?: number
}

export interface MemoryStoreRequest {
  content: string
  namespace?: string
  metadata?: Record<string, unknown>
}

export interface MemorySearchRequest {
  query: string
  namespace?: string
  limit?: number
}

// ============== Stream Event Types ==============
export type StreamEvent =
  | { type: 'planning'; status: string; intent?: string }
  | { type: 'tool_call'; status: string; server: string; tool: string; latency_ms?: number }
  | { type: 'synthesis'; status: string }
  | { type: 'token'; content: string }
  | { type: 'done'; citations: Citation[]; tool_calls: ToolCallInfo[] }
  | { type: 'error'; error: string }

// ============== Health Types ==============
export interface HealthStatus {
  status: 'healthy' | 'degraded'
  servers: {
    grep_app: { available: boolean; connected: boolean }
    context7: { available: boolean; connected: boolean }
    exa: { available: boolean; connected: boolean }
  }
}

// ============== UI State Types ==============
export interface AppState {
  currentSessionId: string | null
  sessions: Session[]
  messages: Message[]
  isLoading: boolean
  isSidebarOpen: boolean
  isSourcesPanelOpen: boolean
  isMemoryPanelOpen: boolean
  currentCitations: Citation[]
  savedMemories: Memory[]
}
