import { useState, useRef, useEffect } from 'react'

const API = '/api'

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [threadId, setThreadId] = useState(null)
  const [isStreaming, setIsStreaming] = useState(false)
  const [summary, setSummary] = useState('')
  const [error, setError] = useState('')
  const bottomRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    if (!isStreaming) inputRef.current?.focus()
  }, [isStreaming])

  useEffect(() => {
    const saved = localStorage.getItem('thread_id')
    if (saved) {
      setThreadId(saved)
      loadHistory(saved)
    } else {
      createThread()
    }
  }, [])

  const loadHistory = async (tid) => {
    try {
      const res = await fetch(`${API}/history/${tid}`)
      const data = await res.json()
      if (data.messages?.length) setMessages(data.messages)
      if (data.summary) setSummary(data.summary)
    } catch (err) {
      console.error('Failed to load history:', err)
      createThread()
    }
  }

  const createThread = async () => {
    try {
      const res = await fetch(`${API}/thread`, { method: 'POST' })
      const data = await res.json()
      setThreadId(data.thread_id)
      localStorage.setItem('thread_id', data.thread_id)
      setMessages([])
      setSummary('')
      setError('')
    } catch (err) {
      console.error('Failed to create thread:', err)
    }
  }

  const sendMessage = async () => {
    const text = input.trim()
    if (!text || !threadId || isStreaming) return

    setInput('')
    setError('')
    setIsStreaming(true)

    setMessages(prev => [...prev, { role: 'user', content: text }])
    setMessages(prev => [...prev, { role: 'assistant', content: '' }])

    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, thread_id: threadId }),
      })

      if (!res.ok) {
        const errData = await res.json()
        setError(errData.detail || 'Request failed')
        setMessages(prev => prev.slice(0, -1))
        setIsStreaming(false)
        return
      }

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      const tokens = []

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''
        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          try {
            const data = JSON.parse(line.slice(6))
            if (data.token) tokens.push(data.token)
            if (data.error) setError(data.error)
          } catch {}
        }
      }

      for (let i = 0; i < tokens.length; i++) {
        const token = tokens[i]
        setTimeout(() => {
          setMessages(prev => {
            const updated = [...prev]
            const last = updated[updated.length - 1]
            updated[updated.length - 1] = { ...last, content: last.content + token }
            return updated
          })
          if (i === tokens.length - 1) {
            setIsStreaming(false)
          }
        }, i * 20)
      }

    } catch (err) {
      setError('Connection failed. Please try again.')
      setMessages(prev => prev.slice(0, -1))
      setIsStreaming(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700&display=swap');

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
          font-family: 'Nunito', -apple-system, sans-serif;
          background: #f0e6f6;
        }

        @keyframes fadeUp {
          from { opacity: 0; transform: translateY(6px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @keyframes breathe {
          0%, 100% { opacity: 0.3; }
          50% { opacity: 1; }
        }

        .container {
          display: flex;
          flex-direction: column;
          height: 100vh;
          max-width: 780px;
          margin: 0 auto;
          background: #faf5ff;
        }

        .header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 16px 28px;
          border-bottom: 1px solid #edddf7;
          background: #faf5ff;
        }

        .logo-area {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .logo-icon {
          width: 38px;
          height: 38px;
          border-radius: 12px;
          background: #d8b4fe;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 18px;
        }

        .logo-text {
          font-size: 19px;
          font-weight: 700;
          color: #4a2d6b;
        }

        .logo-sub {
          font-size: 11px;
          color: #b89dd4;
          font-weight: 500;
          margin-top: 1px;
        }

        .header-right {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .badge {
          font-size: 11px;
          padding: 5px 12px;
          background: #dcfce7;
          color: #3a8a5c;
          border-radius: 20px;
          font-weight: 600;
        }

        .new-chat-btn {
          padding: 8px 18px;
          background: #c084fc;
          color: #fff;
          border: none;
          border-radius: 20px;
          font-size: 13px;
          cursor: pointer;
          font-weight: 600;
          font-family: inherit;
          transition: all 0.2s;
        }

        .new-chat-btn:hover {
          background: #a855f7;
          transform: scale(1.03);
        }

        .messages {
          flex: 1;
          overflow-y: auto;
          padding: 24px 28px;
          display: flex;
          flex-direction: column;
          gap: 10px;
          scrollbar-width: thin;
          scrollbar-color: #e2d0f0 transparent;
        }

        .empty-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          height: 100%;
          gap: 12px;
        }

        .empty-icon { font-size: 44px; }

        .empty-text {
          font-size: 20px;
          font-weight: 700;
          color: #6b4a8a;
        }

        .empty-hint {
          font-size: 13px;
          color: #b89dd4;
          font-weight: 500;
        }

        .msg-row {
          display: flex;
          gap: 10px;
          animation: fadeUp 0.3s ease;
        }

        .msg-row.user { flex-direction: row-reverse; }

        .avatar {
          width: 32px;
          height: 32px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 15px;
          flex-shrink: 0;
          margin-top: 2px;
        }

        .avatar.user-av { background: #e9d5ff; }
        .avatar.ai-av { background: #dbeafe; }

        .bubble {
          max-width: 75%;
          padding: 12px 16px;
          line-height: 1.7;
          font-size: 14px;
          white-space: pre-wrap;
          word-break: break-word;
          font-weight: 500;
        }

        .bubble.user-b {
          background: #c084fc;
          color: #fff;
          border-radius: 18px 18px 4px 18px;
        }

        .bubble.ai-b {
          background: #fff;
          color: #3b2d50;
          border-radius: 18px 18px 18px 4px;
          border: 1px solid #edddf7;
        }

        .typing {
          display: inline-flex;
          gap: 5px;
          padding: 2px 0;
        }

        .typing span {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #c084fc;
          animation: breathe 1.2s ease infinite;
        }

        .typing span:nth-child(2) { animation-delay: 0.15s; }
        .typing span:nth-child(3) { animation-delay: 0.3s; }

        .error-bar {
          margin: 0 28px;
          padding: 10px 14px;
          background: #fee2e2;
          color: #b91c1c;
          border-radius: 12px;
          font-size: 13px;
          font-weight: 500;
          border: 1px solid #fecaca;
          animation: fadeUp 0.2s ease;
        }

        .input-area {
          padding: 16px 28px 20px;
          border-top: 1px solid #edddf7;
          background: #faf5ff;
        }

        .input-wrap {
          display: flex;
          gap: 10px;
          align-items: flex-end;
          background: #fff;
          border: 2px solid #edddf7;
          border-radius: 18px;
          padding: 6px 6px 6px 18px;
          transition: all 0.2s;
        }

        .input-wrap:focus-within {
          border-color: #c084fc;
          box-shadow: 0 0 0 3px rgba(192, 132, 252, 0.15);
        }

        .input-wrap textarea {
          flex: 1;
          padding: 10px 0;
          background: transparent;
          border: none;
          color: #3b2d50;
          font-size: 14px;
          font-family: inherit;
          font-weight: 500;
          resize: none;
          outline: none;
          line-height: 1.5;
        }

        .input-wrap textarea::placeholder { color: #c4b0d9; }

        .send-btn {
          width: 38px;
          height: 38px;
          background: #c084fc;
          color: #fff;
          border: none;
          border-radius: 12px;
          font-size: 18px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
          flex-shrink: 0;
          font-weight: 700;
        }

        .send-btn:hover:not(:disabled) {
          background: #a855f7;
          transform: scale(1.05);
        }

        .send-btn:disabled {
          opacity: 0.3;
          cursor: not-allowed;
        }

        .footer {
          display: flex;
          justify-content: space-between;
          margin-top: 10px;
          font-size: 11px;
          color: #c4b0d9;
          padding: 0 4px;
          font-weight: 500;
        }

        .footer span:last-child {
          font-family: 'SF Mono', SFMono-Regular, Consolas, monospace;
          font-weight: 400;
        }
      `}</style>

      <div className="container">
        <div className="header">
          <div className="logo-area">
            <div className="logo-icon">💜</div>
            <div>
              <div className="logo-text">LLM Chat</div>
              <div className="logo-sub">Powered by LangGraph</div>
            </div>
          </div>
          <div className="header-right">
            {summary && <span className="badge">🌿 Memory active</span>}
            <button onClick={createThread} className="new-chat-btn">+ New chat</button>
          </div>
        </div>

        <div className="messages">
          {messages.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">💬</div>
              <div className="empty-text">What's on your mind?</div>
              <div className="empty-hint">Your conversations are saved and remembered</div>
            </div>
          )}
          {messages.map((msg, i) => (
            <div key={i} className={`msg-row ${msg.role === 'user' ? 'user' : ''}`}>
              <div className={`avatar ${msg.role === 'user' ? 'user-av' : 'ai-av'}`}>
                {msg.role === 'user' ? '🧸' : '🤖'}
              </div>
              <div className={`bubble ${msg.role === 'user' ? 'user-b' : 'ai-b'}`}>
                {msg.content}
                {msg.role === 'assistant' && !msg.content && isStreaming && (
                  <div className="typing">
                    <span />
                    <span />
                    <span />
                  </div>
                )}
              </div>
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        {error && <div className="error-bar">{error}</div>}

        <div className="input-area">
          <div className="input-wrap">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Say something..."
              rows={1}
              disabled={isStreaming}
              autoFocus
            />
            <button
              onClick={sendMessage}
              disabled={!input.trim() || isStreaming}
              className="send-btn"
            >
              ↑
            </button>
          </div>
          <div className="footer">
            <span>Enter to send · Shift+Enter for new line</span>
            <span>{threadId ? threadId.slice(0, 8) : ''}</span>
          </div>
        </div>
      </div>
    </>
  )
}