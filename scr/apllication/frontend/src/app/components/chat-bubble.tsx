interface ChatBubbleProps {
    message: string
    isUser: boolean
  }
  
  export function ChatBubble({ message, isUser }: ChatBubbleProps) {
    return (
      <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
        <div className={`max-w-[80%] rounded-2xl bg-white p-3 px-4 ${isUser ? "rounded-tr-none" : "rounded-tl-none"}`}>
          <p className="text-sm">{message}</p>
        </div>
      </div>
    )
  }
  
  