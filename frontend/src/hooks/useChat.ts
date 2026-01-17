import { useState, useCallback, useRef } from 'react'
import { sendMessageStream, getMessages } from '../api/chat'
import type { Message, Citation, ToolCallInfo, StreamEvent } from '../types'
import { generateId } from '../utils/helpers'

export function useChat(sessionId: string | null) {
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [currentCitations, setCurrentCitations] = useState<Citation[]>([])
  const [currentToolCalls, setCurrentToolCalls] = useState<ToolCallInfo[]>([])
  const [streamingStatus, setStreamingStatus] = useState<string>('')
  const abortControllerRef = useRef<AbortController | null>(null)

  const loadMessages = useCallback(async (sid: string) => {
    try {
      const response = await getMessages(sid)
      setMessages(response.messages)
    } catch (error) {
      console.error('Failed to load messages:', error)
    }
  }, [])

  const sendMessage = useCallback(async (content: string): Promise<string | null> => {
    if (!content.trim() || isLoading) return null

    // Add user message immediately
    const userMessage: Message = {
      id: generateId(),
      role: 'user',
      content: content.trim(),
      created_at: new Date().toISOString(),
    }
    setMessages(prev => [...prev, userMessage])

    // Add placeholder assistant message
    const assistantId = generateId()
    const assistantMessage: Message = {
      id: assistantId,
      role: 'assistant',
      content: '',
      created_at: new Date().toISOString(),
      isStreaming: true,
    }
    setMessages(prev => [...prev, assistantMessage])

    setIsLoading(true)
    setCurrentCitations([])
    setCurrentToolCalls([])
    setStreamingStatus('Planning...')

    let finalSessionId = sessionId

    try {
      await sendMessageStream(
        {
          message: content.trim(),
          session_id: sessionId || undefined,
          stream: true,
        },
        (event: StreamEvent) => {
          switch (event.type) {
            case 'planning':
              if (event.intent) {
                setStreamingStatus(`Intent: ${event.intent}`)
              } else {
                setStreamingStatus('Planning...')
              }
              break

            case 'tool_call':
              if (event.status === 'executing') {
                setStreamingStatus(`Calling ${event.server}.${event.tool}...`)
              } else {
                setCurrentToolCalls(prev => [
                  ...prev,
                  {
                    server: event.server,
                    tool: event.tool,
                    success: event.status === 'completed',
                    latency_ms: event.latency_ms || 0,
                  },
                ])
              }
              break

            case 'synthesis':
              setStreamingStatus('Generating response...')
              break

            case 'token':
              setMessages(prev =>
                prev.map(msg =>
                  msg.id === assistantId
                    ? { ...msg, content: msg.content + event.content }
                    : msg
                )
              )
              setStreamingStatus('')
              break

            case 'done':
              setMessages(prev =>
                prev.map(msg =>
                  msg.id === assistantId
                    ? {
                        ...msg,
                        isStreaming: false,
                        citations: event.citations,
                        tool_calls: event.tool_calls,
                      }
                    : msg
                )
              )
              setCurrentCitations(event.citations)
              setCurrentToolCalls(event.tool_calls)
              break

            case 'error':
              setMessages(prev =>
                prev.map(msg =>
                  msg.id === assistantId
                    ? {
                        ...msg,
                        content: `Error: ${event.error}`,
                        isStreaming: false,
                      }
                    : msg
                )
              )
              break
          }
        }
      )
    } catch (error) {
      console.error('Chat error:', error)
      setMessages(prev =>
        prev.map(msg =>
          msg.id === assistantId
            ? {
                ...msg,
                content: 'Sorry, something went wrong. Please try again.',
                isStreaming: false,
              }
            : msg
        )
      )
    } finally {
      setIsLoading(false)
      setStreamingStatus('')
    }

    return finalSessionId
  }, [sessionId, isLoading])

  const clearMessages = useCallback(() => {
    setMessages([])
    setCurrentCitations([])
    setCurrentToolCalls([])
  }, [])

  const stopGeneration = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort()
    }
  }, [])

  return {
    messages,
    isLoading,
    currentCitations,
    currentToolCalls,
    streamingStatus,
    sendMessage,
    loadMessages,
    clearMessages,
    stopGeneration,
  }
}
