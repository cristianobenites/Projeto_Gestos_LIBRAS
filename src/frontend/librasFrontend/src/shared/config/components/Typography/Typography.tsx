import styled from 'styled-components'
import type { HTMLAttributes, ElementType } from 'react'

/** Tabela de tamanhos “tokenizados” (pode ajustar livremente) */
const SIZE_MAP = {
  xs: '0.75rem',   // 12px
  sm: '0.875rem',  // 14px
  md: '1rem',      // 16px
  lg: '1.125rem',  // 18px
  xl: '1.25rem',   // 20px
  '2xl': '1.5rem', // 24px
} as const
type SizeKey = keyof typeof SIZE_MAP

export type TypographyProps = HTMLAttributes<HTMLSpanElement> & {
  /** Tamanho da letra: token (xs…2xl) OU valor CSS (ex: "18px", "1.2rem") OU número (px) */
  size?: SizeKey | string | number
  /** Cor da letra: qualquer valor CSS válido (#111, rgb(), var(--...), etc.) */
  color?: string
  /** Negrito: true/false */
  bold?: boolean
  /** Tag semântica (p, h1, h2, span, label…) */
  as?: ElementType
}

const Base = styled.span<TypographyProps>`
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Arial,
    "Noto Sans", "Helvetica Neue", "Apple Color Emoji", "Segoe UI Emoji";
  line-height: 1.4;

  font-size: ${({ size = 'md' }) =>
    typeof size === 'number'
      ? `${size}px`
      : (SIZE_MAP as Record<string, string>)[size] ?? size};

  color: ${({ color = '#111' }) => color};
  font-weight: ${({ bold = false }) => (bold ? 700 : 400)};
`

export function Typography(props: TypographyProps) {
  return <Base {...props} />
}
