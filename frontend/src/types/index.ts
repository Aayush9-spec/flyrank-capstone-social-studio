export type Platform =
  | 'mastodon'
  | 'mock_x'
  | 'mock_linkedin'

export type VariantStatus =
  | 'draft'
  | 'approved'
  | 'rejected'
  | 'published'

export type JobStatus =
  | 'pending'
  | 'processing'
  | 'retrying'
  | 'published'
  | 'failed'
  | 'uncertain'
  | 'cancelled'

export interface Post {
  id: number
  title: string
  content: string
  source_url: string | null
  created_at: string
}

export interface PostCreate {
  title?: string
  content?: string
  url?: string
}

export interface Campaign {
  id: number
  post_id: number
  created_at: string
}

export interface Variant {
  id: number
  campaign_id: number
  platform: Platform
  caption: string
  status: VariantStatus
  created_at: string
}

export interface ScheduledJob {
  id: number
  variant_id: number
  scheduled_at: string
  idempotency_key: string
  adapter_name: string
  caption_snapshot: string
  status: JobStatus
  retry_count: number
  next_attempt_at: string | null
  lease_expires_at: string | null
  external_id: string | null
  live_url: string | null
}

export interface PublishAttempt {
  id: number
  job_id: number
  attempt_number: number
  result: string
  error: string | null
  created_at: string
}

export interface PublisherInfo {
  platform: Platform
  adapter: string
  mode: string
  configured: boolean
}

export interface ValidationResult {
  valid: boolean
  errors: string[]
  character_count: number
  hashtag_count: number
}

export interface ReviewResult {
  id: number
  status: VariantStatus
  message: string
}

export interface MockPost {
  id: number
  platform: string
  caption: string
  idempotency_key: string
  created_at: string
}
