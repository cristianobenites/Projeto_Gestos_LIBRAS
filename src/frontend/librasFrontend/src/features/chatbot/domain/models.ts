export type ChatRole = 'user' | 'assistant' | 'system';

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  createdAt: string; // ISO string
}

export interface ChatSendRequest {
  text: string;
  sessionId?: string;
}

export interface ChatSendResponse {
  // seu backend pode devolver 1 ou N mensagens
  messages: ChatMessage[];
}
