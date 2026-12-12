import { describe, it, expect } from 'vitest'

import {
  platformNames,
  platformLimits,
  formatDate,
  localDateTimeValue,
  errorMessage,
  safeExternalUrl,
} from '../utils/format'

describe('Platform configuration', () => {
  it('returns correct platform names', () => {
    expect(platformNames.mastodon).toBe('Mastodon')
    expect(platformNames.mock_x).toBe('X')
    expect(platformNames.mock_linkedin).toBe('LinkedIn')
  })

  it('returns correct character limits', () => {
    expect(platformLimits.mastodon).toBe(500)
    expect(platformLimits.mock_x).toBe(280)
    expect(platformLimits.mock_linkedin).toBe(1500)
  })
})

describe('Date formatting', () => {
  it('handles missing dates', () => {
    expect(formatDate(null)).toBe('—')
  })

  it('handles invalid dates', () => {
    expect(formatDate('invalid')).toBe('Invalid date')
  })

  it('formats valid UTC dates', () => {
    const value = '2026-12-11T10:00:00Z'

    expect(formatDate(value)).toBe(
      new Date(value).toLocaleString(),
    )
  })

  it('treats timezone-free backend dates as UTC', () => {
    expect(formatDate('2026-12-11T10:00:00')).toBe(
      formatDate('2026-12-11T10:00:00Z'),
    )
  })

  it('handles explicit timezone offsets', () => {
    expect(formatDate('2026-12-11T15:30:00+05:30')).toBe(
      formatDate('2026-12-11T10:00:00Z'),
    )
  })

  it('creates local datetime input values', () => {
    const date = new Date(2026, 11, 11, 15, 30)

    expect(localDateTimeValue(date)).toBe(
      '2026-12-11T15:30',
    )
  })
})

describe('Error formatting', () => {
  it('extracts Error messages', () => {
    expect(errorMessage(new Error('Backend failed'))).toBe(
      'Backend failed',
    )
  })

  it('handles unknown errors', () => {
    expect(errorMessage(null)).toBe(
      'Something went wrong.',
    )
  })
})

describe('External URL safety', () => {
  it('allows HTTPS URLs', () => {
    expect(
      safeExternalUrl('https://example.com/post/1'),
    ).toBe('https://example.com/post/1')
  })

  it('blocks HTTP URLs', () => {
    expect(
      safeExternalUrl('http://example.com'),
    ).toBeNull()
  })

  it('blocks JavaScript URLs', () => {
    expect(
      safeExternalUrl('javascript:alert(1)'),
    ).toBeNull()
  })

  it('blocks malformed URLs', () => {
    expect(safeExternalUrl('invalid')).toBeNull()
  })

  it('handles missing URLs', () => {
    expect(safeExternalUrl(null)).toBeNull()
  })
})
