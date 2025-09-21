import { api } from '@/shared/config/api'
import { ENDPOINTS } from '@/shared/config/endpoints'
import type { IMessageSender, SendResult } from '../domain/ports'

export class RestMessageSender implements IMessageSender {
  async send(text: string, sessionId?: string): Promise<SendResult> {
    const { data } = await api.post(ENDPOINTS.chatbot.send, { text, sessionId })
    // backend retorna { messages: ChatMessage[], letters: string[] }
    return {
      messages: data?.messages ?? [],
      letters: data?.letters ?? [],
    }
  }
}
