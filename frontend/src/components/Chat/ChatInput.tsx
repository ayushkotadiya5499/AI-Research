import { useState, useRef, useEffect, KeyboardEvent, ChangeEvent } from 'react'
import { Button } from '../ui/Button'
import { Send, Loader2 } from '../ui/Icons'

interface ChatInputProps {
  onSend: (message: string) => void
  isLoading: boolean
  placeholder?: string
}

export function ChatInput({
  onSend,
  isLoading,
  placeholder = 'Ask about code, research papers, or anything...',
}: ChatInputProps) {
  const [message, setMessage] = useState('')
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Auto-resize textarea
  useEffect(() => {
    const textarea = textareaRef.current
    if (textarea) {
      textarea.style.height = 'auto'
      textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`
    }
  }, [message])

  const handleSubmit = () => {
    if (message.trim() && !isLoading) {
      onSend(message.trim())
      setMessage('')
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto'
      }
    }
  }

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleChange = (e: ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value)
  }

  return (
    <div 
      style={{ 
        borderTop: '1px solid #334155',
        backgroundColor: '#0f172a',
        padding: '16px',
        position: 'relative',
        zIndex: 50
      }}
    >
      <div style={{ maxWidth: '896px', margin: '0 auto' }}>
        <div
          style={{
            display: 'flex',
            alignItems: 'flex-end',
            gap: '12px',
            padding: '12px',
            borderRadius: '12px',
            border: '1px solid #475569',
            backgroundColor: '#1e293b',
          }}
        >
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            rows={1}
            disabled={isLoading}
            autoComplete="off"
            autoCorrect="off"
            spellCheck={false}
            style={{
              flex: 1,
              backgroundColor: 'transparent',
              border: 'none',
              resize: 'none',
              color: '#e2e8f0',
              fontSize: '14px',
              lineHeight: '1.5',
              minHeight: '40px',
              outline: 'none',
              fontFamily: 'inherit',
              cursor: 'text',
              width: '100%',
            }}
          />

          <Button
            variant="primary"
            size="sm"
            onClick={handleSubmit}
            disabled={!message.trim() || isLoading}
            style={{ flexShrink: 0 }}
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </Button>
        </div>

        <div 
          style={{ 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'space-between', 
            marginTop: '8px',
            paddingLeft: '4px',
            paddingRight: '4px',
          }}
        >
          <p style={{ fontSize: '12px', color: '#64748b' }}>
            Press <kbd style={{ padding: '2px 6px', backgroundColor: '#334155', borderRadius: '4px', color: '#94a3b8' }}>Enter</kbd> to send,{' '}
            <kbd style={{ padding: '2px 6px', backgroundColor: '#334155', borderRadius: '4px', color: '#94a3b8' }}>Shift+Enter</kbd> for new line
          </p>
          <p style={{ fontSize: '12px', color: '#64748b' }}>
            {message.length > 0 && `${message.length} characters`}
          </p>
        </div>
      </div>
    </div>
  )
}
