import { FileText, Brain, PanelRightOpen, PanelRightClose } from './ui/Icons'
import clsx from 'clsx'

interface LayoutProps {
  children: React.ReactNode
  isSourcesPanelOpen: boolean
  isMemoryPanelOpen: boolean
  onToggleSourcesPanel: () => void
  onToggleMemoryPanel: () => void
  sourcesCount: number
  memoriesCount: number
}

export function Layout({
  children,
  isSourcesPanelOpen,
  isMemoryPanelOpen,
  onToggleSourcesPanel,
  onToggleMemoryPanel,
  sourcesCount,
  memoriesCount,
}: LayoutProps) {
  return (
    <div className="h-full flex">
      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {children}
      </div>

      {/* Right Panel Toggle Buttons */}
      {(!isSourcesPanelOpen || !isMemoryPanelOpen) && (
        <div className="absolute right-4 top-20 flex flex-col gap-2 z-10">
          {!isSourcesPanelOpen && (
            <button
              onClick={onToggleSourcesPanel}
              className={clsx(
                'flex items-center gap-2 px-3 py-2 rounded-lg',
                'bg-dark-800 border border-dark-600',
                'text-dark-300 hover:text-dark-100 hover:border-dark-500',
                'transition-all duration-200 shadow-lg'
              )}
            >
              <FileText className="w-4 h-4" />
              <span className="text-xs font-medium">Sources</span>
              {sourcesCount > 0 && (
                <span className="px-1.5 py-0.5 bg-primary-600 rounded text-xs text-white">
                  {sourcesCount}
                </span>
              )}
            </button>
          )}
          {!isMemoryPanelOpen && (
            <button
              onClick={onToggleMemoryPanel}
              className={clsx(
                'flex items-center gap-2 px-3 py-2 rounded-lg',
                'bg-dark-800 border border-dark-600',
                'text-dark-300 hover:text-dark-100 hover:border-dark-500',
                'transition-all duration-200 shadow-lg'
              )}
            >
              <Brain className="w-4 h-4" />
              <span className="text-xs font-medium">Memory</span>
              {memoriesCount > 0 && (
                <span className="px-1.5 py-0.5 bg-emerald-600 rounded text-xs text-white">
                  {memoriesCount}
                </span>
              )}
            </button>
          )}
        </div>
      )}
    </div>
  )
}
