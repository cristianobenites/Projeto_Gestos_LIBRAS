import { api } from '@/shared/config/api';
import { ENDPOINTS } from '@/shared/config/endpoints';
import type { IMessageSender } from '../domain/ports';
import type { ChatMessage, ChatSendResponse } from '../domain/models';

function toArray<T>(x: T | T[]): T[] {
  return Array.isArray(x) ? x : [x];
}

export class RestMessageSender implements IMessageSender {
  async send(text: string, sessionId?: string): Promise<ChatMessage[]> {
    const { data } = await api.post<ChatSendResponse | ChatMessage | { message: ChatMessage }>(
      ENDPOINTS.chatbot.send,
      { text, sessionId }
    );

    // tolerante a formatos comuns de resposta
    if ((data as ChatSendResponse).messages) {
      return (data as ChatSendResponse).messages;
    }
    if ((data as { message: ChatMessage }).message) {
      return [(data as { message: ChatMessage }).message];
    }
    return toArray(data as ChatMessage);
  }
}
