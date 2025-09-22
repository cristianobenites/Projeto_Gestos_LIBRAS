import { useMemo, useState } from 'react'
import { ChatbotLayout } from '@/features/chatbot/layout'
import { ChatWindow } from '@/features/chatbot/components/ChatWindow'
import { MessageInput } from '@/features/chatbot/components/MessageInput'
import { makeMessageSender } from '@/features/chatbot'
import type { ChatMessage } from '@/features/chatbot'
import { LettersStrip } from '@/features/alphabet'
import lettersMap from '@/shared/assets/lettersMap'
import { VisionPanel } from '@/features/vision'

function newId() {
  return Math.random().toString(36).slice(2)
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

export default function ChatbotPage() {
  const sender = useMemo(() => makeMessageSender(), [])
  const [letters, setLetters] = useState<string[]>([])
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: newId(),
      role: 'assistant',
      content:
        'Vamos começar! Envie uma letra ou uma lista de letras que você quer aprender.',
      createdAt: new Date().toISOString(),
    },
  ])
  const [isSending, setIsSending] = useState(false)
  const sessionId = 'default'

  async function playRepliesSequentially(replies: ChatMessage[], gapMs = 900) {
    for (const msg of replies) {
      await sleep(gapMs)
      setMessages((m) => [...m, msg])
    }
  }

  async function handleSend(text: string) {
    const userMsg: ChatMessage = {
      id: newId(),
      role: 'user',
      content: text,
      createdAt: new Date().toISOString(),
    }
    setMessages((m) => [...m, userMsg])

    setIsSending(true)
    try {
      const { messages: replies, letters: nextLetters } = await sender.send(text, sessionId)
      setLetters(nextLetters)                // guarda as letras vindas do backend
      await playRepliesSequentially(replies, 900)
    } catch {
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: 'system',
          content: 'Falha ao comunicar com o backend. Tente novamente.',
          createdAt: new Date().toISOString(),
        },
      ])
    } finally {
      setIsSending(false)
    }
  }

  function appendAssistant(content: string) {
  setMessages((m) => [
    ...m,
    {
      id: newId(),
      role: 'assistant',
      content,
      createdAt: new Date().toISOString(),
    },
  ])
}

  return (
  <ChatbotLayout
    sidebar={
      <div
        style={{
          height: '100%',
          display: 'grid',
          gridTemplateRows: '1fr auto',
          minHeight: 0,                 // 🔑
        }}
      >
        <ChatWindow messages={messages} isSending={isSending} />
        <div style={{ borderTop: '1px solid #e5e7eb', padding: 12 }}>
          <MessageInput onSend={handleSend} disabled={isSending} />
        </div>
      </div>
    }
  >
    <div
      style={{
        height: '100%',
        padding: 16,
        display: 'grid',
        gridTemplateRows: '1fr auto',
        gap: 12,
        minHeight: 0,                  // 🔑
      }}
    >
            <div style={{ minHeight: 0 }}>
        <VisionPanel onAssistantMessage={appendAssistant} /> {/* ✅ stream + botões + push no chat */}
      </div>
    <div style={{ minHeight: 0, overflow: 'hidden' }}>{/* sua área principal */}</div>
      <LettersStrip
        letters={letters}
        images={lettersMap}
        style={{ margin: '0 8px 24px 0' }}
        pageSize={3}
      />
    </div>
  </ChatbotLayout>
  )
}
