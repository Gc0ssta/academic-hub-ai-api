import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const port = Number(process.env.ACADEMIC_API_PORT ?? 8000)

export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    proxy: {
      '/availability': 'http://127.0.0.1:' + port,
    },
  },
})
