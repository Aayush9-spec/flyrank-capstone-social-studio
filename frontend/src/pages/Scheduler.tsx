import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'

import {
  formatDate,
  localDateTimeValue,
  platformNames,
  errorMessage,
  safeExternalUrl,
} from '../utils/format'

import StatusBadge from '../components/StatusBadge'

import {
  PageHeader,
  ErrorMessage,
  SuccessMessage,
  Loading,
  EmptyState,
} from '../components/UI'

export default function Scheduler() {
  const [params] = useSearchParams()

  const [variantId, setVariantId] = useState(
    params.get('variant') || '',
  )

  const [scheduledAt, setScheduledAt] = useState(
  () => localDateTimeValue(new Date(Date.now() + 120000)),
  )

  const [confirmed, setConfirmed] = useState(false)
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')
  const [message, setMessage] = useState('')
  const [filter, setFilter] = useState('all')

  const approved = useQuery(async () => {
    const campaigns = await api.campaigns()

    const groups = await Promise.all(
      campaigns.map(campaign => api.variants(campaign.id)),
    )

    return groups.flat().filter(
      variant => variant.status === 'approved',
    )
  })

  const jobs = useQuery(api.jobs, 5000)

  const selected = approved.data?.find(
    variant => String(variant.id) === variantId,
  )

  async function submit(event: FormEvent) {
    event.preventDefault()

    setFailure('')
    setMessage('')

    const date = new Date(scheduledAt)

    if (
      !selected ||
      !confirmed ||
      Number.isNaN(date.getTime()) ||
      date.getTime() <= Date.now()
    ) {
      setFailure('Select an approved variant and a future time, then confirm.')
      return
    }

    setBusy(true)

    try {
      const job = await api.schedule(
        selected.id,
        date.toISOString(),
      )

      setMessage(`Job #${job.id} scheduled successfully.`)
      setConfirmed(false)

      await jobs.refresh()
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function cancel(id: number) {
    if (!window.confirm(`Cancel scheduled job #${id}?`)) {
      return
    }

    setBusy(true)
    setFailure('')
    setMessage('')

    try {
      await api.cancelJob(id)
      setMessage(`Job #${id} cancelled.`)
      await jobs.refresh()
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  const visibleJobs = jobs.data?.filter(
    job => filter === 'all' || job.status === filter,
  )

  return (
    <>
      <PageHeader
        title="Scheduler"
        description="Schedule approved content and monitor durable publishing jobs."
      />

      <ErrorMessage message={failure || approved.error || jobs.error} />
      <SuccessMessage message={message} />

      <form onSubmit={submit} className="panel mb-6">
        <h2 className="mb-4 font-semibold">Schedule publication</h2>

        <label htmlFor="variant" className="field-label">
          Approved variant
        </label>

        <select
          id="variant"
          className="field mb-4"
          required
          value={variantId}
          disabled={busy}
          onChange={e => {
            setVariantId(e.target.value)
            setConfirmed(false)
          }}
        >
          <option value="">Select approved content</option>

          {approved.data?.map(variant => (
            <option key={variant.id} value={variant.id}>
              #{variant.id} — {platformNames[variant.platform]}
            </option>
          ))}
        </select>

        <label htmlFor="scheduled-at" className="field-label">
          Scheduled date and time (local timezone)
        </label>

        <input
          id="scheduled-at"
          type="datetime-local"
          className="field mb-4"
          required
          value={scheduledAt}
          min={localDateTimeValue(new Date())}
          onChange={e => {
            setScheduledAt(e.target.value)
            setConfirmed(false)
          }}
        />

        {selected && (
          <div className="mb-4 rounded-lg border border-slate-200 bg-slate-50 p-4">
            <p className="mb-2 text-xs font-semibold uppercase text-slate-500">
              Caption snapshot
            </p>

            <p className="whitespace-pre-wrap text-sm">
              {selected.caption}
            </p>
          </div>
        )}

        <label className="mb-4 flex items-start gap-3 text-sm text-slate-600">
          <input
            type="checkbox"
            className="mt-1"
            checked={confirmed}
            onChange={e => setConfirmed(e.target.checked)}
          />
          I confirm that this approved caption should be published automatically at the selected time.
        </label>

        <button
          className="btn-primary"
          disabled={busy || !selected || !confirmed}
        >
          {busy ? 'Working...' : 'Confirm and schedule'}
        </button>
      </form>

      <section className="panel">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-semibold">Publishing jobs</h2>
            <p className="text-xs text-slate-500">
              Refreshes automatically every five seconds.
            </p>
          </div>

          <div className="flex gap-2">
            <select
              aria-label="Filter jobs"
              className="field"
              value={filter}
              onChange={e => setFilter(e.target.value)}
            >
              {[
                'all',
                'pending',
                'processing',
                'retrying',
                'published',
                'failed',
                'uncertain',
                'cancelled',
              ].map(status => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>

            <button
              className="btn-secondary"
              onClick={() => void jobs.refresh()}
            >
              Refresh
            </button>
          </div>
        </div>

        {jobs.loading && <Loading />}

        {visibleJobs?.length === 0 && (
          <EmptyState message="No matching publishing jobs." />
        )}

        <div className="overflow-x-auto">
          <table className="w-full whitespace-nowrap">
            <thead className="table-head">
              <tr>
                {[
                  'Job',
                  'Adapter',
                  'Scheduled time',
                  'Status',
                  'Retries',
                  'Actions',
                ].map(label => (
                  <th key={label} className="px-4 py-3">
                    {label}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {visibleJobs?.map(job => {
                const externalUrl = safeExternalUrl(job.live_url)

                const mockId = job.live_url?.match(
                  /^\/api\/mock-posts\/(\d+)$/,
                )?.[1]

                return (
                  <tr key={job.id}>
                    <td className="table-cell">#{job.id}</td>
                    <td className="table-cell">{job.adapter_name}</td>
                    <td className="table-cell">
                      {formatDate(job.scheduled_at)}
                    </td>
                    <td className="table-cell">
                      <StatusBadge status={job.status} />
                    </td>
                    <td className="table-cell">{job.retry_count}</td>
                    <td className="table-cell">
                      <div className="flex flex-wrap items-center gap-3">
                        <Link
                          className="text-indigo-600"
                          to={`/history?job=${job.id}`}
                        >
                          Attempts
                        </Link>

                        {externalUrl && (
                          <a
                            href={externalUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-indigo-600"
                          >
                            Live post
                          </a>
                        )}

                        {mockId && (
                          <Link
                            to={`/history?mock=${mockId}`}
                            className="text-indigo-600"
                          >
                            Mock preview
                          </Link>
                        )}

                        {['pending', 'retrying'].includes(job.status) && (
                          <button
                            disabled={busy}
                            className="text-red-600"
                            onClick={() => void cancel(job.id)}
                          >
                            Cancel
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
