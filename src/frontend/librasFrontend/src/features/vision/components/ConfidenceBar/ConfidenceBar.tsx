import { Typography } from '@/shared/config/components/Typography'
import styled from 'styled-components'

const Card = styled.div`
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 10px 12px;
  background: #fff;
`

const Row = styled.div`
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
`

const Track = styled.div`
  width: 100%;
  height: 10px;
  background: #eef2f7;
  border-radius: 9999px;
  overflow: hidden;
`

const Fill = styled.div<{ pct: number; color: string }>`
  width: ${({ pct }) => pct}%;
  height: 100%;
  background: ${({ color }) => color};
  transition: width 200ms ease;
`

type Pred = { label: string; confidence: number } | null

export type ConfidenceBarProps = {
  prediction: Pred
}

function colorFor(pct: number) {
  if (pct < 40) return '#ef4444'  // vermelho
  if (pct < 70) return '#f59e0b'  // amarelo
  return '#10b981'                // verde
}

export default function ConfidenceBar({ prediction }: ConfidenceBarProps) {
  const pct = Math.round((prediction?.confidence ?? 0) * 100)
  const label = prediction?.label?.toUpperCase() ?? '—'
  const color = colorFor(pct)

  return (
    <Card aria-label="Confiança da predição atual">
      <Row>
        <Typography size="lg" bold>
          Letra: {label}
        </Typography>
        <Typography size="sm" color="#6b7280">
          {pct}% confiança
        </Typography>
      </Row>
      <Track role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct}>
        <Fill pct={pct} color={color} />
      </Track>
    </Card>
  )
}
