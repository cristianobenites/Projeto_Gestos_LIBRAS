import styled from 'styled-components'
import { PropsWithChildren, ReactNode } from 'react'

const Grid = styled.div`
  display: grid;
  grid-template-columns: 1fr 360px;
  gap: 16px;
  height: 100dvh;
  padding: 16px;
  background: #f3f4f6;
`

const Panel = styled.div`
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  overflow: hidden;
`

const Aside = styled(Panel)`
  padding: 16px;
`

type Props = PropsWithChildren<{
  sidebar: ReactNode
}>

export default function ChatbotLayout({ children, sidebar }: Props) {
  return (
    <Grid>
      <Panel>{children /* MAIN (esquerda) */}</Panel>
      <Aside>{sidebar /* SIDEBAR (direita) */}</Aside>
    </Grid>
  )
}
