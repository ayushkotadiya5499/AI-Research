import { useState, useCallback, useEffect } from 'react'
import { getSessions, createSession, deleteSession, updateSession } from '../api/sessions'
import type { Session } from '../types'

export function useSessions() {
  const [sessions, setSessions] = useState<Session[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadSessions = useCallback(async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await getSessions()
      setSessions(response.sessions)
    } catch (err) {
      setError('Failed to load sessions')
      console.error('Failed to load sessions:', err)
    } finally {
      setIsLoading(false)
    }
  }, [])

  const addSession = useCallback(async (title?: string): Promise<Session | null> => {
    try {
      const session = await createSession(title)
      setSessions(prev => [session, ...prev])
      return session
    } catch (err) {
      console.error('Failed to create session:', err)
      return null
    }
  }, [])

  const removeSession = useCallback(async (sessionId: string): Promise<boolean> => {
    try {
      await deleteSession(sessionId)
      setSessions(prev => prev.filter(s => s.id !== sessionId))
      return true
    } catch (err) {
      console.error('Failed to delete session:', err)
      return false
    }
  }, [])

  const renameSession = useCallback(async (sessionId: string, title: string): Promise<boolean> => {
    try {
      const updated = await updateSession(sessionId, { title })
      setSessions(prev => prev.map(s => (s.id === sessionId ? updated : s)))
      return true
    } catch (err) {
      console.error('Failed to rename session:', err)
      return false
    }
  }, [])

  // Load sessions on mount
  useEffect(() => {
    loadSessions()
  }, [loadSessions])

  return {
    sessions,
    isLoading,
    error,
    loadSessions,
    addSession,
    removeSession,
    renameSession,
  }
}
