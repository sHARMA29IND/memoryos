export type MemoryType =
  | "short_term" | "working" | "semantic"
  | "episodic" | "procedural" | "archived";

export type MemoryStatus = "active" | "decayed" | "archived" | "deleted";

export interface Memory {
  id: string;
  content: string;
  summary: string | null;
  memory_type: MemoryType;
  source: string;
  language: string;
  importance_score: number;
  confidence_score: number;
  access_count: number;
  reinforcement_count: number;
  status: MemoryStatus;
  tags: string[];
  entities: string[];
  session_id: string | null;
  agent_id: string | null;
  meta: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface RetrievedMemory {
  memory: Memory;
  score: number;
  retrieval_reason: string | null;
}

export interface RetrievalResponse {
  memories: RetrievedMemory[];
  total: number;
  strategy_used: string;
  latency_ms: number;
  explanation: string | null;
}

export interface ContextResponse {
  context: string;
  memories_used: string[];
  token_count: number;
  explanation: string | null;
  latency_ms: number;
}

export interface Analytics {
  total_memories: number;
  by_type: Record<string, number>;
  by_status: Record<string, number>;
  avg_importance: number;
  total_retrievals: number;
  avg_retrieval_latency_ms: number;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  organization_id: string;
  created_at: string;
}

export interface APIKey {
  id: string;
  name: string;
  key_prefix: string;
  scopes: string[];
  created_at: string;
}
