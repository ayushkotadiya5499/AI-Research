import { formatRelativeTime, truncateText } from '../../utils/helpers'
import type { Session } from '../../types'
import { MessageSquare, Trash2, Archive, MoreVertical } from '../ui/Icons'
import clsx from 'clsx'
import { useState } from 'react'

interface SessionListProps {
  sessions: Session[]
  currentSessionId: string | null
  onSelectSession: (sessionId: string) => void
  onDeleteSession: (sessionId: string) => void
  isLoading: boolean
}

export function SessionList({
  sessions,
  currentSessionId,
  onSelectSession,
  onDeleteSession,
  isLoading,
}: SessionListProps) {
  const [menuOpen, setMenuOpen] = useState<string | null>(null)

  if (isLoading) {
    return (
      <div className="px-3 py-4 text-center text-dark-400 text-sm">
        Loading sessions...
      </div>
    )
  }

  if (sessions.length === 0) {
    return (
      <div className="px-3 py-8 text-center">
        <MessageSquare className="w-8 h-8 mx-auto text-dark-500 mb-2" />
        <p className="text-dark-400 text-sm">No conversations yet</p>
        <p className="text-dark-500 text-xs mt-1">Start a new chat to begin</p>
      </div>
    )
  }

  return (
    <div className="space-y-1">
      {sessions.map((session) => (
        <div
          key={session.id}
          className={clsx(
            'group relative flex items-center px-3 py-2.5 rounded-lg cursor-pointer transition-all duration-200',
            currentSessionId === session.id
              ? 'bg-dark-700 text-dark-100'
              : 'text-dark-300 hover:bg-dark-800 hover:text-dark-100'
          )}
          onClick={() => onSelectSession(session.id)}
        >
          <MessageSquare className="w-4 h-4 mr-3 flex-shrink-0 opacity-60" />
          
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">
              {truncateText(session.title || 'New Chat', 30)}
            </p>
            <p className="text-xs text-dark-500 mt-0.5">
              {formatRelativeTime(session.updated_at || session.created_at)}
            </p>
          </div>

          {/* Actions Menu */}
          <div className="relative">
            <button
              className={clsx(
                'p-1 rounded opacity-0 group-hover:opacity-100 transition-opacity',
                'hover:bg-dark-600'
              )}
              onClick={(e) => {
                e.stopPropagation()
                setMenuOpen(menuOpen === session.id ? null : session.id)
              }}
            >
              <MoreVertical className="w-4 h-4" />
            </button>

            {menuOpen === session.id && (
              <>
                <div
                  className="fixed inset-0 z-10"
                  onClick={() => setMenuOpen(null)}
                />
                <div className="absolute right-0 mt-1 w-36 bg-dark-700 border border-dark-600 rounded-lg shadow-xl z-20 py-1">
                  <button
                    className="w-full px-3 py-2 text-left text-sm text-dark-200 hover:bg-dark-600 flex items-center"
                    onClick={(e) => {
                      e.stopPropagation()
                      setMenuOpen(null)
                    }}
                  >
                    <Archive className="w-4 h-4 mr-2" />
                    Archive
                  </button>
                  <button
                    className="w-full px-3 py-2 text-left text-sm text-red-400 hover:bg-dark-600 flex items-center"
                    onClick={(e) => {
                      e.stopPropagation()
                      onDeleteSession(session.id)
                      setMenuOpen(null)
                    }}
                  >
                    <Trash2 className="w-4 h-4 mr-2" />
                    Delete
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
