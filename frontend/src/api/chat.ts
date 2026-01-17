import { apiClient } from './client'
import type { ChatRequest, ChatResponse, Message, StreamEvent } from '../types'

export async function sendMessage(request: ChatRequest): Promise<ChatResponse> {
  return apiClient.post<ChatResponse>('/api/chat', request)
}

export async function sendMessageStream(
  request: ChatRequest,
  onEvent: (event: StreamEvent) => void
): Promise<void> {
  return apiClient.stream('/api/chat/stream', request, onEvent as (event: unknown) => void)
}

export async function getMessages(
  sessionId: string,
  limit = 50,
  offset = 0
): Promise<{ session_id: string; messages: Message[]; total: number }> {
  return apiClient.get(`/api/chat/${sessionId}/messages?limit=${limit}&offset=${offset}`)
}

export function createWebSocket(
  sessionId: string,
  onMessage: (event: StreamEvent) => void,
  onError?: (error: Event) => void,
  onClose?: () => void
): WebSocket {
  const ws = new WebSocket(apiClient.getWebSocketUrl(`/api/chat/ws/${sessionId}`))

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch {
      // Skip invalid JSON
    }
  }

  ws.onerror = (error) => {
    onError?.(error)
  }

  ws.onclose = () => {
    onClose?.()
  }

  return ws
}
