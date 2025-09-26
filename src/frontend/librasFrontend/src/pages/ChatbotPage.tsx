// src/pages/ChatbotPage.tsx
import { useMemo, useState } from 'react'
import { ChatbotLayout } from '@/features/chatbot/layout'
import { ChatWindow } from '@/features/chatbot/components/ChatWindow'
import { MessageInput } from '@/features/chatbot/components/MessageInput'
import { makeMessageSender } from '@/features/chatbot'
import type { ChatMessage } from '@/features/chatbot'

import { VisionPanel, ConfidenceBar } from '@/features/vision'
import { LettersStrip } from '@/features/alphabet'
import lettersMap from '@/shared/assets/lettersMap'

function newId() {
  return Math.random().toString(36).slice(2)
}
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

type Pred = { label: string; confidence: number } | null

export default function ChatbotPage() {
  const sender = useMemo(() => makeMessageSender(), [])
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
  const [prediction, setPrediction] = useState<Pred>(null)
  const [letters, setLetters] = useState<string[]>([])
  const sessionId = 'default'

  function appendAssistant(content: string) {
    setMessages((m) => [
      ...m,
      { id: newId(), role: 'assistant', content, createdAt: new Date().toISOString() },
    ])
  }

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
      setLetters(nextLetters) // atualiza a faixa abaixo do vídeo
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

  return (
    <ChatbotLayout
      sidebar={
        <div
          style={{
            height: '100%',
            display: 'grid',
            gridTemplateRows: 'auto 1fr auto', // 1) barra  2) chat  3) input
            minHeight: 0,
            gap: 12,
          }}
        >
          {/* Barra de progresso da predição atual */}
          <ConfidenceBar prediction={prediction} />

          {/* Chat */}
          <div style={{ minHeight: 0 }}>
            <ChatWindow messages={messages} isSending={isSending} />
          </div>

          {/* Input */}
          <div style={{ borderTop: '1px solid #e5e7eb', padding: 12 }}>
            <MessageInput onSend={handleSend} disabled={isSending} />
          </div>
        </div>
      }
    >
      {/* Coluna esquerda: visão computacional + faixa de imagens */}
      <div
        style={{
          height: '100%',
          padding: 16,
          display: 'grid',
          gridTemplateRows: '1fr auto', // vídeo em cima, faixa embaixo
          gap: 12,
          minHeight: 0,
        }}
      >
        <div style={{ minHeight: 0 }}>
          <VisionPanel
            onAssistantMessage={appendAssistant}   // mensagens únicas: start/stop
            onPrediction={(p) => setPrediction(p)} // atualiza a barra
          />
        </div>

        <LettersStrip
        letters={letters}
        images={lettersMap}
        pageSize={3}
        tileSize={120}       // ↑ maior se quiser
        gap={20}
        padding={20}
        navButtonSize={48}
        style={{ alignSelf: 'end' }}
      />

      </div>
    </ChatbotLayout>
  )
}
