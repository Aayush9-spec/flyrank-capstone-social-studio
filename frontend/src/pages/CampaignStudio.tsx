import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Sparkles } from 'lucide-react'

import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import type { Variant } from '../types'
import { errorMessage } from '../utils/format'

import VariantCard from '../components/VariantCard'

import {
  PageHeader,
  ErrorMessage,
  EmptyState,
  Loading,
} from '../components/UI'

export default function CampaignStudio() {
  const [params] = useSearchParams()
  const [postId, setPostId] = useState(params.get('post') || '')
  const [campaignId, setCampaignId] = useState<number | null>(null)
  const [variants, setVariants] = useState<Variant[]>([])
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')

  const sources = useQuery(api.posts)
  const campaigns = useQuery(api.campaigns)

  async function refreshVariants() {
    if (campaignId !== null) {
      setVariants(await api.variants(campaignId))
    }
  }

  async function generate() {
    if (!postId) return

    setBusy(true)
    setFailure('')

    try {
      const campaign = await api.createCampaign(Number(postId))

      setCampaignId(campaign.id)
      setVariants([])

      await campaigns.refresh()

      const generated = await api.generate(campaign.id)

      setVariants(generated)
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function openCampaign(id: number) {
    setBusy(true)
    setFailure('')

    try {
      setVariants(await api.variants(id))
      setCampaignId(id)
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function regenerate() {
    if (campaignId === null) return

    setBusy(true)
    setFailure('')

    try {
      setVariants(await api.generate(campaignId))
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHeader
        title="Campaign Studio"
        description="Generate and review platform-specific social content."
      />

      <ErrorMessage message={failure || sources.error || campaigns.error} />

      {sources.loading && <Loading />}

      <section className="panel mb-6">
        <label htmlFor="source" className="field-label">
          Select source content
        </label>

        <select
          id="source"
          className="field"
          value={postId}
          disabled={busy}
          onChange={e => setPostId(e.target.value)}
        >
          <option value="">Choose an article</option>
          {sources.data?.map(post => (
            <option key={post.id} value={post.id}>
              #{post.id} — {post.title}
            </option>
          ))}
        </select>

        <button
          className="btn-primary mt-4"
          disabled={!postId || busy}
          onClick={() => void generate()}
        >
          <Sparkles size={17} />
          {busy ? 'Working...' : 'Generate campaign'}
        </button>
      </section>

      <section className="panel mb-6">
        <label htmlFor="campaign" className="field-label">
          Open existing campaign
        </label>

        <select
          id="campaign"
          className="field"
          disabled={busy}
          value={campaignId ?? ''}
          onChange={e => {
            if (e.target.value) {
              void openCampaign(Number(e.target.value))
            }
          }}
        >
          <option value="">Choose a campaign</option>

          {campaigns.data?.map(campaign => (
            <option key={campaign.id} value={campaign.id}>
              Campaign #{campaign.id} — Source #{campaign.post_id}
            </option>
          ))}
        </select>
      </section>

      {campaignId !== null && (
        <h2 className="mb-4 font-semibold">
          Campaign #{campaignId}
        </h2>
      )}

      {variants.length === 0 && !busy && (
        <>
          <EmptyState message="Generate a campaign to view platform variants." />

          {campaignId !== null && (
            <button
              className="btn-primary mt-4"
              onClick={() => void regenerate()}
            >
              Generate variants
            </button>
          )}
        </>
      )}

      <div className="grid gap-4 xl:grid-cols-3">
        {variants.map(variant => (
          <VariantCard
            key={`${variant.id}:${variant.caption}`}
            variant={variant}
            onChange={refreshVariants}
          />
        ))}
      </div>
    </>
  )
}
