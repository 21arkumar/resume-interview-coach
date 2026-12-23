import { useEffect, useState } from 'react'
import MatchForm from './features/resume-match/MatchForm'

const API_URL = import.meta.env.VITE_API_URL

export default function App() {
  const [status, setStatus] = useState('checking...')

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((res) => res.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus('unreachable'))
  }, [])

  return (
    <main className="mx-auto max-w-xl p-8">
      <h1 className="text-2xl font-bold">Resume & Interview Coach</h1>
      <p className="mt-4">API: {status}</p>
      <MatchForm />
    </main>
  )
}
