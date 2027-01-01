import { useState } from 'react'
import { loadPyodide } from 'pyodide'
import './App.css'

function App() {
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function testMerger() {
    setLoading(true)
    setMessage('Loading Python...')

    try {
      const pyodide = await loadPyodide({
        indexURL: new URL(
          `${import.meta.env.BASE_URL}pyodide/`,
          window.location.origin
        ).href,
      })

      setMessage('Loading PDF tools...')

      const response = await fetch(
        `${import.meta.env.BASE_URL}python.zip`
      )

      if (!response.ok) {
        throw new Error('Unable to load Python package.')
      }

      const archive = await response.arrayBuffer()

      pyodide.unpackArchive(archive, 'zip')

      setMessage('Testing PDF merger...')

      const result = pyodide.runPython(`
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from merger import merge_pdf_bytes

def create_test_pdf(num_pages):
    writer = PdfWriter()

    for _ in range(num_pages):
        writer.add_blank_page(width=612, height=792)

    output = BytesIO()
    writer.write(output)
    writer.close()

    return output.getvalue()

first = create_test_pdf(2)
second = create_test_pdf(3)

merged = merge_pdf_bytes([first, second])
reader = PdfReader(BytesIO(merged))

page_count = len(reader.pages)

assert page_count == 5

f"Success! Merged PDF contains {page_count} pages."
      `)

      setMessage(result)
    } catch (error) {
      console.error(error)
      setMessage('Unable to complete PDF merge.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <h1>PaperClip PDF</h1>

      <button onClick={testMerger} disabled={loading}>
        {loading ? 'Processing...' : 'Test PDF Merger'}
      </button>

      <p role="status">{message}</p>
    </main>
  )
}

export default App