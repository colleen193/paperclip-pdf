import { useEffect, useRef, useState } from 'react'
import './App.css'

function App() {
  const [files, setFiles] = useState<File[]>([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [downloadURL, setDownloadURL] = useState('')

  const workerRef = useRef<Worker | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    return () => {
      if (downloadURL) {
        URL.revokeObjectURL(downloadURL)
      }
    }
  }, [downloadURL])

  useEffect(() => {
    return () => {
      workerRef.current?.terminate()
    }
  }, [])

  function handleFileSelection(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const selectedFiles = Array.from(event.target.files ?? [])

    setFiles((previousFiles) => [...previousFiles, ...selectedFiles])

    setMessage('')
    setDownloadURL('')

    event.target.value = ''
  }

  function mergeFiles() {
    if (files.length < 2) {
      setMessage('Please select at least two PDF files.')
      return
    }

    setLoading(true)
    setMessage('Merging your documents...')
    setDownloadURL('')

    const worker = new Worker(
      new URL('./workers/pdfWorker.ts', import.meta.url),
      { type: 'module' }
    )

    workerRef.current = worker

    worker.onmessage = (event) => {
      const result = event.data

      if (result.success) {
        const blob = new Blob([result.data], {
          type: 'application/pdf',
        })

        const url = URL.createObjectURL(blob)

        setDownloadURL(url)
        setMessage('Your PDF is ready.')
      } else {
        setMessage(result.error)
      }

      setLoading(false)
      worker.terminate()
      workerRef.current = null
    }

    worker.onerror = () => {
      setMessage('Something went wrong. Please try again.')
      setLoading(false)
      worker.terminate()
      workerRef.current = null
    }

    worker.postMessage(files)
  }

  function removeFile(index: number) {
  setFiles((previousFiles) =>
    previousFiles.filter((_, i) => i !== index)
  )

  setMessage('')
  setDownloadURL('')
}

  function clearFiles() {
    workerRef.current?.terminate()
    workerRef.current = null

    setFiles([])
    setDownloadURL('')
    setMessage('')
    setLoading(false)

    if (inputRef.current) {
      inputRef.current.value = ''
    }
  }

  return (
    <main>
      <h1>PaperClip PDF</h1>

      <h2>Merge PDF</h2>

      <p>Combine multiple PDF files into one document.</p>

      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        multiple
        disabled={loading}
        onChange={handleFileSelection}
      />

      {files.length > 0 && (
      <ul>
        {files.map((file, index) => (
          <li key={index}>
            {file.name}

            <button
              onClick={() => removeFile(index)}
              disabled={loading}
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
      )}

      <button
        onClick={mergeFiles}
        disabled={loading || files.length < 2}
      >
        {loading ? 'Merging...' : 'Merge PDF'}
      </button>

      <button onClick={clearFiles}>
        Clear files
      </button>

      <p role="status">{message}</p>

      {downloadURL && (
        <a href={downloadURL} download="merged.pdf">
          Download PDF
        </a>
      )}
    </main>
  )
}

export default App