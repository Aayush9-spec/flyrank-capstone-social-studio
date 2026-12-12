import { useState } from 'react'
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import {
  MemoryRouter,
  Routes,
  Route,
  Link,
} from 'react-router-dom'

describe('Frontend infrastructure', () => {
  it('renders a React component', () => {
    render(<h1>Social Media Studio</h1>)

    expect(
      screen.getByRole('heading', {
        name: 'Social Media Studio',
      }),
    ).toBeInTheDocument()
  })

  it('supports React state updates', async () => {
    function Counter() {
      const [count, setCount] = useState(0)

      return (
        <button onClick={() => setCount(count + 1)}>
          Count: {count}
        </button>
      )
    }

    const user = userEvent.setup()

    render(<Counter />)

    await user.click(screen.getByRole('button'))

    expect(
      screen.getByRole('button'),
    ).toHaveTextContent('Count: 1')
  })

  it('renders a route correctly', () => {
    render(
      <MemoryRouter initialEntries={['/scheduler']}>
        <Routes>
          <Route
            path="/scheduler"
            element={<h1>Scheduler</h1>}
          />
        </Routes>
      </MemoryRouter>,
    )

    expect(
      screen.getByRole('heading', {
        name: 'Scheduler',
      }),
    ).toBeInTheDocument()
  })

  it('supports navigation between routes', async () => {
    const user = userEvent.setup()

    render(
      <MemoryRouter>
        <Link to="/history">Publishing History</Link>

        <Routes>
          <Route
            path="/"
            element={<h1>Dashboard</h1>}
          />
          <Route
            path="/history"
            element={<h1>Publishing History</h1>}
          />
        </Routes>
      </MemoryRouter>,
    )

    await user.click(
      screen.getByRole('link', {
        name: 'Publishing History',
      }),
    )

    expect(
      screen.getByRole('heading', {
        name: 'Publishing History',
      }),
    ).toBeInTheDocument()
  })
})
