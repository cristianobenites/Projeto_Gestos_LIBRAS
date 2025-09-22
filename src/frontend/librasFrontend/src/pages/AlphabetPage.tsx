import { useMemo, useState } from 'react'
import { LettersStrip } from '@/features/alphabet'
import lettersMap from '@/shared/assets/lettersMap'
import { makeMessageSender } from '@/features/chatbot' // reusa o mesmo endpoint /chat/send
import { Typography } from '@/shared/config/components/Typography'

export default function AlphabetPage() {
  const sender = useMemo(() => makeMessageSender(), [])
  const [letters, setLetters] = useState<string[]>([])
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)

  async function onGenerate() {
    const t = text.trim()
    if (!t) return
    setLoading(true)
    try {
      const { letters: next } = await sender.send(t, 'alphabet')
      setLetters(next)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ minHeight: '100dvh', background: '#f3f4f6', padding: 24 }}>
      <div style={{ maxWidth: 960, margin: '0 auto' }}>
        <Typography as="h1" size="2xl" bold>Faixa de Letras</Typography>
        <Typography as="p" size="sm" color="#6b7280">
          Digite uma palavra e veja as imagens das letras correspondentes.
        </Typography>

        <div style={{ display: 'flex', gap: 8, marginTop: 16 }}>
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Ex.: amor"
            style={{ flex: 1, border: '1px solid #e5e7eb', borderRadius: 12, padding: '10px 12px' }}
            onKeyDown={(e) => e.key === 'Enter' && onGenerate()}
          />
          <button
            onClick={onGenerate}
            disabled={loading}
            style={{ padding: '10px 16px', borderRadius: 12, color: '#fff', background: loading ? '#9ca3af' : '#111' }}
          >
            {loading ? 'Gerando...' : 'Gerar'}
          </button>
        </div>

        <div style={{ marginTop: 16 }}>
          <LettersStrip letters={letters} images={lettersMap} />
        </div>
      </div>
    </div>
  )
}
