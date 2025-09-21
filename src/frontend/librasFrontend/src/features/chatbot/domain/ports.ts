import { ChatMessage } from './models';

export interface IMessageSender {
  send(text: string, sessionId?: string): Promise<ChatMessage[]>;
}
