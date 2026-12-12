import {
  describe,
  it,
  expect,
  vi,
  beforeEach,
  afterEach,
} from 'vitest'

import { api, ApiError } from '../api/client'

const fetchMock = vi.fn()

function respond(data: unknown, status = 200) {
  fetchMock.mockResolvedValueOnce(
    new Response(JSON.stringify(data), {
      status,
      headers: {
        'Content-Type': 'application/json',
      },
    }),
  )
}

beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('API client', () => {
  it('retrieves backend health', async () => {
    respond({
      status: 'healthy',
      service: 'social-media-studio',
    })

    const result = await api.health()

    expect(result.status).toBe('healthy')

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/health$/),
      expect.any(Object),
    )
  })

  it('retrieves content sources', async () => {
    respond([])

    expect(await api.posts()).toEqual([])
  })

  it('creates a content source', async () => {
    const data = {
      title: 'Test article',
      content: 'Reliable backend engineering.',
    }

    respond({ id: 1, ...data }, 201)

    await api.createPost(data)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/posts$/),
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify(data),
      }),
    )
  })

  it('creates a campaign', async () => {
    respond({ id: 1, post_id: 10 }, 201)

    await api.createCampaign(10)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/campaigns$/),
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ post_id: 10 }),
      }),
    )
  })

  it('generates campaign variants', async () => {
    respond([])

    await api.generate(5)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/campaigns\/5\/generate$/),
      expect.objectContaining({
        method: 'POST',
      }),
    )
  })

  it('updates variant captions', async () => {
    respond({ id: 7, caption: 'Updated caption' })

    await api.editVariant(7, 'Updated caption')

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/variants\/7$/),
      expect.objectContaining({
        method: 'PATCH',
        body: JSON.stringify({
          caption: 'Updated caption',
        }),
      }),
    )
  })

  it('returns backend validation results', async () => {
    respond({
      valid: false,
      errors: ['Hashtag rule violated'],
      character_count: 30,
      hashtag_count: 5,
    })

    const result = await api.validate(
      'mock_x',
      'Invalid caption',
    )

    expect(result.valid).toBe(false)
    expect(result.errors).toContain(
      'Hashtag rule violated',
    )
  })

  it('approves a variant', async () => {
    respond({
      id: 7,
      status: 'approved',
      message: 'Approved',
    })

    const result = await api.approve(7)

    expect(result.status).toBe('approved')

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/variants\/7\/approve$/),
      expect.objectContaining({
        method: 'POST',
      }),
    )
  })

  it('rejects a variant', async () => {
    respond({
      id: 7,
      status: 'rejected',
      message: 'Rejected',
    })

    const result = await api.reject(7)

    expect(result.status).toBe('rejected')
  })

  it('sends scheduling data correctly', async () => {
    const scheduledAt = '2030-01-01T10:00:00Z'

    respond({
      id: 1,
      status: 'pending',
    }, 201)

    await api.schedule(7, scheduledAt)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/schedule$/),
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({
          variant_id: 7,
          scheduled_at: scheduledAt,
        }),
      }),
    )
  })

  it('retrieves publishing jobs', async () => {
    respond([])

    expect(await api.jobs()).toEqual([])
  })

  it('cancels a publishing job', async () => {
    respond({
      id: 1,
      status: 'cancelled',
      message: 'Job cancelled',
    })

    const result = await api.cancelJob(1)

    expect(result.status).toBe('cancelled')
  })

  it('retrieves job attempt history', async () => {
    respond([])

    await api.jobAttempts(3)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/jobs\/3\/attempts$/),
      expect.any(Object),
    )
  })

  it('handles string API errors', async () => {
    respond({
      detail: 'Variant not found.',
    }, 404)

    await expect(api.variant(999)).rejects.toMatchObject({
      name: 'ApiError',
      status: 404,
      message: 'Variant not found.',
    })
  })

  it('handles validation error arrays', async () => {
    respond({
      detail: [
        'Length rule violated',
        'Hashtag rule violated',
      ],
    }, 422)

    await expect(
      api.editVariant(1, 'Invalid'),
    ).rejects.toThrow(
      'Length rule violated; Hashtag rule violated',
    )
  })

  it('handles structured FastAPI errors', async () => {
    respond({
      detail: [
        { msg: 'Field required' },
      ],
    }, 422)

    await expect(
      api.createPost({}),
    ).rejects.toThrow('Field required')
  })

  it('handles unapproved scheduling errors', async () => {
    respond({
      detail: 'Only approved variants can be scheduled.',
    }, 409)

    await expect(
      api.schedule(1, '2030-01-01T10:00:00Z'),
    ).rejects.toMatchObject({
      status: 409,
      message: 'Only approved variants can be scheduled.',
    })
  })

  it('handles backend connection failures', async () => {
    fetchMock.mockRejectedValueOnce(
      new TypeError('Network failure'),
    )

    await expect(api.health()).rejects.toMatchObject({
      name: 'ApiError',
      status: 0,
      message:
        'Cannot connect to the backend. Check the API server.',
    })
  })

  it('creates typed API errors', () => {
    const error = new ApiError('Request failed', 500)

    expect(error).toBeInstanceOf(Error)
    expect(error.status).toBe(500)
    expect(error.name).toBe('ApiError')
  })
})
