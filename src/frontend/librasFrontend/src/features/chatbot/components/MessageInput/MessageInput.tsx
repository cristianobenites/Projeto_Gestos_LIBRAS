import styled from 'styled-components';
import { useState } from 'react';

const Row = styled.div`
  display: flex;
  gap: 8px;
`;

const Input = styled.input`
  flex: 1;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 10px 12px;
`;

const Button = styled.button<{ disabled?: boolean }>`
  padding: 10px 16px;
  border-radius: 12px;
  color: #fff;
  background: ${({ disabled }) => (disabled ? '#9ca3af' : '#111')};
`;

type Props = {
  onSend: (text: string) => Promise<void> | void;
  disabled?: boolean;
};

export function MessageInput({ onSend, disabled }: Props) {
  const [text, setText] = useState('');

  async function handleSend() {
    const t = text.trim();
    if (!t || disabled) return;
    setText('');
    await onSend(t);
  }

  return (
    <Row>
      <Input
        placeholder="Digite sua mensagem…"
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && handleSend()}
        disabled={disabled}
      />
      <Button onClick={handleSend} disabled={disabled}>
        Enviar
      </Button>
    </Row>
  );
}
