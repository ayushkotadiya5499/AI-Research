# AI Research Copilot - Setup Instructions

## ❌ Current Issue: Missing OpenAI API Key

The application is running but you're getting errors because the OpenAI API key is not configured properly.

## 🔑 Fix the OpenAI API Key

### Step 1: Get Your API Key
1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (it starts with `sk-proj-...` or `sk-...`)

### Step 2: Update the .env File
1. Open the `.env` file in the AI-Research folder
2. Replace this line:
   ```
   OPENAI_API_KEY=sk-your-openai-api-key
   ```
   With your actual API key:
   ```
   OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY_HERE
   ```
3. Save the file

### Step 3: Restart the Backend
1. Stop the backend server (Ctrl+C in the terminal running Python)
2. Start it again:
   ```bash
   python run.py
   ```

### Step 4: Refresh the Frontend
1. Refresh your browser at http://localhost:3000
2. Try sending a message again

## ✅ The application should now work!

## Optional: Configure Additional Services

### Context7 (for better documentation search)
1. Get API key from https://context7.com
2. Update in `.env`:
   ```
   CONTEXT7_API_KEY=your-actual-key
   ```

### Exa (for web research)
1. Get API key from https://exa.ai
2. Update in `.env`:
   ```
   EXA_API_KEY=your-actual-key
   ```

These are optional - the app works with just the OpenAI key.

## 🚀 Quick Reference

**Backend (Python):**
```bash
cd /home/web-h-053/intership/ai-mcp-project/AI-Research
source venv/bin/activate
python run.py
```

**Frontend (React):**
```bash
cd /home/web-h-053/intership/ai-mcp-project/AI-Research/frontend
npm run dev
```

**Access:**
- Frontend: http://localhost:5173 (or http://localhost:3000)
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
