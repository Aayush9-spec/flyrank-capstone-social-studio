const styles: Record<string, string> = {
  draft: 'bg-slate-100 text-slate-700',
  approved: 'bg-emerald-100 text-emerald-700',
  published: 'bg-emerald-100 text-emerald-700',
  success: 'bg-emerald-100 text-emerald-700',
  pending: 'bg-amber-100 text-amber-800',
  retrying: 'bg-orange-100 text-orange-800',
  rate_limited: 'bg-orange-100 text-orange-800',
  processing: 'bg-blue-100 text-blue-700',
  started: 'bg-blue-100 text-blue-700',
  rejected: 'bg-red-100 text-red-700',
  failed: 'bg-red-100 text-red-700',
  uncertain: 'bg-purple-100 text-purple-700',
  interrupted: 'bg-purple-100 text-purple-700',
  cancelled: 'bg-slate-100 text-slate-600',
}

export default function StatusBadge({
  status,
}: {
  status: string
}) {
  return (
    <span className={
      'inline-flex rounded-full px-2.5 py-1 ' +
      'text-xs font-semibold capitalize ' +
      (styles[status] || styles.draft)
    }>
      {status.replaceAll('_', ' ')}
    </span>
  )
}
