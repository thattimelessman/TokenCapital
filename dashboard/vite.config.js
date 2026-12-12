import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// OWNER: Archita
// Standard Vite + React config. The /api proxy below means the dashboard
// can call fetch('/api/...') during development and Vite forwards it to
// the FastAPI gateway (Agraj's module) running on port 8000, avoiding
// CORS headaches without needing to configure CORS on the backend yet.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
