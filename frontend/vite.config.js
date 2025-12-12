import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        // strip the /api prefix before proxying to backend
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
