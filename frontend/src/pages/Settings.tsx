import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import { platformNames } from '../utils/format'

import {
  PageHeader,
  ErrorMessage,
  Loading,
} from '../components/UI'

export default function Settings() {
  const publishers = useQuery(api.publishers, 5000)
  const health = useQuery(api.health, 5000)

  return (
    <>
      <PageHeader
        title="Settings"
        description="Inspect platform adapters and backend connectivity."
      />

      <ErrorMessage message={publishers.error || health.error} />

      <section className="panel mb-6">
        <h2 className="mb-3 font-semibold">Backend connection</h2>

        <p className="text-sm text-slate-600">
          API status: {health.data?.status || 'Unavailable'}
        </p>

        <p className="mt-2 text-sm text-slate-600">
          Service: {health.data?.service || '—'}
        </p>
      </section>

      {publishers.loading && <Loading />}

      <div className="grid gap-4 xl:grid-cols-3">
        {publishers.data?.map(publisher => (
          <section key={publisher.platform} className="panel">
            <h2 className="font-bold">
              {platformNames[publisher.platform]}
            </h2>

            <div className="mt-4 space-y-2 text-sm text-slate-600">
              <p>Adapter: {publisher.adapter}</p>
              <p>Mode: {publisher.mode}</p>
              <p>
                Configuration: {publisher.configured
                  ? 'Configured'
                  : 'Missing configuration'}
              </p>
            </div>
          </section>
        ))}
      </div>

      <section className="panel mt-6">
        <h2 className="mb-3 font-semibold">
          Configuration-based adapter switching
        </h2>

        <p className="text-sm text-slate-600">
          Mastodon publishing mode is controlled by the backend
          environment configuration.
        </p>

        <pre className="mt-4 overflow-x-auto rounded-lg bg-slate-900 p-4 text-sm text-slate-100">
          {'PUBLISHER_ADAPTER=mastodon\n\n# Or use mock publishing\nPUBLISHER_ADAPTER=mock'}
        </pre>

        <p className="mt-4 text-sm text-slate-500">
          Restart the backend and worker after changing configuration.
          Existing jobs retain their stored adapter selection.
        </p>

        <p className="mt-3 text-sm text-slate-500">
          The API health endpoint does not indicate whether the separate
          publishing worker is running.
        </p>
      </section>
    </>
  )
}
