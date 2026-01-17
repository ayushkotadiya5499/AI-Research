import { apiClient } from './client'
import type { MemoryStoreRequest, MemorySearchRequest } from '../types'

export async function storeMemory(request: MemoryStoreRequest): Promise<{
  success: boolean
  message: string
  data?: unknown
}> {
  return apiClient.post('/api/memory/store', request)
}

export async function searchMemory(request: MemorySearchRequest): Promise<{
  success: boolean
  message: string
  data?: { results: Array<{ content: string; relevance: number }> }
}> {
  return apiClient.post('/api/memory/search', request)
}

export async function getNamespaces(): Promise<{ namespaces: string[] }> {
  return apiClient.get('/api/memory/namespaces')
}

export async function clearNamespace(namespace: string): Promise<{ status: string }> {
  return apiClient.delete(`/api/memory/${namespace}`)
}
