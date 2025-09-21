import { BrowserRouter, Routes, Route } from 'react-router-dom'
import ChatbotPage from '@/pages/ChatbotPage'
import HomePage from '@/pages/HomePage' // opcional

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<ChatbotPage />} />
        <Route path="/chat" element={<ChatbotPage />} />
        <Route path="/home" element={<HomePage />} />
      </Routes>
    </BrowserRouter>
  )
}