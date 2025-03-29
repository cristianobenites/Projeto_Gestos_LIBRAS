// components/TopBar.tsx
import { Video, Mic, LogOut } from "lucide-react";

export default function TopBar() {
  return (
    <div className="w-full h-[83px] bg-[#BFBABA] flex items-center justify-end px-6 gap-4">
      {/* Ícone de vídeo */}
      <div className="w-[34px] h-[36px] bg-white flex items-center justify-center rounded">
        <Video className="text-[#5F6368]" size={20} />
      </div>

      {/* Ícone de microfone */}
      <div className="w-[36px] h-[32px] bg-white flex items-center justify-center rounded">
        <Mic className="text-[#5F6368]" size={20} />
      </div>

      {/* Botão "Sair" */}
      <button className="w-[90px] h-[58px] bg-white rounded-[30px] text-[#000000] text-sm font-medium flex items-center justify-center hover:bg-gray-200 transition">
        Sair
      </button>
    </div>
  );
}
