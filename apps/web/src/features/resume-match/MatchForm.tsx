import { useState } from 'react'
import type { components } from '../../shared/types/api'

type Schemas = components['schemas']

const API_URL = import.meta.env.VITE_API_URL

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`Request failed (${res.status})`)
  return res.json()
}

export default function MatchForm() {
  const [resume, setResume] = useState('')
  const [job, setJob] = useState('')
  const [report, setReport] = useState<Schemas['MatchReport'] | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleMatch() {
    setError('')
    setReport(null)
    setLoading(true)
    try {
      const { resumeId } = await postJson<Schemas['ResumeCreated']>(
        '/api/resumes',
        { text: resume },
      )
      const match = await postJson<Schemas['MatchCreated']>('/api/matches', {
        resumeId,
        jobDescription: job,
      })
      setReport(match.report)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  const box = 'mt-4 h-40 w-full rounded border p-3'

  return (
    <section>
      <textarea className={box} placeholder="Paste resume (min 50 characters)"
        value={resume} onChange={(e) => setResume(e.target.value)} />
      <textarea className={box} placeholder="Paste job description (min 50 characters)"
        value={job} onChange={(e) => setJob(e.target.value)} />

      <button className="mt-4 rounded bg-black px-4 py-2 text-white disabled:opacity-50"
        onClick={handleMatch} disabled={loading}>
        {loading ? 'Matching...' : 'Match'}
      </button>

      {error && <p className="mt-4 text-red-600">{error}</p>}

      {report && (
        <div className="mt-6">
          <p className="font-bold">Coverage: {Math.round(report.coverageScore * 100)}%</p>
          <p>Matched: {report.matchedSkills.join(', ')}</p>
          <p>Missing: {report.missingKeywords.join(', ')}</p>
        </div>
      )}
    </section>
  )
}