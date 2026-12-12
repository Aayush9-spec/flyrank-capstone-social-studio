import type {
  Post,
  PostCreate,
  Campaign,
  Variant,
  Platform,
  ScheduledJob,
  PublishAttempt,
  PublisherInfo,
  ValidationResult,
  ReviewResult,
  MockPost,
} from '../types'

const BASE_URL =
  import.meta.env.VITE_API_BASE_URL || '/api'

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function extractError(detail: unknown): string {
  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (typeof item === 'string') return item

      if (item && typeof item === 'object' && 'msg' in item) {
        return String(item.msg)
      }

      return 'Invalid request'
    }).join('; ')
  }

  return 'Request failed'
}

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  let response: Response

  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      signal: options.signal || AbortSignal.timeout(30000),
    })
  } catch {
    throw new ApiError(
      'Cannot connect to the backend. Check the API server.',
      0,
    )
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new ApiError(
      extractError(data?.detail),
      response.status,
    )
  }

  return data as T
}

function post<T>(path: string, data?: unknown) {
  return request<T>(path, {
    method: 'POST',
    body: data === undefined
      ? undefined
      : JSON.stringify(data),
  })
}

export const api = {
  health: () =>
    request<{ status: string; service: string }>('/health'),

  posts: () =>
    request<Post[]>('/posts'),

  createPost: (data: PostCreate) =>
    post<Post>('/posts', data),

  campaigns: () =>
    request<Campaign[]>('/campaigns'),

  createCampaign: (postId: number) =>
    post<Campaign>('/campaigns', { post_id: postId }),

  generate: (campaignId: number) =>
    post<Variant[]>(`/campaigns/${campaignId}/generate`),

  variants: (campaignId: number) =>
    request<Variant[]>(`/campaigns/${campaignId}/variants`),

  variant: (id: number) =>
    request<Variant>(`/variants/${id}`),

  editVariant: (id: number, caption: string) =>
    request<Variant>(`/variants/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ caption }),
    }),

  validate: (platform: Platform, caption: string) =>
    post<ValidationResult>('/validate', {
      platform,
      caption,
    }),

  reviewQueue: () =>
    request<Variant[]>('/review/queue'),

  approve: (id: number) =>
    post<ReviewResult>(`/variants/${id}/approve`),

  reject: (id: number) =>
    post<ReviewResult>(`/variants/${id}/reject`),

  schedule: (variantId: number, scheduledAt: string) =>
    post<ScheduledJob>('/schedule', {
      variant_id: variantId,
      scheduled_at: scheduledAt,
    }),

  jobs: () =>
    request<ScheduledJob[]>('/jobs'),

  job: (id: number) =>
    request<ScheduledJob>(`/jobs/${id}`),

  cancelJob: (id: number) =>
    post<{ id: number; status: string; message: string }>(
      `/jobs/${id}/cancel`,
    ),

  attempts: () =>
    request<PublishAttempt[]>('/publish-attempts'),

  jobAttempts: (id: number) =>
    request<PublishAttempt[]>(`/jobs/${id}/attempts`),

  publishers: () =>
    request<PublisherInfo[]>('/publishers'),

  mockPosts: () =>
    request<MockPost[]>('/mock-posts'),

  mockPost: (id: number) =>
    request<MockPost>(`/mock-posts/${id}`),
}
