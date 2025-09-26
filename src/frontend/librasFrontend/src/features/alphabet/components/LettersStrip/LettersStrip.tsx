// src/features/alphabet/components/LettersStrip/LettersStrip.tsx
import styled from 'styled-components'
import { HTMLAttributes, useEffect, useMemo, useState } from 'react'

const Bar = styled.div<{ $padding: number; $barH: number }>`
  background: #c6ecec;
  border-radius: 20px;
  padding: ${({ $padding }) => $padding}px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.06);
  overflow: hidden;                 /* ⛔️ sem scroll */
  min-height: ${({ $barH }) => $barH}px;  /* ✅ altura fixa da barra */
`

const Items = styled.div<{ $gap: number }>`
  display: flex;
  align-items: center;
  justify-content: center;          /* ✅ sempre no centro */
  gap: ${({ $gap }) => $gap}px;
  flex: 1;
  min-width: 0;
  overflow: hidden;
`

const Tile = styled.button<{ $size: number }>`
  all: unset;
  width: ${({ $size }) => $size}px;
  height: ${({ $size }) => $size}px;
  border-radius: ${({ $size }) => Math.round($size * 0.22)}px;
  background: #fff;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  display: flex;                    /* ✅ centra o conteúdo */
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
  cursor: pointer;
  &:active { transform: translateY(1px); }
`

const Img = styled.img<{ $imgSize: number }>`
  width: ${({ $imgSize }) => $imgSize}px;   /* ✅ tamanho FIXO da imagem */
  height: ${({ $imgSize }) => $imgSize}px;  /* (não depende do arquivo) */
  object-fit: contain;
  user-select: none;
  pointer-events: none;
  display: block;
`

const Fallback = styled.span<{ $size: number }>`
  font-weight: 700;
  font-size: ${({ $size }) => Math.round($size * 0.36)}px;
  color: #111;
`

const NavButton = styled.button<{ $size: number }>`
  all: unset;
  width: ${({ $size }) => $size}px;
  height: ${({ $size }) => $size}px;
  border-radius: 9999px;
  background: rgba(255,255,255,0.95);
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  display: grid; place-items: center;
  cursor: pointer; user-select: none;
  padding-bottom: 2px;

  &[disabled] { opacity: .4; cursor: default; pointer-events: none; }
`

type Props = {
  letters: string[]
  images?: Record<string, string>
  onSelectLetter?: (letter: string) => void
  pageSize?: number
  tileSize?: number     // tamanho do card
  gap?: number
  padding?: number
  navButtonSize?: number
} & HTMLAttributes<HTMLDivElement>

export function LettersStrip({
  letters,
  images,
  onSelectLetter,
  pageSize = 3,
  tileSize = 110,        // cards grandes por padrão
  gap = 18,
  padding = 18,
  navButtonSize = 48,
  ...rest
}: Props) {
  const [start, setStart] = useState(0)

  useEffect(() => { setStart(0) }, [letters])

  const end = useMemo(() => Math.min(start + pageSize, letters.length), [start, pageSize, letters.length])
  const visible = useMemo(() => letters.slice(start, end), [letters, start, end])

  const canPrev = start > 0
  const canNext = end < letters.length

  const prev = () => setStart((s) => Math.max(0, s - pageSize))
  const next = () => setStart((s) => letters.length <= pageSize ? 0 : Math.min(letters.length - pageSize, s + pageSize))

  const imgSize = Math.round(tileSize * 0.86)         // ✅ imagem sempre proporcional ao card
  const barHeight = tileSize + padding * 2            // ✅ barra mantém a mesma altura

  return (
    <Bar $padding={padding} $barH={barHeight} {...rest}>
      <NavButton $size={navButtonSize} onClick={prev} disabled={!canPrev} aria-label="Voltar" title="Voltar">‹</NavButton>

      <Items $gap={gap}>
        {visible.map((l, idx) => {
          const key = l.toLowerCase()
          const src = images?.[key]
          return (
            <Tile key={`${key}-${start + idx}`} $size={tileSize} onClick={() => onSelectLetter?.(key)}>
              {src
                ? <Img $imgSize={imgSize} src={src} alt={`Letra ${key}`} />
                : <Fallback $size={tileSize}>{key.toUpperCase()}</Fallback>}
            </Tile>
          )
        })}
      </Items>

      <NavButton $size={navButtonSize} onClick={next} disabled={!canNext} aria-label="Avançar" title="Avançar">›</NavButton>
    </Bar>
  )
}
