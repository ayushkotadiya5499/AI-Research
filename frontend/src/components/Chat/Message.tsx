import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { ToolCallIndicator } from './ToolCallIndicator'
import { TypingIndicator } from '../ui/Spinner'
import { Bot, User, Copy, Check } from '../ui/Icons'
import type { Message as MessageType } from '../../types'
import clsx from 'clsx'
import { useState } from 'react'

interface MessageProps {
  message: MessageType
  streamingStatus?: string
}

export function Message({ message, streamingStatus }: MessageProps) {
  const [copied, setCopied] = useState(false)
  const isUser = message.role === 'user'
  const isStreaming = message.isStreaming

  const copyToClipboard = async () => {
    await navigator.clipboard.writeText(message.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div
      className={clsx(
        'group flex gap-4 px-4 py-6 animate-fade-in',
        isUser ? 'bg-transparent' : 'bg-dark-850'
      )}
    >
      {/* Avatar */}
      <div
        className={clsx(
          'flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center',
          isUser
            ? 'bg-primary-600'
            : 'bg-gradient-to-br from-emerald-500 to-teal-600'
        )}
      >
        {isUser ? (
          <User className="w-5 h-5 text-white" />
        ) : (
          <Bot className="w-5 h-5 text-white" />
        )}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0 space-y-2">
        {/* Role Label */}
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-dark-200">
            {isUser ? 'You' : 'AI Copilot'}
          </span>
          
          {!isUser && message.content && (
            <button
              onClick={copyToClipboard}
              className="opacity-0 group-hover:opacity-100 p-1.5 rounded hover:bg-dark-700 text-dark-400 hover:text-dark-200 transition-all"
              title="Copy to clipboard"
            >
              {copied ? (
                <Check className="w-4 h-4 text-green-400" />
              ) : (
                <Copy className="w-4 h-4" />
              )}
            </button>
          )}
        </div>

        {/* Tool Calls Indicator */}
        {!isUser && (message.tool_calls || isStreaming) && (
          <ToolCallIndicator
            toolCalls={message.tool_calls || []}
            currentStatus={streamingStatus}
            isStreaming={isStreaming}
          />
        )}

        {/* Message Content */}
        {isStreaming && !message.content ? (
          <TypingIndicator />
        ) : (
          <div className="markdown-content text-dark-100 text-sm leading-relaxed">
            <ReactMarkdown
              components={{
                code({ className, children, ...props }) {
                  const match = /language-(\w+)/.exec(className || '')
                  const isInline = !match
                  
                  return isInline ? (
                    <code
                      className="px-1.5 py-0.5 bg-dark-700 rounded text-primary-300 text-sm font-mono"
                      {...props}
                    >
                      {children}
                    </code>
                  ) : (
                    <SyntaxHighlighter
                      style={oneDark}
                      language={match[1]}
                      PreTag="div"
                      customStyle={{
                        margin: '0.5rem 0',
                        borderRadius: '0.5rem',
                        fontSize: '0.875rem',
                      }}
                    >
                      {String(children).replace(/\n$/, '')}
                    </SyntaxHighlighter>
                  )
                },
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        )}

        {/* Citations Preview */}
        {message.citations && message.citations.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-3 pt-3 border-t border-dark-700">
            {message.citations.map((citation) => (
              <span
                key={citation.ref}
                className="inline-flex items-center px-2 py-1 bg-dark-700 rounded text-xs text-dark-300"
              >
                [{citation.ref}] {citation.source}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
