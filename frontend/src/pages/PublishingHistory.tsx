import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'

import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import type { MockPost } from '../types'
import { formatDate, errorMessage } from '../utils/format'

import StatusBadge from '../components/StatusBadge'

import {
  PageHeader,
  ErrorMessage,
  EmptyState,
  Loading,
} from '../components/UI'

export default function PublishingHistory() {
  const [params] = useSearchParams()
  const [jobId, setJobId] = useState(params.get('job') || '')
  const [mockPost, setMockPost] = useState<MockPost | null>(null)
  const [mockError, setMockError] = useState('')

  const mockId = params.get('mock')

  const attempts = useQuery(api.attempts, 5000)
  const jobs = useQuery(api.jobs, 5000)

  useEffect(() => {
    let active = true

    if (mockId && /^\d+$/.test(mockId)) {
      api.mockPost(Number(mockId))
        .then(result => {
          if (active) setMockPost(result)
        })
        .catch(err => {
          if (active) setMockError(errorMessage(err))
        })
    }

    return () => {
      active = false
    }
  }, [mockId])

  const visible = attempts.data?.filter(
    attempt => !jobId || String(attempt.job_id) === jobId,
  )

  const selectedJob = jobs.data?.find(
    job => String(job.id) === jobId,
  )

  return (
    <>
      <PageHeader
        title="Publishing History"
        description="Inspect publishing attempts and external delivery outcomes."
      />

      <ErrorMessage message={attempts.error || jobs.error || mockError} />

      {mockId && mockPost && (
        <section className="panel mb-6">
          <h2 className="font-semibold">
            Mock publication #{mockPost.id}
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            {mockPost.platform} · {formatDate(mockPost.created_at)}
          </p>

          <p className="mt-4 whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-sm">
            {mockPost.caption}
          </p>

          <p className="mt-3 break-all text-xs text-slate-500">
            Idempotency key: {mockPost.idempotency_key}
          </p>
        </section>
      )}

      <section className="panel mb-6">
        <label htmlFor="job-filter" className="field-label">
          Filter by job
        </label>

        <select
          id="job-filter"
          className="field"
          value={jobId}
          onChange={e => setJobId(e.target.value)}
        >
          <option value="">All jobs</option>

          {jobs.data?.map(job => (
            <option key={job.id} value={job.id}>
              Job #{job.id} — {job.adapter_name}
            </option>
          ))}
        </select>

        {selectedJob && (
          <div className="mt-4 space-y-2 rounded-lg bg-slate-50 p-4 text-sm">
            <StatusBadge status={selectedJob.status} />

            <p>External ID: {selectedJob.external_id || '—'}</p>

            <p className="break-all">
              Idempotency key: {selectedJob.idempotency_key}
            </p>

            <p>
              Next retry: {formatDate(selectedJob.next_attempt_at)}
            </p>

            <p>
              Lease expiry: {formatDate(selectedJob.lease_expires_at)}
            </p>

            {selectedJob.status === 'uncertain' && (
              <p className="font-medium text-amber-700">
                Manual reconciliation is required. Do not blindly republish this job.
              </p>
            )}
          </div>
        )}
      </section>

      {attempts.loading && <Loading />}

      {visible?.length === 0 && (
        <EmptyState message="No publishing attempts found." />
      )}

      <div className="panel overflow-x-auto">
        <table className="w-full">
          <thead className="table-head">
            <tr>
              {[
                'Job',
                'Attempt',
                'Result',
                'Timestamp',
                'Error details',
              ].map(label => (
                <th key={label} className="px-4 py-3">
                  {label}
                </th>
              ))}
            </tr>
          </thead>

          <tbody>
            {visible?.map(attempt => (
              <tr key={attempt.id}>
                <td className="table-cell">#{attempt.job_id}</td>
                <td className="table-cell">{attempt.attempt_number}</td>
                <td className="table-cell">
                  <StatusBadge status={attempt.result} />
                </td>
                <td className="table-cell">
                  {formatDate(attempt.created_at)}
                </td>
                <td className="table-cell min-w-40">
                  {attempt.error || '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
