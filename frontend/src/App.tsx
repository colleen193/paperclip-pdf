import { useState } from 'react'
import { loadPyodide } from 'pyodide'
import './App.css'

function App() {
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function testPython() {
    setLoading(true)
    setMessage('Loading Python...')

    try {
      const pyodide = await loadPyodide({
        indexURL: new URL(
          `${import.meta.env.BASE_URL}pyodide/`,
          window.location.origin
        ).href,
      })

      const result = pyodide.runPython(`
import sys
"Python " + sys.version.split()[0] + " is running in your browser!"
      `)

      setMessage(result)
    } catch (error) {
      console.error(error)
      setMessage('Unable to load Python.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <h1>PaperClip PDF</h1>

      <button onClick={testPython} disabled={loading}>
        {loading ? 'Loading...' : 'Test Python'}
      </button>

      <p role="status">{message}</p>
    </main>
  )
}

export default App