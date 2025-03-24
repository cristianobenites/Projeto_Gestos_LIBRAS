"use client"

import type React from "react"

import { useState } from "react"
import { Camera, Mic, X } from "lucide-react"
import Image from "next/image"

export default function SignLanguageApp() {
  const [inputText, setInputText] = useState("")
  const [messages, setMessages] = useState([
    { text: "Dormir", isUser: false },
    { text: "Geração concluída!", isUser: true },
  ])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (inputText.trim()) {
      setMessages([...messages, { text: inputText, isUser: true }])
      setInputText("")
      // Simulando resposta do sistema
      setTimeout(() => {
        setMessages((prev) => [...prev, { text: "Processando...", isUser: false }])
      }, 1000)
    }
  }

  return (
    <div className="flex h-screen flex-col">
      {/* Top Bar */}
      <div className="flex items-center justify-end gap-4 bg-gray-300 p-4">
        <button className="rounded-md p-2 hover:bg-gray-400">
          <Camera className="h-5 w-5 text-gray-700" />
        </button>
        <button className="rounded-md p-2 hover:bg-gray-400">
          <Mic className="h-5 w-5 text-gray-700" />
        </button>
        <button className="rounded-md bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100">
          Sair
        </button>
      </div>

      {/* Main Content */}
      <div className="flex flex-1">
        {/* Left Side - Camera/Image Area */}
        <div className="relative flex-1 bg-white">
          <div className="flex h-full items-center justify-center">
            <div className="h-64 w-64 opacity-20">
              <Image
                src="/placeholder.svg?height=256&width=256"
                alt="Camera placeholder"
                width={256}
                height={256}
                className="h-full w-full"
              />
            </div>
          </div>
        </div>

        {/* Right Side - Chat Area */}
        <div className="w-80 bg-gray-400 p-4">
          <div className="flex h-full flex-col justify-between">
            <div className="flex flex-col space-y-4 overflow-y-auto">
              {messages.map((message, index) => (
                <div key={index} className={`flex ${message.isUser ? "justify-end" : "justify-start"}`}>
                  <div
                    className={`max-w-[80%] rounded-2xl bg-white p-3 px-4 ${message.isUser ? "rounded-tr-none" : "rounded-tl-none"}`}
                  >
                    <p className="text-sm">{message.text}</p>
                  </div>
                </div>
              ))}
            </div>
            <form onSubmit={handleSubmit} className="mt-4">
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Digite a palavra/frase/letra que deseja aprender"
                className="w-full rounded-full bg-white p-3 px-4 text-sm"
              />
            </form>
          </div>
        </div>
      </div>

      {/* Bottom Navigation */}
      <div className="flex h-24 bg-gray-300">
        <div className="flex w-1/5 items-center justify-center border-r border-gray-400">
          <button className="p-2">
            <svg
              viewBox="0 0 24 24"
              className="h-12 w-12 text-gray-600"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <path d="M15 18l-6-6 6-6" />
            </svg>
          </button>
        </div>

        <div className="flex w-1/5 items-center justify-center border-r border-gray-400">
          <div className="flex flex-col items-center">
            <X className="mb-1 h-8 w-8 text-red-500" />
            <svg
              viewBox="0 0 24 24"
              className="h-12 w-12 text-gray-700"
              fill="none"
              stroke="currentColor"
              strokeWidth="1"
            >
              <path d="M7 11V8a5 5 0 0110 0v3" />
              <path d="M12 13v8" />
              <path d="M9 13h6" />
            </svg>
          </div>
        </div>

        <div className="flex w-1/5 items-center justify-center border-r border-gray-400">
          <div className="flex flex-col items-center">
            <svg
              viewBox="0 0 24 24"
              className="h-6 w-6 text-green-500"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <path d="M5 12l5 5L20 7" />
            </svg>
            <svg
              viewBox="0 0 24 24"
              className="h-12 w-12 text-gray-700"
              fill="none"
              stroke="currentColor"
              strokeWidth="1"
            >
              <path d="M7 11V8a5 5 0 0110 0v3" />
              <path d="M21 11l-9 9-9-9" />
            </svg>
          </div>
        </div>

        <div className="flex w-1/5 items-center justify-center border-r border-gray-400">
          <div className="flex flex-col items-center">
            <svg
              viewBox="0 0 24 24"
              className="h-6 w-6 text-green-500"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <path d="M5 12l5 5L20 7" />
            </svg>
            <svg
              viewBox="0 0 24 24"
              className="h-12 w-12 text-gray-700"
              fill="none"
              stroke="currentColor"
              strokeWidth="1"
            >
              <path d="M18 11V8a5 5 0 00-10 0v3" />
              <path d="M7 11l5 5 5-5" />
            </svg>
          </div>
        </div>

        <div className="flex w-1/5 items-center justify-center">
          <button className="p-2">
            <svg
              viewBox="0 0 24 24"
              className="h-12 w-12 text-gray-600"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <path d="M9 18l6-6-6-6" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  )
}

