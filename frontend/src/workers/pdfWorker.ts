import { loadPyodide } from 'pyodide'

self.onmessage = async (event) => {
  const files: File[] = event.data

  try {
    const baseURL = new URL(
      import.meta.env.BASE_URL,
      self.location.origin
    )

    const pyodide = await loadPyodide({
      indexURL: new URL('pyodide/', baseURL).href,
    })

    const response = await fetch(
      new URL('python.zip', baseURL)
    )

    if (!response.ok) {
      throw new Error('Unable to load PDF tools.')
    }

    const archive = await response.arrayBuffer()

    pyodide.unpackArchive(archive, 'zip')

    const documents = []

    for (const file of files) {
      const buffer = await file.arrayBuffer()
      documents.push(new Uint8Array(buffer))
    }

    pyodide.globals.set('documents', documents)

    const result = pyodide.runPython(`
from merger import merge_pdf_bytes

pdf_files = [bytes(doc.to_py()) for doc in documents]
merge_pdf_bytes(pdf_files)
    `)

    const mergedPDF = new Uint8Array(result.toJs())

    result.destroy()

    self.postMessage({
      success: true,
      data: mergedPDF,
    })
  } catch (error) {
    console.error(error)

    self.postMessage({
      success: false,
      error: 'We could not merge your PDFs. Please check your files.',
    })
  }
}