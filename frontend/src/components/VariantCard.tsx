import { useState } from 'react'

import {
  Check,
  X,
  Save,
  CalendarClock,
  ShieldCheck,
} from 'lucide-react'

import { Link } from 'react-router-dom'
import { api } from '../api/client'
import type { Variant } from '../types'

import {
  platformNames,
  platformLimits,
  errorMessage,
} from '../utils/format'

import StatusBadge from './StatusBadge'
import { ErrorMessage, SuccessMessage } from './UI'

export default function VariantCard({
  variant,
  onChange,
}: {
  variant: Variant
  onChange: () => void | Promise<void>
}) {
  const [caption, setCaption] = useState(variant.caption)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const dirty = caption !== variant.caption
  const count = Array.from(caption).length
  const limit = platformLimits[variant.platform]
  const published = variant.status === 'published'

  async function action(
    operation: () => Promise<unknown>,
    success: string,
  ) {
    setBusy(true)
    setError('')
    setMessage('')

    try {
      await operation()
      setMessage(success)
      await onChange()
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function validate() {
    await action(async () => {
      const result = await api.validate(
        variant.platform,
        caption,
      )

      if (!result.valid) {
        throw new Error(result.errors.join('; '))
      }
    }, 'Caption passed backend validation.')
  }

  return (
    <article className="panel flex flex-col">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <h3 className="font-bold">
            {platformNames[variant.platform]}
          </h3>
          <p className="text-xs text-slate-500">
            Variant #{variant.id}
          </p>
        </div>
        <StatusBadge status={variant.status} />
      </div>

      <ErrorMessage message={error} />
      <SuccessMessage message={message} />

      <label htmlFor={`caption-${variant.id}`} className="field-label">
        Caption preview
      </label>

      <textarea
        id={`caption-${variant.id}`}
        className="field min-h-48 flex-1"
        value={caption}
        disabled={published || busy}
        onChange={e => setCaption(e.target.value)}
      />

      <div className="my-3 flex justify-between text-xs">
        <span className="text-slate-500">Characters</span>
        <span className={count > limit ? 'text-red-600' : 'text-slate-500'}>
          {count}/{limit}
        </span>
      </div>

      <div className="mb-4 h-1.5 overflow-hidden rounded-full bg-slate-100">
        <div
          className={count > limit ? 'h-full bg-red-500' : 'h-full bg-indigo-500'}
          style={{ width: `${Math.min(count / limit * 100, 100)}%` }}
        />
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          className="btn-secondary"
          disabled={busy}
          onClick={() => void validate()}
        >
          <ShieldCheck size={15} /> Validate
        </button>

        {!published && (
          <>
            <button
              className="btn-secondary"
              disabled={busy || !dirty}
              onClick={() => void action(
                () => api.editVariant(variant.id, caption),
                'Caption saved. Review required.',
              )}
            >
              <Save size={15} /> Save
            </button>

            <button
              className="btn-primary"
              disabled={
                busy ||
                dirty ||
                variant.status !== 'draft'
              }
              onClick={() => void action(
                () => api.approve(variant.id),
                'Variant approved.',
              )}
            >
              <Check size={15} /> Approve
            </button>

            <button
              className="btn-danger"
              disabled={busy || dirty || variant.status === 'rejected'}
              onClick={() => void action(
                () => api.reject(variant.id),
                'Variant rejected.',
              )}
            >
              <X size={15} /> Reject
            </button>
          </>
        )}

        {variant.status === 'approved' && !dirty && (
          <Link
            to={`/scheduler?variant=${variant.id}`}
            className="btn-secondary"
          >
            <CalendarClock size={15} /> Schedule
          </Link>
        )}
      </div>

      {dirty && (
        <p className="mt-3 text-xs text-amber-700">
          Save your changes before approving or scheduling.
        </p>
      )}
    </article>
  )
}
