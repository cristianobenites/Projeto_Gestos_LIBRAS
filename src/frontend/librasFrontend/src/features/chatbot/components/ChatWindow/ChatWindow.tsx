import styled from 'styled-components';
import type { ChatMessage } from '../../domain/models';
import { Typography } from '@/shared/config/components/Typography';

const Wrap = styled.div`
  padding: 16px;
  overflow: auto;
`;

const Bubble = styled.div<{ role: ChatMessage['role'] }>`
  max-width: 75%;
  padding: 10px 12px;
  border-radius: 14px;
  margin: 6px 0;
  white-space: pre-wrap;
  line-height: 1.35;
  ${({ role }) =>
    role === 'user'
      ? `margin-left: auto; background:#111; color:#fff;`
      : `margin-right: auto; background:#f3f4f6; color:#111;`}
`;

const System = styled.div`
  text-align: center;
  color: #6b7280;
  font-size: 12px;
  margin: 8px 0;
`;

type Props = { messages: ChatMessage[]; isSending?: boolean };

export function ChatWindow({ messages, isSending }: Props) {
  return (
    <Wrap>
      {messages.map((m) =>
        m.role === 'system' ? (
          <System key={m.id}>{m.content}</System>
        ) : (
      <Bubble key={m.id} role={m.role}>
        <Typography size="md" color={m.role === 'user' ? '#fff' : '#111'}>
          {m.content}
        </Typography>
      </Bubble>
        ),
      )}
      {isSending && <System>backend digitando…</System>}
    </Wrap>
  );
}
