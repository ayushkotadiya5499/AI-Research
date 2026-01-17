import { useState } from 'react'
import { Card, CardContent } from '../ui/Card'
import { Badge } from '../ui/Badge'
import { Button } from '../ui/Button'
import { Textarea } from '../ui/Input'
import { X, Brain, Plus, Search, Loader2 } from '../ui/Icons'
import { formatRelativeTime } from '../../utils/helpers'
import type { Memory } from '../../types'

interface MemoryPanelProps {
  isOpen: boolean
  onClose: () => void
  memories: Memory[]
  onSaveMemory: (content: string) => Promise<boolean>
  onSearchMemory: (query: string) => Promise<Memory[]>
  isLoading: boolean
}

export function MemoryPanel({
  isOpen,
  onClose,
  memories,
  onSaveMemory,
  onSearchMemory,
  isLoading,
}: MemoryPanelProps) {
  const [newMemory, setNewMemory] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [mode, setMode] = useState<'view' | 'add' | 'search'>('view')

  if (!isOpen) return null

  const handleSave = async () => {
    if (newMemory.trim()) {
      const success = await onSaveMemory(newMemory.trim())
      if (success) {
        setNewMemory('')
        setMode('view')
      }
    }
  }

  const handleSearch = async () => {
    if (searchQuery.trim()) {
      await onSearchMemory(searchQuery.trim())
    }
  }

  return (
    <aside className="w-80 bg-dark-900 border-l border-dark-700 flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-700">
        <div className="flex items-center gap-2">
          <Brain className="w-4 h-4 text-emerald-400" />
          <h3 className="text-sm font-medium text-dark-100">Memory</h3>
          {memories.length > 0 && (
            <Badge variant="success" size="sm">
              {memories.length}
            </Badge>
          )}
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded hover:bg-dark-800 text-dark-400 hover:text-dark-200 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Actions */}
      <div className="flex gap-2 p-3 border-b border-dark-700">
        <Button
          variant={mode === 'add' ? 'primary' : 'ghost'}
          size="sm"
          onClick={() => setMode(mode === 'add' ? 'view' : 'add')}
          className="flex-1"
        >
          <Plus className="w-3 h-3 mr-1" />
          Add
        </Button>
        <Button
          variant={mode === 'search' ? 'primary' : 'ghost'}
          size="sm"
          onClick={() => setMode(mode === 'search' ? 'view' : 'search')}
          className="flex-1"
        >
          <Search className="w-3 h-3 mr-1" />
          Search
        </Button>
      </div>

      {/* Add Memory Form */}
      {mode === 'add' && (
        <div className="p-3 border-b border-dark-700 bg-dark-850">
          <Textarea
            value={newMemory}
            onChange={(e) => setNewMemory(e.target.value)}
            placeholder="Enter something to remember..."
            rows={3}
            className="mb-2 text-sm"
          />
          <Button
            variant="primary"
            size="sm"
            onClick={handleSave}
            disabled={!newMemory.trim() || isLoading}
            className="w-full"
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              'Save Memory'
            )}
          </Button>
        </div>
      )}

      {/* Search Form */}
      {mode === 'search' && (
        <div className="p-3 border-b border-dark-700 bg-dark-850">
          <div className="flex gap-2">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search memories..."
              className="flex-1 px-3 py-2 bg-dark-800 border border-dark-600 rounded-lg text-sm text-dark-100 placeholder-dark-400 focus:outline-none focus:border-primary-500"
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            />
            <Button
              variant="primary"
              size="sm"
              onClick={handleSearch}
              disabled={!searchQuery.trim() || isLoading}
            >
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Search className="w-4 h-4" />
              )}
            </Button>
          </div>
        </div>
      )}

      {/* Memory List */}
      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {memories.length === 0 ? (
          <EmptyMemoryState />
        ) : (
          memories.map((memory) => (
            <MemoryCard key={memory.id} memory={memory} />
          ))
        )}
      </div>
    </aside>
  )
}

function EmptyMemoryState() {
  return (
    <div className="flex flex-col items-center justify-center h-48 text-center">
      <Brain className="w-10 h-10 text-dark-600 mb-3" />
      <p className="text-sm text-dark-400 mb-1">No memories yet</p>
      <p className="text-xs text-dark-500">
        Save important information to remember later
      </p>
    </div>
  )
}

function MemoryCard({ memory }: { memory: Memory }) {
  return (
    <Card className="animate-slide-in">
      <CardContent className="p-3">
        <p className="text-sm text-dark-200 mb-2 line-clamp-4">
          {memory.content}
        </p>
        <div className="flex items-center justify-between">
          <span className="text-xs text-dark-500">
            {formatRelativeTime(memory.created_at)}
          </span>
          {memory.relevance !== undefined && (
            <Badge variant="info" size="sm">
              {Math.round(memory.relevance * 100)}% match
            </Badge>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
