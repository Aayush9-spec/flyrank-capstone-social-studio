import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import VariantCard from '../components/VariantCard'

import {
  PageHeader,
  Loading,
  ErrorMessage,
  EmptyState,
} from '../components/UI'

export default function Review() {
  const { data, loading, error, refresh } =
    useQuery(api.reviewQueue)

  return (
    <>
      <PageHeader
        title="Human Review"
        description="Inspect, edit, approve or reject generated variants."
        action={
          <button
            className="btn-secondary"
            onClick={() => void refresh()}
          >
            Refresh queue
          </button>
        }
      />

      <ErrorMessage message={error} />

      {loading && <Loading />}

      {data?.length === 0 && (
        <EmptyState message="All draft variants have been reviewed." />
      )}

      <div className="grid gap-4 xl:grid-cols-3">
        {data?.map(variant => (
          <VariantCard
            key={`${variant.id}:${variant.caption}`}
            variant={variant}
            onChange={refresh}
          />
        ))}
      </div>
    </>
  )
}
