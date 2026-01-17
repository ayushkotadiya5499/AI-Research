import { Card, CardHeader, CardContent } from '../ui/Card'
import { Badge } from '../ui/Badge'
import { X, Code2, BookOpen, Brain, FileText, ExternalLink } from '../ui/Icons'
import { getCitationTypeIcon } from '../../utils/helpers'
import type { Citation } from '../../types'
import clsx from 'clsx'

interface SourcesPanelProps {
  isOpen: boolean
  onClose: () => void
  citations: Citation[]
}

export function SourcesPanel({ isOpen, onClose, citations }: SourcesPanelProps) {
  if (!isOpen) return null

  return (
    <aside className="w-80 bg-dark-900 border-l border-dark-700 flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-700">
        <div className="flex items-center gap-2">
          <FileText className="w-4 h-4 text-primary-400" />
          <h3 className="text-sm font-medium text-dark-100">Sources</h3>
          {citations.length > 0 && (
            <Badge variant="info" size="sm">
              {citations.length}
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

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {citations.length === 0 ? (
          <EmptySourcesState />
        ) : (
          citations.map((citation) => (
            <SourceCard key={citation.ref} citation={citation} />
          ))
        )}
      </div>
    </aside>
  )
}

function EmptySourcesState() {
  return (
    <div className="flex flex-col items-center justify-center h-48 text-center">
      <FileText className="w-10 h-10 text-dark-600 mb-3" />
      <p className="text-sm text-dark-400 mb-1">No sources yet</p>
      <p className="text-xs text-dark-500">
        Sources will appear here when the AI uses tools
      </p>
    </div>
  )
}

function SourceCard({ citation }: { citation: Citation }) {
  const TypeIcon = citation.type === 'code' ? Code2 : citation.type === 'research' ? BookOpen : Brain

  return (
    <Card className="overflow-hidden animate-slide-in">
      <CardHeader className="py-2 px-3 bg-dark-750">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-base">{getCitationTypeIcon(citation.type)}</span>
            <Badge
              variant={
                citation.type === 'code'
                  ? 'info'
                  : citation.type === 'research'
                  ? 'warning'
                  : 'success'
              }
              size="sm"
            >
              [{citation.ref}]
            </Badge>
          </div>
          <TypeIcon className="w-4 h-4 text-dark-400" />
        </div>
      </CardHeader>
      <CardContent className="p-3">
        <p className="text-xs text-dark-300 mb-2 font-medium uppercase tracking-wide">
          {citation.source}
        </p>
        <p className={clsx(
          'text-xs text-dark-400 line-clamp-4',
          citation.type === 'code' && 'font-mono bg-dark-750 p-2 rounded'
        )}>
          {citation.content}
        </p>
      </CardContent>
    </Card>
  )
}
