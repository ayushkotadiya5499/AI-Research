import { useState, useCallback } from 'react'
import { storeMemory, searchMemory } from '../api/memory'
import type { Memory } from '../types'

export function useMemory() {
  const [memories, setMemories] = useState<Memory[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const saveMemory = useCallback(async (content: string, namespace = 'default'): Promise<boolean> => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await storeMemory({ content, namespace })
      if (response.success) {
        // Add to local state
        setMemories(prev => [
          {
            id: Date.now().toString(),
            content,
            namespace,
            created_at: new Date().toISOString(),
          },
          ...prev,
        ])
        return true
      }
      setError(response.message)
      return false
    } catch (err) {
      setError('Failed to save memory')
      console.error('Failed to save memory:', err)
      return false
    } finally {
      setIsLoading(false)
    }
  }, [])

  const search = useCallback(async (query: string, namespace = 'default'): Promise<Memory[]> => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await searchMemory({ query, namespace, limit: 10 })
      if (response.success && response.data?.results) {
        const searchResults: Memory[] = response.data.results.map((r, i) => ({
          id: `search-${i}`,
          content: r.content,
          namespace,
          created_at: new Date().toISOString(),
          relevance: r.relevance,
        }))
        setMemories(searchResults)
        return searchResults
      }
      return []
    } catch (err) {
      setError('Failed to search memories')
      console.error('Failed to search memories:', err)
      return []
    } finally {
      setIsLoading(false)
    }
  }, [])

  const clearMemories = useCallback(() => {
    setMemories([])
  }, [])

  return {
    memories,
    isLoading,
    error,
    saveMemory,
    search,
    clearMemories,
  }
}
