import styled from 'styled-components'
import { HTMLAttributes, useEffect, useMemo, useState } from 'react'

const Bar = styled.div`
  background: #c6ecec;
  border-radius: 20px;
  padding: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.06);
  overflow: hidden; /* ⛔️ sem scroll horizontal */
`

const Items = styled.div`
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
  overflow: hidden;
`

const Tile = styled.button`
  all: unset;
  width: 56px; height: 56px;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  display: grid; place-items: center;
  flex: 0 0 auto; cursor: pointer;
  &:active { transform: translateY(1px); }
`

const Img = styled.img`
  max-width: 80%; max-height: 80%;
  object-fit: contain; user-select: none; pointer-events: none;
`

const Fallback = styled.span`
  font-weight: 700; font-size: 1.1rem; color: #111;
`

const NavButton = styled.button<{ $side: 'left' | 'right' }>`
  all: unset;
  width: 36px; height: 36px;
  border-radius: 9999px;
  background: rgba(255,255,255,0.95);
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  display: grid; place-items: center;
  cursor: pointer;
  user-select: none;
  padding-bottom: 2px;

  &[disabled] {
    opacity: .4;
    cursor: default;
    pointer-events: none;
  }
`

type Props = {
  letters: string[]
  images?: Record<string, string>
  onSelectLetter?: (letter: string) => void
  /** Quantas letras por página (padrão: 3) */
  pageSize?: number
} & HTMLAttributes<HTMLDivElement>

export function LettersStrip({
  letters,
  images,
  onSelectLetter,
  pageSize = 3,
  ...rest
}: Props) {
  const [start, setStart] = useState(0)

  // ao mudar a lista de letras, volta para o início
useEffect(() => { setStart(0) }, [letters])

  const end = useMemo(
    () => Math.min(start + pageSize, letters.length),
    [start, pageSize, letters.length]
  )
  const visible = useMemo(() => letters.slice(start, end), [letters, start, end])

  const canPrev = start > 0
  const canNext = end < letters.length

  const prev = () => setStart((s) => Math.max(0, s - pageSize))
  const next = () =>
    setStart((s) =>
      letters.length <= pageSize ? 0 : Math.min(letters.length - pageSize, s + pageSize)
    )

  return (
    <Bar {...rest}>
      <NavButton
        $side="left"
        onClick={prev}
        disabled={!canPrev}
        aria-label="Voltar"
        title="Voltar"
      >
        ‹
      </NavButton>

      <Items>
        {visible.map((l, idx) => {
          const key = l.toLowerCase()
          const src = images?.[key]
          return (
            <Tile key={`${key}-${start + idx}`} onClick={() => onSelectLetter?.(key)}>
              {src ? <Img src={src} alt={`Letra ${key}`} /> : <Fallback>{key.toUpperCase()}</Fallback>}
            </Tile>
          )
        })}
      </Items>

      <NavButton
        $side="right"
        onClick={next}
        disabled={!canNext}
        aria-label="Avançar"
        title="Avançar"
      >
        ›
      </NavButton>
    </Bar>
  )
}
