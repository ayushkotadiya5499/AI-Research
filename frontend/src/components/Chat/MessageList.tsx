import { useRef, useEffect } from 'react'
import { Message } from './Message'
import type { Message as MessageType } from '../../types'

interface MessageListProps {
  messages: MessageType[]
  streamingStatus?: string
}

export function MessageList({ messages, streamingStatus }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        {messages.map((message, index) => (
          <Message
            key={message.id || index}
            message={message}
            streamingStatus={
              index === messages.length - 1 && message.isStreaming
                ? streamingStatus
                : undefined
            }
          />
        ))}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
