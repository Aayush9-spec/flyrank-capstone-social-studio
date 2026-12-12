import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'

import {
  LayoutDashboard,
  Library,
  Megaphone,
  ClipboardCheck,
  CalendarClock,
  History,
  Settings,
  Menu,
  X,
  Layers3,
} from 'lucide-react'

const navigation = [
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/content', label: 'Content Library', icon: Library },
  { to: '/campaigns', label: 'Campaign Studio', icon: Megaphone },
  { to: '/review', label: 'Human Review', icon: ClipboardCheck },
  { to: '/scheduler', label: 'Scheduler', icon: CalendarClock },
  { to: '/history', label: 'Publishing History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export default function DashboardLayout() {
  const [open, setOpen] = useState(false)

  return (
    <div className="min-h-screen">
      {open && (
        <button
          aria-label="Close navigation overlay"
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      <aside className={
        'fixed inset-y-0 left-0 z-40 flex w-64 flex-col ' +
        'bg-slate-900 text-white transition-transform ' +
        (open ? 'translate-x-0' : '-translate-x-full') +
        ' lg:translate-x-0'
      }>
        <div className="flex items-center gap-3 border-b border-slate-800 p-6">
          <div className="rounded-xl bg-indigo-600 p-2.5">
            <Layers3 size={24} />
          </div>

          <div>
            <p className="font-bold">Social Media</p>
            <p className="text-sm text-slate-400">Studio</p>
          </div>

          <button
            aria-label="Close navigation"
            className="ml-auto lg:hidden"
            onClick={() => setOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-3">
          <p className="px-3 py-4 text-xs font-semibold tracking-widest text-slate-500">
            WORKSPACE
          </p>

          {navigation.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                'flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition ' +
                (isActive
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800')
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-800 p-5">
          <p className="text-sm font-medium">
            FlyRank Capstone
          </p>
          <p className="mt-1 text-xs text-slate-400">
            Social Media Studio v0.6
          </p>
        </div>
      </aside>

      <div className="lg:ml-64">
        <div className="sticky top-0 z-20 flex items-center gap-3 border-b border-slate-200 bg-white px-5 py-4 lg:hidden">
          <button
            aria-label="Open navigation"
            onClick={() => setOpen(true)}
          >
            <Menu size={24} />
          </button>
          <span className="font-bold">Social Media Studio</span>
        </div>

        <main className="mx-auto max-w-[1600px] p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
