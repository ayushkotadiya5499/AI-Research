import { MessageList } from './MessageList'
import { ChatInput } from './ChatInput'
import { Sparkles, Code2, BookOpen, Brain, PanelLeftOpen } from '../ui/Icons'
import type { Message } from '../../types'

interface ChatContainerProps {
  messages: Message[]
  isLoading: boolean
  streamingStatus: string
  onSendMessage: (message: string) => void
  onToggleSidebar: () => void
  isSidebarOpen: boolean
}

export function ChatContainer({
  messages,
  isLoading,
  streamingStatus,
  onSendMessage,
  onToggleSidebar,
  isSidebarOpen,
}: ChatContainerProps) {
  const isEmpty = messages.length === 0

  return (
    <div className="flex-1 flex flex-col bg-dark-850 min-w-0">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-700 bg-dark-900">
        <div className="flex items-center gap-3">
          {!isSidebarOpen && (
            <button
              onClick={onToggleSidebar}
              className="p-2 rounded-lg hover:bg-dark-800 text-dark-400 hover:text-dark-200 transition-colors"
            >
              <PanelLeftOpen className="w-5 h-5" />
            </button>
          )}
          <h2 className="text-sm font-medium text-dark-200">
            {isEmpty ? 'New Conversation' : 'Chat'}
          </h2>
        </div>
      </div>

      {/* Messages or Empty State */}
      {isEmpty ? (
        <EmptyState />
      ) : (
        <MessageList messages={messages} streamingStatus={streamingStatus} />
      )}

      {/* Input */}
      <ChatInput onSend={onSendMessage} isLoading={isLoading} />
    </div>
  )
}

function EmptyState() {
  return (
    <div className="flex-1 flex items-center justify-center p-8">
      <div className="max-w-2xl text-center">
        <div className="w-16 h-16 mx-auto mb-6 bg-gradient-to-br from-primary-500 to-primary-700 rounded-2xl flex items-center justify-center">
          <Sparkles className="w-8 h-8 text-white" />
        </div>
        
        <h2 className="text-2xl font-semibold text-dark-100 mb-3">
          AI Research Copilot
        </h2>
        
        <p className="text-dark-400 mb-8 max-w-md mx-auto">
          Your intelligent assistant for code understanding, research discovery, and knowledge management.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-left">
          <FeatureCard
            icon={<Code2 className="w-5 h-5" />}
            title="Code Search"
            description="Search and understand code across GitHub repositories"
            color="from-blue-500 to-cyan-500"
          />
          <FeatureCard
            icon={<BookOpen className="w-5 h-5" />}
            title="Research"
            description="Find and summarize academic papers and documentation"
            color="from-purple-500 to-pink-500"
          />
          <FeatureCard
            icon={<Brain className="w-5 h-5" />}
            title="Memory"
            description="Remember your preferences and past conversations"
            color="from-emerald-500 to-teal-500"
          />
        </div>

        <div className="mt-8 p-4 bg-dark-800 rounded-xl border border-dark-700">
          <p className="text-sm text-dark-300 mb-3">Try asking:</p>
          <div className="space-y-2">
            {[
              'How does the attention mechanism work in transformers?',
              'Find implementations of RLHF in PyTorch',
              'Summarize recent papers on chain-of-thought prompting',
            ].map((suggestion, i) => (
              <p
                key={i}
                className="text-sm text-dark-400 hover:text-primary-400 cursor-pointer transition-colors"
              >
                "{suggestion}"
              </p>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function FeatureCard({
  icon,
  title,
  description,
  color,
}: {
  icon: React.ReactNode
  title: string
  description: string
  color: string
}) {
  return (
    <div className="p-4 bg-dark-800 rounded-xl border border-dark-700 hover:border-dark-600 transition-colors">
      <div
        className={`w-10 h-10 rounded-lg bg-gradient-to-br ${color} flex items-center justify-center mb-3`}
      >
        <span className="text-white">{icon}</span>
      </div>
      <h3 className="text-sm font-medium text-dark-100 mb-1">{title}</h3>
      <p className="text-xs text-dark-400">{description}</p>
    </div>
  )
}
