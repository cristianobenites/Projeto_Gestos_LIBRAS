import styled from 'styled-components'
import { useCallback, useEffect, useRef, useState } from 'react'
import { getPrediction, startDetect, stopDetect, streamUrl } from '../../api/vision.client'

const Wrap = styled.div`
  height: 100%;
  display: grid;
  grid-template-rows: auto 1fr;
  gap: 12px;
  min-height: 0;
`

const Controls = styled.div`
  display: flex;
  gap: 8px;
  align-items: center;
`

const Btn = styled.button<{ $variant?: 'primary' | 'soft' | 'danger' }>`
  all: unset;
  padding: 10px 14px;
  border-radius: 12px;
  cursor: pointer;
  user-select: none;
  font-weight: 600;
  color: #fff;
  background: ${({ $variant }) =>
    $variant === 'danger' ? '#e11d48' : $variant === 'soft' ? '#64748b' : '#111'};
  opacity: ${({ disabled }) => (disabled ? 0.5 : 1)};
`

const VideoBox = styled.div`
  border-radius: 16px;
  background: #000;
  overflow: hidden;
  min-height: 0;
  display: grid;
  place-items: center;
`

const StreamImg = styled.img`
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #000;
  display: block;
`

type Props = {
  /** Envia um texto como se fosse uma mensagem do assistente no chatbot */
  onAssistantMessage?: (content: string) => void
}

export default function VisionPanel({ onAssistantMessage }: Props) {
  const [running, setRunning] = useState(false)
  const [imgSrc, setImgSrc] = useState<string | null>(null)
  const pollRef = useRef<number | null>(null)
  const lastMsgRef = useRef<string>('') // evita mensagens repetidas demais

  const begin = useCallback(async () => {
    try {
      await startDetect({ camera_index: 0, target_fps: 30 })
      setImgSrc(streamUrl())
      setRunning(true)
      onAssistantMessage?.('🟢 Detecção iniciada. Enquadre a mão frente à câmera.')
      // inicia polling de /prediction
      if (pollRef.current) window.clearInterval(pollRef.current)
      pollRef.current = window.setInterval(async () => {
        try {
          const data = await getPrediction()
          if (data?.status === 'ok') {
            // mensagem amigável do backend
            if (data.message && data.message !== lastMsgRef.current) {
              lastMsgRef.current = data.message
              onAssistantMessage?.(data.message)
            }
          }
        } catch {
          /* silencia erros intermitentes de polling */
        }
      }, 800)
} catch (err) {
  if (import.meta.env.DEV) console.error(err)
  onAssistantMessage?.('❌ Não foi possível iniciar a detecção.')
}

  }, [onAssistantMessage])

  const end = useCallback(async () => {
    try {
      await stopDetect()
    } finally {
      setRunning(false)
      setImgSrc(null)
      if (pollRef.current) window.clearInterval(pollRef.current)
      pollRef.current = null
      lastMsgRef.current = ''
      onAssistantMessage?.('⛔️ Detecção parada.')
    }
  }, [onAssistantMessage])

  // cleanup ao desmontar
  useEffect(() => {
    return () => {
      if (pollRef.current) window.clearInterval(pollRef.current)
    }
  }, [])

  return (
    <Wrap>
      <Controls>
        <Btn onClick={begin} disabled={running} $variant="primary">Iniciar gravação</Btn>
        <Btn onClick={end} disabled={!running} $variant="danger">Parar</Btn>
        {!running && <Btn onClick={() => setImgSrc(streamUrl())} $variant="soft">Atualizar preview</Btn>}
      </Controls>

      <VideoBox>
        {imgSrc ? <StreamImg src={imgSrc} alt="stream de vídeo" /> : <span style={{ color: '#94a3b8' }}>Pré-visualização</span>}
      </VideoBox>
    </Wrap>
  )
}
