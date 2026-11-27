import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    // запросы /api/* в dev уходят на FastAPI
    proxy: { '/api': 'http://localhost:8000' },
  },
})