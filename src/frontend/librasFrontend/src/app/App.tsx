import { BrowserRouter, Routes, Route } from 'react-router-dom'
import ChatbotPage from '@/pages/ChatbotPage'
import HomePage from '@/pages/HomePage'
import AlphabetPage from '@/pages/AlphabetPage'
import { createGlobalStyle } from 'styled-components'

const GlobalStyle = createGlobalStyle`
  html, body, #root {
    height: 100%;
    overflow: hidden;
  }
  body { margin: 0; }
  * { box-sizing: border-box; }
`

export default function App() {
  return (
    <>
      <GlobalStyle />
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ChatbotPage />} />
          <Route path="/chat" element={<ChatbotPage />} />
          <Route path="/home" element={<HomePage />} />
          <Route path="/alphabet" element={<AlphabetPage />} />
        </Routes>
      </BrowserRouter>
    </>
  )
}
