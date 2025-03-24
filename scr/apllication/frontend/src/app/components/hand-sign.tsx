import type { ReactNode } from "react"

interface HandSignProps {
  children: ReactNode
  status?: "correct" | "incorrect" | "none"
}

export function HandSign({ children, status = "none" }: HandSignProps) {
  return (
    <div className="flex flex-col items-center">
      {status === "correct" && (
        <svg viewBox="0 0 24 24" className="h-6 w-6 text-green-500" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M5 12l5 5L20 7" />
        </svg>
      )}
      {status === "incorrect" && (
        <svg viewBox="0 0 24 24" className="h-6 w-6 text-red-500" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M18 6L6 18" />
          <path d="M6 6l12 12" />
        </svg>
      )}
      <div className="h-12 w-12 text-gray-700">{children}</div>
    </div>
  )
}

