import { useState, useCallback, useEffect } from 'react'
import { Sidebar } from './components/Sidebar/Sidebar'
import { ChatContainer } from './components/Chat/ChatContainer'
import { SourcesPanel } from './components/Panels/SourcesPanel'
import { MemoryPanel } from './components/Panels/MemoryPanel'
import { Layout } from './components/Layout'
import { useChat } from './hooks/useChat'
import { useSessions } from './hooks/useSessions'
import { useMemory } from './hooks/useMemory'

function App() {
  // UI State
  const [isSidebarOpen, setIsSidebarOpen] = useState(true)
  const [isSourcesPanelOpen, setIsSourcesPanelOpen] = useState(false)
  const [isMemoryPanelOpen, setIsMemoryPanelOpen] = useState(false)
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null)

  // Hooks
  const {
    sessions,
    isLoading: sessionsLoading,
    addSession,
    removeSession,
    loadSessions,
  } = useSessions()

  const {
    messages,
    isLoading: chatLoading,
    currentCitations,
    currentToolCalls,
    streamingStatus,
    sendMessage,
    loadMessages,
    clearMessages,
  } = useChat(currentSessionId)

  const {
    memories,
    isLoading: memoryLoading,
    saveMemory,
    search: searchMemory,
  } = useMemory()

  // Load messages when session changes
  useEffect(() => {
    if (currentSessionId) {
      loadMessages(currentSessionId)
    } else {
      clearMessages()
    }
  }, [currentSessionId, loadMessages, clearMessages])

  // Open sources panel when citations arrive
  useEffect(() => {
    if (currentCitations.length > 0) {
      setIsSourcesPanelOpen(true)
    }
  }, [currentCitations])

  // Handlers
  const handleNewSession = useCallback(async () => {
    const session = await addSession()
    if (session) {
      setCurrentSessionId(session.id)
      clearMessages()
    }
  }, [addSession, clearMessages])

  const handleSelectSession = useCallback((sessionId: string) => {
    setCurrentSessionId(sessionId)
  }, [])

  const handleDeleteSession = useCallback(async (sessionId: string) => {
    const success = await removeSession(sessionId)
    if (success && currentSessionId === sessionId) {
      setCurrentSessionId(null)
      clearMessages()
    }
  }, [removeSession, currentSessionId, clearMessages])

  const handleSendMessage = useCallback(async (message: string) => {
    // Create session if needed
    if (!currentSessionId) {
      const session = await addSession(message.slice(0, 50))
      if (session) {
        setCurrentSessionId(session.id)
        // Wait a bit for state to update
        setTimeout(async () => {
          await sendMessage(message)
          loadSessions() // Refresh sessions list
        }, 100)
        return
      }
    }
    
    await sendMessage(message)
    loadSessions() // Refresh sessions to update timestamps
  }, [currentSessionId, addSession, sendMessage, loadSessions])

  return (
    <div className="h-screen flex bg-dark-900 text-dark-100 overflow-hidden relative">
      {/* Sidebar */}
      <Sidebar
        isOpen={isSidebarOpen}
        onToggle={() => setIsSidebarOpen(!isSidebarOpen)}
        sessions={sessions}
        currentSessionId={currentSessionId}
        onSelectSession={handleSelectSession}
        onNewSession={handleNewSession}
        onDeleteSession={handleDeleteSession}
        isLoading={sessionsLoading}
      />

      {/* Main Layout */}
      <Layout
        isSourcesPanelOpen={isSourcesPanelOpen}
        isMemoryPanelOpen={isMemoryPanelOpen}
        onToggleSourcesPanel={() => setIsSourcesPanelOpen(!isSourcesPanelOpen)}
        onToggleMemoryPanel={() => setIsMemoryPanelOpen(!isMemoryPanelOpen)}
        sourcesCount={currentCitations.length}
        memoriesCount={memories.length}
      >
        <ChatContainer
          messages={messages}
          isLoading={chatLoading}
          streamingStatus={streamingStatus}
          onSendMessage={handleSendMessage}
          onToggleSidebar={() => setIsSidebarOpen(!isSidebarOpen)}
          isSidebarOpen={isSidebarOpen}
        />
      </Layout>

      {/* Sources Panel */}
      <SourcesPanel
        isOpen={isSourcesPanelOpen}
        onClose={() => setIsSourcesPanelOpen(false)}
        citations={currentCitations}
      />

      {/* Memory Panel */}
      <MemoryPanel
        isOpen={isMemoryPanelOpen}
        onClose={() => setIsMemoryPanelOpen(false)}
        memories={memories}
        onSaveMemory={saveMemory}
        onSearchMemory={searchMemory}
        isLoading={memoryLoading}
      />
    </div>
  )
}

export default App
