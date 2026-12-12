import type { Platform } from '../types'

export const platformNames: Record<Platform, string> = {
  mastodon: 'Mastodon',
  mock_x: 'X',
  mock_linkedin: 'LinkedIn',
}

export const platformLimits: Record<Platform, number> = {
  mastodon: 500,
  mock_x: 280,
  mock_linkedin: 1500,
}

export function formatDate(value: string | null): string {
  if (!value) return '—'

  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/.test(value)
    ? value
    : `${value}Z`

  const date = new Date(normalized)

  if (Number.isNaN(date.getTime())) {
    return 'Invalid date'
  }

  return date.toLocaleString()
}

export function localDateTimeValue(date: Date): string {
  const offset = date.getTimezoneOffset() * 60000

  return new Date(date.getTime() - offset)
    .toISOString()
    .slice(0, 16)
}

export function errorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : 'Something went wrong.'
}

export function safeExternalUrl(
  value: string | null,
): string | null {
  if (!value) return null

  try {
    const url = new URL(value)

    return url.protocol === 'https:'
      ? url.href
      : null
  } catch {
    return null
  }
}
