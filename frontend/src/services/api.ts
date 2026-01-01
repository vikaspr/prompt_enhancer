import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface PromptRequest {
  user_input: string
  files?: string[]
  constraints?: {
    target_llm?: string
    token_limit?: number
    tone?: string
    output_format?: string
    include_evaluation?: boolean
  }
  context_sources?: string[]
}

export interface PromptResponse {
  system_prompt: string
  developer_prompt: string
  user_prompt: string
  evaluation_prompt?: string
  metadata: {
    reasoning_strategy: string
    confidence: number
    context_health: number
    processing_time_ms?: number
    graph_node_count?: number
    graph_edge_count?: number
  }
  graph_structure?: any
}

export interface GraphStructure {
  nodes: Array<{
    id: string
    data: any
    labels: string[]
  }>
  edges: Array<{
    id: string
    source: string
    target: string
    type: string
    data: any
  }>
}

export const promptApi = {
  generate: async (request: PromptRequest): Promise<PromptResponse> => {
    const response = await api.post<PromptResponse>('/prompt/generate', request)
    return response.data
  },
  
  evaluate: async (responseText: string, sessionId: string) => {
    const response = await api.post('/prompt/evaluate', {
      response_text: responseText,
      session_id: sessionId,
    })
    return response.data
  },
  
  getSession: async (sessionId: string) => {
    const response = await api.get(`/prompt/session/${sessionId}`)
    return response.data
  },
}

export const graphApi = {
  getStructure: async (nodeIds?: string[]): Promise<GraphStructure> => {
    const params = nodeIds ? { node_ids: nodeIds } : {}
    const response = await api.get<GraphStructure>('/graph/structure', { params })
    return response.data
  },
  
  getNode: async (nodeId: string) => {
    const response = await api.get(`/graph/node/${nodeId}`)
    return response.data
  },
  
  getNodesByType: async (nodeType: string, limit = 100) => {
    const response = await api.get(`/graph/nodes/${nodeType}`, { params: { limit } })
    return response.data
  },
  
  updateNodeConfidence: async (nodeId: string, confidence: number) => {
    const response = await api.put(`/graph/node/${nodeId}/confidence`, { confidence })
    return response.data
  },
}

export default api

