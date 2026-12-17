import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // During development, forward /api requests to the FastAPI backend.
    // The browser only ever talks to the Vite server (one origin), so no CORS
    // is involved locally. In production the frontend uses VITE_API_BASE_URL.
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
  test: {
    environment: 'jsdom', // A simulated browser DOM for component tests
    setupFiles: ['./src/test/setup.ts'],
  },
})
