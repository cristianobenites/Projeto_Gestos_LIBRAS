const modules = import.meta.glob('/src/assets/letters/*.{png,jpg,jpeg,webp,svg}', {
  eager: true,
  import: 'default',
}) as Record<string, string>

const lettersMap: Record<string, string> = {}
for (const fullPath in modules) {
  const filename = fullPath.split('/').pop()!
  const key = filename.replace(/\..+$/, '').toLowerCase()
  lettersMap[key] = modules[fullPath]
}

export default lettersMap
