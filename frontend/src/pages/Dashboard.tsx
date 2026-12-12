import { Link } from 'react-router-dom'

import {
  Megaphone,
  ClipboardCheck,
  CalendarClock,
  CheckCircle2,
  Plus,
} from 'lucide-react'

import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import { platformNames, formatDate } from '../utils/format'
import StatusBadge from '../components/StatusBadge'

import {
  PageHeader,
  Loading,
  ErrorMessage,
} from '../components/UI'

export default function Dashboard() {
  const { data, loading, error } = useQuery(
    async () => {
      const [campaigns, review, jobs, publishers] =
        await Promise.all([
          api.campaigns(),
          api.reviewQueue(),
          api.jobs(),
          api.publishers(),
        ])

      return { campaigns, review, jobs, publishers }
    },
    5000,
  )

  const stats = [
    {
      label: 'Campaigns',
      value: data?.campaigns.length ?? 0,
      icon: Megaphone,
      color: 'bg-indigo-50 text-indigo-600',
    },
    {
      label: 'Awaiting review',
      value: data?.review.length ?? 0,
      icon: ClipboardCheck,
      color: 'bg-amber-50 text-amber-600',
    },
    {
      label: 'Active jobs',
      value: data?.jobs.filter(
        j => ['pending', 'processing', 'retrying'].includes(j.status),
      ).length ?? 0,
      icon: CalendarClock,
      color: 'bg-blue-50 text-blue-600',
    },
    {
      label: 'Published',
      value: data?.jobs.filter(
        j => j.status === 'published',
      ).length ?? 0,
      icon: CheckCircle2,
      color: 'bg-emerald-50 text-emerald-600',
    },
  ]

  return (
    <>
      <PageHeader
        title="Overview"
        description="Manage your content and publishing workflow."
        action={
          <Link to="/campaigns" className="btn-primary">
            <Plus size={18} /> New campaign
          </Link>
        }
      />

      <ErrorMessage message={error} />

      {loading && <Loading />}

      {data && (
        <>
          <div className="mb-6 grid grid-cols-2 gap-4 xl:grid-cols-4">
            {stats.map(({ label, value, icon: Icon, color }) => (
              <div key={label} className="panel">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-500">{label}</p>
                  <div className={`rounded-lg p-2 ${color}`}>
                    <Icon size={18} />
                  </div>
                </div>
                <p className="mt-4 text-3xl font-bold">{value}</p>
              </div>
            ))}
          </div>

          <section className="panel mb-6">
            <h2 className="mb-4 font-semibold">
              Platform connections
            </h2>

            <div className="grid gap-4 md:grid-cols-3">
              {data.publishers.map(p => (
                <div key={p.platform} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <h3 className="font-semibold">
                    {platformNames[p.platform]}
                  </h3>
                  <p className="mt-1 text-sm text-slate-500">
                    {p.mode === 'real'
                      ? 'Real publishing'
                      : 'Mock adapter'}
                  </p>
                  <p className={
                    'mt-4 text-sm font-medium ' +
                    (p.configured
                      ? 'text-emerald-600'
                      : 'text-red-600')
                  }>
                    {p.configured ? 'Configured' : 'Not configured'}
                  </p>
                </div>
              ))}
            </div>
          </section>

          <section className="panel">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="font-semibold">Recent publishing jobs</h2>
              <Link to="/scheduler" className="text-sm font-medium text-indigo-600">
                View all
              </Link>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full whitespace-nowrap">
                <thead className="table-head">
                  <tr>
                    {['Job', 'Adapter', 'Scheduled', 'Status'].map(h => (
                      <th key={h} className="px-4 py-3">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.jobs.slice(0, 5).map(job => (
                    <tr key={job.id}>
                      <td className="table-cell">#{job.id}</td>
                      <td className="table-cell">{job.adapter_name}</td>
                      <td className="table-cell">{formatDate(job.scheduled_at)}</td>
                      <td className="table-cell">
                        <StatusBadge status={job.status} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {data.jobs.length === 0 && (
                <p className="p-6 text-center text-sm text-slate-500">
                  No scheduled jobs yet.
                </p>
              )}
            </div>
          </section>
        </>
      )}
    </>
  )
}
