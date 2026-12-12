import {
  describe,
  it,
  expect,
  vi,
} from 'vitest'

import {
  render,
  screen,
  waitFor,
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'

import StatusBadge from '../components/StatusBadge'
import VariantCard from '../components/VariantCard'
import { api } from '../api/client'
import type { Variant } from '../types'

const sampleVariant: Variant = {
  id: 1,
  campaign_id: 1,
  platform: 'mock_x',
  caption: 'Reliable backend systems. #Tech',
  status: 'draft',
  created_at: '2026-12-11T10:00:00Z',
}

function renderVariant(
  overrides: Partial<Variant> = {},
) {
  const onChange = vi.fn()

  const variant = {
    ...sampleVariant,
    ...overrides,
  }

  render(
    <MemoryRouter>
      <VariantCard
        variant={variant}
        onChange={onChange}
      />
    </MemoryRouter>,
  )

  return {
    variant,
    onChange,
    user: userEvent.setup(),
  }
}

describe('StatusBadge', () => {
  it.each([
    'draft',
    'approved',
    'rejected',
    'published',
    'pending',
    'processing',
    'retrying',
    'failed',
    'uncertain',
    'cancelled',
  ])('renders %s status', (status) => {
    render(<StatusBadge status={status} />)

    expect(
      screen.getByText(status),
    ).toBeInTheDocument()
  })

  it('formats underscore-separated statuses', () => {
    render(<StatusBadge status="rate_limited" />)

    expect(
      screen.getByText('rate limited'),
    ).toBeInTheDocument()
  })

  it('uses fallback styling for unknown statuses', () => {
    render(<StatusBadge status="unknown" />)

    expect(
      screen.getByText('unknown'),
    ).toHaveClass('bg-slate-100')
  })
})

describe('VariantCard', () => {
  it('renders the platform name and caption', () => {
    renderVariant()

    expect(
      screen.getByRole('heading', { name: 'X' }),
    ).toBeInTheDocument()

    expect(
      screen.getByLabelText('Caption preview'),
    ).toHaveValue(sampleVariant.caption)
  })

  it('displays the correct character limit', () => {
    renderVariant()

    expect(
      screen.getByText(
        `${sampleVariant.caption.length}/280`,
      ),
    ).toBeInTheDocument()
  })

  it('disables save when caption is unchanged', () => {
    renderVariant()

    expect(
      screen.getByRole('button', { name: 'Save' }),
    ).toBeDisabled()
  })

  it('enables save after editing', async () => {
    const { user } = renderVariant()

    await user.type(
      screen.getByLabelText('Caption preview'),
      ' Updated',
    )

    expect(
      screen.getByRole('button', { name: 'Save' }),
    ).toBeEnabled()
  })

  it('blocks approval of unsaved captions', async () => {
    const { user } = renderVariant()

    await user.type(
      screen.getByLabelText('Caption preview'),
      ' Updated',
    )

    expect(
      screen.getByRole('button', { name: 'Approve' }),
    ).toBeDisabled()
  })

  it('saves an edited caption', async () => {
    const { user, onChange } = renderVariant()

    const caption = 'Updated caption. #AI'

    const edit = vi.spyOn(
      api,
      'editVariant',
    ).mockResolvedValue({
      ...sampleVariant,
      caption,
    })

    const input = screen.getByLabelText(
      'Caption preview',
    )

    await user.clear(input)
    await user.type(input, caption)

    await user.click(
      screen.getByRole('button', { name: 'Save' }),
    )

    await waitFor(() => {
      expect(edit).toHaveBeenCalledWith(1, caption)
      expect(onChange).toHaveBeenCalled()
    })
  })

  it('approves a draft variant', async () => {
    const { user, onChange } = renderVariant()

    const approve = vi.spyOn(
      api,
      'approve',
    ).mockResolvedValue({
      id: 1,
      status: 'approved',
      message: 'Approved',
    })

    await user.click(
      screen.getByRole('button', { name: 'Approve' }),
    )

    await waitFor(() => {
      expect(approve).toHaveBeenCalledWith(1)
      expect(onChange).toHaveBeenCalled()
    })
  })

  it('rejects a draft variant', async () => {
    const { user, onChange } = renderVariant()

    const reject = vi.spyOn(
      api,
      'reject',
    ).mockResolvedValue({
      id: 1,
      status: 'rejected',
      message: 'Rejected',
    })

    await user.click(
      screen.getByRole('button', { name: 'Reject' }),
    )

    await waitFor(() => {
      expect(reject).toHaveBeenCalledWith(1)
      expect(onChange).toHaveBeenCalled()
    })
  })

  it('displays successful backend validation', async () => {
    const { user } = renderVariant()

    vi.spyOn(api, 'validate').mockResolvedValue({
      valid: true,
      errors: [],
      character_count: 31,
      hashtag_count: 1,
    })

    await user.click(
      screen.getByRole('button', { name: 'Validate' }),
    )

    expect(
      await screen.findByText(
        'Caption passed backend validation.',
      ),
    ).toBeInTheDocument()
  })

  it('displays backend validation errors', async () => {
    const { user } = renderVariant()

    vi.spyOn(api, 'validate').mockResolvedValue({
      valid: false,
      errors: ['Hashtag rule violated'],
      character_count: 31,
      hashtag_count: 5,
    })

    await user.click(
      screen.getByRole('button', { name: 'Validate' }),
    )

    expect(
      await screen.findByText('Hashtag rule violated'),
    ).toBeInTheDocument()
  })

  it('displays a scheduling link for approved variants', () => {
    renderVariant({ status: 'approved' })

    expect(
      screen.getByRole('link', { name: 'Schedule' }),
    ).toHaveAttribute(
      'href',
      '/scheduler?variant=1',
    )
  })

  it('hides scheduling links for draft variants', () => {
    renderVariant()

    expect(
      screen.queryByRole('link', { name: 'Schedule' }),
    ).not.toBeInTheDocument()
  })

  it('hides scheduling links after unsaved edits', async () => {
    const { user } = renderVariant({
      status: 'approved',
    })

    await user.type(
      screen.getByLabelText('Caption preview'),
      ' Updated',
    )

    expect(
      screen.queryByRole('link', { name: 'Schedule' }),
    ).not.toBeInTheDocument()
  })

  it('requires editing before approving rejected variants', () => {
    renderVariant({ status: 'rejected' })

    expect(
      screen.getByRole('button', { name: 'Approve' }),
    ).toBeDisabled()
  })

  it('prevents editing published variants', () => {
    renderVariant({ status: 'published' })

    expect(
      screen.getByLabelText('Caption preview'),
    ).toBeDisabled()

    expect(
      screen.queryByRole('button', { name: 'Save' }),
    ).not.toBeInTheDocument()

    expect(
      screen.queryByRole('button', { name: 'Approve' }),
    ).not.toBeInTheDocument()
  })
})
