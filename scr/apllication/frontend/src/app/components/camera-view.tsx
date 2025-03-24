import Image from "next/image"

export function CameraView() {
  return (
    <div className="flex h-full items-center justify-center">
      <div className="relative">
        {/* Placeholder for camera feed */}
        <div className="h-64 w-64 opacity-20">
          <Image
            src="/placeholder.svg?height=256&width=256"
            alt="Camera placeholder"
            width={256}
            height={256}
            className="h-full w-full"
          />
        </div>

        {/* Overlay for detected hand */}
        <div className="absolute inset-0 flex items-center justify-center">
          {/* This would be replaced with actual hand tracking visualization */}
        </div>
      </div>
    </div>
  )
}

