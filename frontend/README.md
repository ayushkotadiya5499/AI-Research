# AI Research Copilot - Frontend

A modern React + TypeScript chat interface for the AI Research Copilot.

## Features

- 🎨 **Modern Dark UI** - Clean, professional design with Tailwind CSS
- 💬 **Real-time Chat** - Streaming responses with SSE
- 📊 **Sources Panel** - View citations from code search, research, and memory
- 🧠 **Memory Panel** - Save and search through long-term memory
- 📱 **Responsive** - Works on desktop and tablet
- ⚡ **Fast** - Built with Vite for instant HMR

## Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Vite** - Build tool
- **Lucide React** - Icons
- **React Markdown** - Markdown rendering
- **React Syntax Highlighter** - Code highlighting

## Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## Project Structure

```
frontend/
├── src/
│   ├── api/           # API client and endpoints
│   ├── components/    # React components
│   │   ├── Chat/      # Chat-related components
│   │   ├── Panels/    # Sources & Memory panels
│   │   ├── Sidebar/   # Navigation sidebar
│   │   └── ui/        # Reusable UI components
│   ├── hooks/         # Custom React hooks
│   ├── types/         # TypeScript definitions
│   └── utils/         # Helper functions
├── public/            # Static assets
└── index.html         # Entry HTML
```

## Environment Variables

Create a `.env` file:

```env
VITE_API_URL=http://localhost:8000
```

## API Endpoints Used

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Send message (non-streaming) |
| `/api/chat/stream` | POST | Send message (streaming) |
| `/api/chat/ws/{id}` | WS | WebSocket chat |
| `/api/sessions` | GET/POST | List/create sessions |
| `/api/sessions/{id}` | GET/PATCH/DELETE | Session CRUD |
| `/api/memory/store` | POST | Store memory |
| `/api/memory/search` | POST | Search memory |
| `/api/health` | GET | Health check |

## Screenshots

The UI includes:
- Left sidebar with session management
- Main chat area with markdown support
- Right panel for sources and citations
- Right panel for memory management

## Development

```bash
# Type check
npm run build

# Lint
npm run lint

# Preview production build
npm run preview
```
