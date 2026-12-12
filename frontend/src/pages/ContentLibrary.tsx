import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { api } from '../api/client'
import { useQuery } from '../hooks/useQuery'
import { formatDate, errorMessage } from '../utils/format'

import {
  PageHeader,
  Loading,
  EmptyState,
  ErrorMessage,
  SuccessMessage,
} from '../components/UI'

export default function ContentLibrary() {
  const [mode, setMode] = useState<'markdown' | 'url'>('markdown')
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [url, setUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [failure, setFailure] = useState('')

  const { data, loading, error, refresh } = useQuery(api.posts)

  async function submit(event: FormEvent) {
    event.preventDefault()

    setBusy(true)
    setFailure('')
    setMessage('')

    try {
      const source = mode === 'markdown'
        ? { content: content.trim() }
        : { url: url.trim() }

      const post = await api.createPost({
        ...source,
        ...(title.trim() ? { title: title.trim() } : {}),
      })

      setMessage(`Content #${post.id} saved successfully.`)
      setTitle('')
      setContent('')
      setUrl('')

      await refresh()
    } catch (err) {
      setFailure(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHeader
        title="Content Library"
        description="Import and manage your source-of-truth content."
      />

      <form onSubmit={submit} className="panel mb-6">
        <h2 className="mb-4 font-semibold">Add new content</h2>

        <div className="mb-5 flex flex-wrap gap-2">
          {(['markdown', 'url'] as const).map(item => (
            <button
              key={item}
              type="button"
              onClick={() => setMode(item)}
              className={mode === item ? 'btn-primary' : 'btn-secondary'}
            >
              {item === 'markdown' ? 'Paste Markdown' : 'Import URL'}
            </button>
          ))}
        </div>

        <ErrorMessage message={failure} />
        <SuccessMessage message={message} />

        <label htmlFor="title" className="field-label">
          Title (optional)
        </label>
        <input
          id="title"
          className="field mb-4"
          value={title}
          maxLength={300}
          onChange={e => setTitle(e.target.value)}
          placeholder="Article title"
        />

        {mode === 'markdown' ? (
          <>
            <label htmlFor="content" className="field-label">
              Markdown content
            </label>
            <textarea
              id="content"
              className="field min-h-48"
              required
              minLength={20}
              maxLength={100000}
              value={content}
              onChange={e => setContent(e.target.value)}
              placeholder="Paste your article or Markdown here..."
            />
          </>
        ) : (
          <>
            <label htmlFor="url" className="field-label">
              Public article URL
            </label>
            <input
              id="url"
              type="url"
              className="field"
              required
              value={url}
              onChange={e => setUrl(e.target.value)}
              placeholder="https://example.com/article"
            />
          </>
        )}

        <button disabled={busy} className="btn-primary mt-4">
          {busy ? 'Importing...' : 'Save content'}
        </button>
      </form>

      <ErrorMessage message={error} />

      {loading && <Loading />}

      {data?.length === 0 && (
        <EmptyState message="Import your first article to get started." />
      )}

      <div className="grid gap-4 xl:grid-cols-2">
        {data?.map(post => (
          <article key={post.id} className="panel">
            <p className="mb-2 text-xs text-slate-400">
              Content #{post.id} · {formatDate(post.created_at)}
            </p>

            <h3 className="text-lg font-semibold">{post.title}</h3>

            <p className="mt-3 line-clamp-4 whitespace-pre-wrap text-sm text-slate-600">
              {post.content}
            </p>

            <p className="mt-3 break-all text-xs text-slate-500">
              {post.source_url || 'Pasted Markdown'}
            </p>

            <Link
              to={`/campaigns?post=${post.id}`}
              className="btn-secondary mt-4"
            >
              Create campaign
            </Link>
          </article>
        ))}
      </div>
    </>
  )
}
