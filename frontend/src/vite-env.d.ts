/// <reference types="vite/client" />

// Declares our VITE_ environment variables so TypeScript knows their types.
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
