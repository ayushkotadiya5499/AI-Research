import { apiClient } from './client'
import type { Session } from '../types'

export async function getSessions(
  limit = 20,
  offset = 0,
  includeArchived = false
): Promise<{ sessions: Session[]; total: number }> {
  return apiClient.get(
    `/api/sessions?limit=${limit}&offset=${offset}&include_archived=${includeArchived}`
  )
}

export async function createSession(title?: string): Promise<Session> {
  return apiClient.post<Session>('/api/sessions', { title })
}

export async function getSession(sessionId: string): Promise<Session> {
  return apiClient.get<Session>(`/api/sessions/${sessionId}`)
}

export async function updateSession(
  sessionId: string,
  data: { title?: string; is_archived?: boolean }
): Promise<Session> {
  return apiClient.patch<Session>(`/api/sessions/${sessionId}`, data)
}

export async function deleteSession(sessionId: string): Promise<{ status: string }> {
  return apiClient.delete(`/api/sessions/${sessionId}`)
}

export async function archiveSession(sessionId: string): Promise<{ status: string }> {
  return apiClient.post(`/api/sessions/${sessionId}/archive`)
}
