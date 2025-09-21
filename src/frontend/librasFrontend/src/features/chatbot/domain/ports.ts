import { ChatMessage } from './models'

export type SendResult = {
  messages: ChatMessage[]
  letters: string[]
}

export interface IMessageSender {
  send(text: string, sessionId?: string): Promise<SendResult>
}
