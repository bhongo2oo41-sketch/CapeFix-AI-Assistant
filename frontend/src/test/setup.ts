// Runs before every test file.
import '@testing-library/jest-dom/vitest' // Adds matchers like toBeInTheDocument()
import { cleanup } from '@testing-library/react'
import { afterEach } from 'vitest'

afterEach(() => {
  cleanup() // Unmount rendered components so tests don't affect each other
  localStorage.clear()
})
