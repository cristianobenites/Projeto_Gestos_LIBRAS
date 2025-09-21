import { useMemo, useState } from 'react'
import { ChatbotLayout } from '@/features/chatbot/layout'
import { ChatWindow } from '@/features/chatbot/components/ChatWindow'
import { MessageInput } from '@/features/chatbot/components/MessageInput'
import { makeMessageSender } from '@/features/chatbot'
import type { ChatMessage } from '@/features/chatbot'

function newId() { return Math.random().toString(36).slice(2) }

export default function ChatbotPage() {
  const sender = useMemo(() => makeMessageSender(), [])
  const [messages, setMessages] = useState<ChatMessage[]>([{
    id: newId(),
    role: 'assistant',
    content: 'Vamos começar! Envie uma letra ou uma lista de letras que você quer aprender.',
    createdAt: new Date().toISOString(),
  }])
  const [isSending, setIsSending] = useState(false)

  async function handleSend(text: string) {
    setMessages(m => [...m, { id: newId(), role: 'user', content: text, createdAt: new Date().toISOString() }])
    setIsSending(true)
    try {
      const replies = await sender.send(text, 'default')
      setMessages(m => [...m, ...replies])
    } catch {
      setMessages(m => [...m, { id: newId(), role: 'system', content: 'Falha ao comunicar com o backend.', createdAt: new Date().toISOString() }])
    } finally {
      setIsSending(false)
    }
  }

  return (
    <ChatbotLayout
      /* —— SIDEBAR (direita): Chat —— */
      sidebar={
        <div style={{ height: '100%', display: 'grid', gridTemplateRows: '1fr auto' }}>
          <ChatWindow messages={messages} isSending={isSending} />
          <div style={{ borderTop: '1px solid #e5e7eb', padding: 12 }}>
            <MessageInput onSend={handleSend} disabled={isSending} />
          </div>
        </div>
      }
    >
      {/* —— MAIN (esquerda): área grande do seu wireframe —— */}
      <div style={{ height: '100%', padding: 16 }}>
        {/* Aqui entra o canvas/preview/controles que você quiser */}
      </div>
    </ChatbotLayout>
  )
}
