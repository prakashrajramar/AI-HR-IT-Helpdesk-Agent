export async function askHelpdesk(message) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), 45000)
  try {
    const response = await fetch('http://127.0.0.1:8000/chat', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message}),
      signal: controller.signal
    })
    if (!response.ok) {
      throw new Error('Helpdesk returned HTTP ' + response.status + '. Check the backend terminal and retry.')
    }
    const data = await response.json()
    if (typeof data?.answer !== 'string' || !data.answer.trim()) {
      throw new Error('The server returned no answer. Please retry.')
    }
    const sources = Array.isArray(data.sources)
      ? data.sources.filter(s => typeof s === 'string' && s.trim()) : []
    return {answer:data.answer.trim(), source:sources.join(' · ')}
  } catch (error) {
    if (controller.signal.aborted) throw new Error('Request timed out. Please retry.')
    if (error instanceof TypeError) throw new Error('Cannot reach FastAPI. Check port 8000 and your frontend address.')
    if (error instanceof SyntaxError) throw new Error('Invalid server response. Check the API address.')
    throw error
  } finally {
    clearTimeout(timer)
  }
}
