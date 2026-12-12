import {
  AlertCircle,
  Inbox,
  LoaderCircle,
} from 'lucide-react'

import type { ReactNode } from 'react'

export function PageHeader({
  title,
  description,
  action,
}: {
  title: string
  description: string
  action?: ReactNode
}) {
  return (
    <header className="mb-6 flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">
          {title}
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          {description}
        </p>
      </div>
      {action}
    </header>
  )
}

export function Loading() {
  return (
    <div role="status" className="panel flex items-center justify-center gap-3 py-12 text-slate-500">
      <LoaderCircle className="animate-spin" size={20} />
      Loading...
    </div>
  )
}

export function ErrorMessage({
  message,
}: {
  message: string
}) {
  if (!message) return null

  return (
    <div role="alert" className="mb-4 flex gap-3 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
      <AlertCircle size={18} className="shrink-0" />
      <span>{message}</span>
    </div>
  )
}

export function EmptyState({
  message,
}: {
  message: string
}) {
  return (
    <div className="panel flex flex-col items-center gap-3 py-12 text-center text-slate-500">
      <Inbox size={32} />
      <p className="text-sm">{message}</p>
    </div>
  )
}

export function SuccessMessage({
  message,
}: {
  message: string
}) {
  if (!message) return null

  return (
    <div role="status" className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
      {message}
    </div>
  )
}
