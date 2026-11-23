import { Link, useLocation } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { LayoutDashboard, ChevronRight, BookOpen, MessageSquare, BookA, Menu, X } from 'lucide-react'
import { useGlossary } from './Glossary'

// EUR-Lex anchors: #tit_1 (start), #art_N (article N)
export const doraUrl = (anchor = 'tit_1') =>
  `https://eur-lex.europa.eu/legal-content/PT/TXT/HTML/?uri=CELEX:32022R2554#${anchor}`

export default function Layout({ children }: { children: React.ReactNode }) {
  const loc = useLocation()
  const openGlossary = useGlossary()
  const [open, setOpen] = useState(false)
  useEffect(() => setOpen(false), [loc.pathname])

  return (
    <div className="min-h-screen bg-gray-50 md:flex">
      {/* Mobile top bar */}
      <header className="md:hidden sticky top-0 z-30 flex items-center gap-3 bg-white border-b border-gray-200 px-4 py-3">
        <button type="button" onClick={() => setOpen(true)} aria-label="Abrir menu" className="p-1 -ml-1 text-gray-700">
          <Menu size={22} />
        </button>
        <span className="text-sm font-bold text-gray-900">DORA Compliance Framework</span>
      </header>
      {open && <div className="md:hidden fixed inset-0 z-40 bg-black/40" onClick={() => setOpen(false)} />}

      {/* Sidebar: drawer on mobile, static on md+ */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 overflow-y-auto transition-transform md:static md:z-auto md:w-56 md:translate-x-0 md:overflow-visible bg-white border-r border-gray-200 flex flex-col shrink-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="px-5 py-5 border-b border-gray-100 flex items-start justify-between">
          <div>
            <p className="text-xs font-semibold text-brand-800 uppercase tracking-widest">DORA</p>
            <h1 className="text-sm font-bold text-gray-900 leading-tight">Compliance Framework</h1>
          </div>
          <button type="button" onClick={() => setOpen(false)} aria-label="Fechar menu" className="md:hidden text-gray-500">
            <X size={20} />
          </button>
        </div>
        <nav className="flex-1 p-3 space-y-0.5">
          <NavLink to="/" icon={<LayoutDashboard size={15} />} active={loc.pathname === '/'}>
            Projects
          </NavLink>
          <NavLink to="/feedback" icon={<MessageSquare size={15} />} active={loc.pathname === '/feedback'}>
            Feedbacks
          </NavLink>
          <button
            type="button"
            onClick={() => openGlossary()}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors text-gray-600 hover:bg-gray-50 hover:text-gray-900"
          >
            <BookA size={15} />
            Glossário
          </button>
        </nav>
        <DoraLinks />
        <div className="px-4 py-3 border-t border-gray-100 text-xs text-gray-400">EU Reg 2022/2554</div>
      </aside>

      {/* Content */}
      <main className="flex-1 flex flex-col min-w-0">
        <div className="flex-1 p-4 md:p-6 overflow-y-auto">{children}</div>
      </main>
    </div>
  )
}

function DoraLinks() {
  const [art, setArt] = useState('')
  return (
    <div className="p-3 border-t border-gray-100 space-y-2">
      <p className="px-3 text-xs font-semibold text-gray-400 uppercase tracking-wider">Regulamento</p>
      <a
        href={doraUrl()}
        target="_blank"
        rel="noreferrer"
        className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-gray-600 hover:bg-gray-50 hover:text-gray-900"
      >
        <BookOpen size={15} /> Texto do DORA
      </a>
      <form
        className="flex gap-1 px-3"
        onSubmit={e => {
          e.preventDefault()
          if (art) window.open(doraUrl(`art_${art}`), '_blank', 'noreferrer')
        }}
      >
        <input
          type="number"
          min={1}
          max={64}
          value={art}
          onChange={e => setArt(e.target.value)}
          placeholder="Art. nº"
          aria-label="Número do artigo"
          className="w-full min-w-0 rounded-lg border border-gray-300 px-2 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
        />
        <button type="submit" className="rounded-lg bg-brand-600 px-2 text-sm font-medium text-gray-900 hover:bg-brand-700">
          Ir
        </button>
      </form>
    </div>
  )
}

function NavLink({
  to,
  icon,
  active,
  children,
}: {
  to: string
  icon: React.ReactNode
  active: boolean
  children: React.ReactNode
}) {
  return (
    <Link
      to={to}
      className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors ${
        active ? 'bg-brand-50 text-brand-800 font-medium' : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
      }`}
    >
      {icon}
      {children}
    </Link>
  )
}

export function Breadcrumbs({ items }: { items: { label: string; to?: string }[] }) {
  return (
    <nav className="flex items-center gap-1 text-sm text-gray-500 mb-4">
      {items.map((item, i) => (
        <span key={i} className="flex items-center gap-1">
          {i > 0 && <ChevronRight size={14} className="text-gray-300" />}
          {item.to ? (
            <Link to={item.to} className="hover:text-brand-800 transition-colors">
              {item.label}
            </Link>
          ) : (
            <span className="text-gray-800 font-medium">{item.label}</span>
          )}
        </span>
      ))}
    </nav>
  )
}
