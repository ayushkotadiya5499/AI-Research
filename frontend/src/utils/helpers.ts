import { formatDistanceToNow } from 'date-fns'

export function formatRelativeTime(dateString: string): string {
  try {
    const date = new Date(dateString)
    return formatDistanceToNow(date, { addSuffix: true })
  } catch {
    return 'Unknown'
  }
}

export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength - 3) + '...'
}

export function generateId(): string {
  return Math.random().toString(36).substring(2, 11)
}

export function classNames(...classes: (string | boolean | undefined | null)[]): string {
  return classes.filter(Boolean).join(' ')
}

export function getServerIcon(server: string): string {
  switch (server) {
    case 'grep_app':
      return '🔍'
    case 'context7':
      return '🧠'
    case 'exa':
      return '📚'
    default:
      return '🔧'
  }
}

export function getServerName(server: string): string {
  switch (server) {
    case 'grep_app':
      return 'Code Search'
    case 'context7':
      return 'Memory'
    case 'exa':
      return 'Research'
    default:
      return server
  }
}

export function getCitationTypeIcon(type: string): string {
  switch (type) {
    case 'code':
      return '💻'
    case 'research':
      return '📄'
    case 'memory':
      return '💭'
    default:
      return '📌'
  }
}

export function debounce<T extends (...args: unknown[]) => void>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: ReturnType<typeof setTimeout> | null = null

  return (...args: Parameters<T>) => {
    if (timeout) clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}
