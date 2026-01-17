import { Badge } from '../ui/Badge'
import { getServerIcon, getServerName } from '../../utils/helpers'
import type { ToolCallInfo } from '../../types'
import { CheckCircle, XCircle, Loader2 } from '../ui/Icons'
import clsx from 'clsx'

interface ToolCallIndicatorProps {
  toolCalls: ToolCallInfo[]
  currentStatus?: string
  isStreaming?: boolean
}

export function ToolCallIndicator({
  toolCalls,
  currentStatus,
  isStreaming,
}: ToolCallIndicatorProps) {
  if (toolCalls.length === 0 && !currentStatus) return null

  return (
    <div className="flex flex-wrap items-center gap-2 mb-3 animate-fade-in">
      {currentStatus && isStreaming && (
        <div className="flex items-center text-xs text-dark-400">
          <Loader2 className="w-3 h-3 mr-1.5 animate-spin" />
          {currentStatus}
        </div>
      )}
      
      {toolCalls.map((call, index) => (
        <Badge
          key={`${call.server}-${call.tool}-${index}`}
          variant={call.success ? 'success' : 'error'}
          size="sm"
          className="animate-slide-in"
        >
          <span className="mr-1">{getServerIcon(call.server)}</span>
          <span>{getServerName(call.server)}</span>
          {call.success ? (
            <CheckCircle className="w-3 h-3 ml-1.5" />
          ) : (
            <XCircle className="w-3 h-3 ml-1.5" />
          )}
          <span className="ml-1.5 opacity-60">{call.latency_ms}ms</span>
        </Badge>
      ))}
    </div>
  )
}

interface StreamingIndicatorProps {
  status: string
}

export function StreamingIndicator({ status }: StreamingIndicatorProps) {
  return (
    <div className={clsx(
      'inline-flex items-center px-3 py-1.5 rounded-full',
      'bg-dark-800 border border-dark-700 text-dark-300 text-xs'
    )}>
      <Loader2 className="w-3 h-3 mr-2 animate-spin text-primary-400" />
      {status}
    </div>
  )
}
