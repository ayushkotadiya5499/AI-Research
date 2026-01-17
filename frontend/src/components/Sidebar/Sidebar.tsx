import { SessionList } from './SessionList'
import { Button } from '../ui/Button'
import { Plus, PanelLeftClose, Sparkles, Settings } from '../ui/Icons'
import type { Session } from '../../types'
import clsx from 'clsx'

interface SidebarProps {
  isOpen: boolean
  onToggle: () => void
  sessions: Session[]
  currentSessionId: string | null
  onSelectSession: (sessionId: string) => void
  onNewSession: () => void
  onDeleteSession: (sessionId: string) => void
  isLoading: boolean
}

export function Sidebar({
  isOpen,
  onToggle,
  sessions,
  currentSessionId,
  onSelectSession,
  onNewSession,
  onDeleteSession,
  isLoading,
}: SidebarProps) {
  return (
    <aside
      className={clsx(
        'flex flex-col bg-dark-900 border-r border-dark-700 transition-all duration-300',
        isOpen ? 'w-72' : 'w-0'
      )}
    >
      {isOpen && (
        <>
          {/* Header */}
          <div className="flex items-center justify-between px-4 py-4 border-b border-dark-700">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-sm font-semibold text-dark-100">AI Research</h1>
                <p className="text-xs text-dark-400">Copilot</p>
              </div>
            </div>
            <button
              onClick={onToggle}
              className="p-2 rounded-lg hover:bg-dark-800 text-dark-400 hover:text-dark-200 transition-colors"
            >
              <PanelLeftClose className="w-5 h-5" />
            </button>
          </div>

          {/* New Chat Button */}
          <div className="p-3">
            <Button
              variant="secondary"
              className="w-full justify-start"
              onClick={onNewSession}
            >
              <Plus className="w-4 h-4 mr-2" />
              New Chat
            </Button>
          </div>

          {/* Sessions List */}
          <div className="flex-1 overflow-y-auto px-2">
            <SessionList
              sessions={sessions}
              currentSessionId={currentSessionId}
              onSelectSession={onSelectSession}
              onDeleteSession={onDeleteSession}
              isLoading={isLoading}
            />
          </div>

          {/* Footer */}
          <div className="p-3 border-t border-dark-700">
            <button className="w-full flex items-center px-3 py-2 text-sm text-dark-400 hover:text-dark-200 hover:bg-dark-800 rounded-lg transition-colors">
              <Settings className="w-4 h-4 mr-3" />
              Settings
            </button>
          </div>
        </>
      )}
    </aside>
  )
}
