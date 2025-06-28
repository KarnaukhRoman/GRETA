import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true, // Позволяет подключаться с других устройств
    strictPort: true, // Использует только указанный порт
    hmr: {
      port: 5173, // Hot Module Replacement на том же порту
    },
  },
})
