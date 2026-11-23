import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import { X, Search } from 'lucide-react'
import glossary from '../glossary.json'

type Entry = { term: string; category: string; definition: string; aliases?: string[] }

const ENTRIES = glossary as Entry[]
// Category order follows the order of first appearance in glossary.json
const CATEGORIES = [...new Set(ENTRIES.map(e => e.category))]
// ponytail: these categories are everyday words ("Sim", "Controlo", "Processos"), so they stay out of in-text linking
const UNLINKED_CATEGORIES = new Set(['A ferramenta', 'Camadas DSIF'])

// Every form (term + aliases) that should be clickable in control/evidence text
const BY_FORM = new Map<string, Entry>()
for (const e of ENTRIES) {
  if (UNLINKED_CATEGORIES.has(e.category)) continue
  for (const f of [e.term, ...(e.aliases ?? [])]) BY_FORM.set(f, e)
}
// Longest first so "RTO/RPO" wins over "RTO"; whole words only so "TIC" doesn't match inside another word
const TERM_RE = new RegExp(
  `(?<![\\p{L}\\p{N}])(${[...BY_FORM.keys()]
    .sort((a, b) => b.length - a.length)
    .map(f => f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
    .join('|')})(?![\\p{L}\\p{N}])`,
  'u',
)

const normalize = (s: string) => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
const entryId = (term: string) => `gloss-${ENTRIES.findIndex(e => e.term === term)}`

const GlossaryContext = createContext<(term?: string) => void>(() => {})
export const useGlossary = () => useContext(GlossaryContext)

export function GlossaryProvider({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false)
  const [target, setTarget] = useState<string | null>(null)
  const returnFocus = useRef<HTMLElement | null>(null)

  const show = useCallback((term?: string) => {
    returnFocus.current = document.activeElement as HTMLElement
    setTarget(term ?? null)
    setOpen(true)
  }, [])

  const close = () => {
    setOpen(false)
    returnFocus.current?.focus()
  }

  return (
    <GlossaryContext.Provider value={show}>
      {children}
      {open && <GlossaryPanel target={target} onClose={close} />}
    </GlossaryContext.Provider>
  )
}

function GlossaryPanel({ target, onClose }: { target: string | null; onClose: () => void }) {
  const [query, setQuery] = useState('')
  const panelRef = useRef<HTMLDivElement>(null)
  const searchRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const el = target ? document.getElementById(entryId(target)) : null
    if (el) {
      el.scrollIntoView({ block: 'center' })
      el.focus({ preventScroll: true })
    } else {
      searchRef.current?.focus()
    }
  }, [target])

  // Esc closes; Tab stays inside the panel
  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.stopPropagation()
      onClose()
    } else if (e.key === 'Tab') {
      const focusable = panelRef.current!.querySelectorAll<HTMLElement>('input, button')
      const first = focusable[0]
      const last = focusable[focusable.length - 1]
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault()
        last.focus()
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault()
        first.focus()
      }
    }
  }

  const q = normalize(query.trim())
  const matches = (e: Entry) =>
    !q || [e.term, e.definition, ...(e.aliases ?? [])].some(s => normalize(s).includes(q))
  const sections = CATEGORIES
    .map(cat => ({ cat, items: ENTRIES.filter(e => e.category === cat && matches(e)) }))
    .filter(s => s.items.length)

  return (
    <div className="fixed inset-0 z-40" role="dialog" aria-modal="true" aria-labelledby="glossary-title" onKeyDown={onKeyDown}>
      <div className="absolute inset-0 bg-black/20" onClick={onClose} />
      <div ref={panelRef} className="absolute right-0 top-0 h-full w-full max-w-md bg-white border-l border-gray-200 shadow-xl flex flex-col">
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-200">
          <h2 id="glossary-title" className="text-lg font-semibold text-gray-900">Glossário</h2>
          <button type="button" onClick={onClose} aria-label="Fechar glossário" className="text-gray-400 hover:text-gray-900 rounded p-1 focus:outline-none focus:ring-2 focus:ring-brand-600">
            <X size={18} />
          </button>
        </div>

        <div className="px-5 py-3 border-b border-gray-200">
          <div className="relative">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              ref={searchRef}
              type="search"
              value={query}
              onChange={e => setQuery(e.target.value)}
              placeholder="Pesquisar termo ou definição"
              aria-label="Pesquisar no glossário"
              className="w-full rounded-lg border border-gray-200 pl-9 pr-3 py-2 text-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-brand-600"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto bg-gray-50 px-5 py-4 space-y-6">
          {sections.length === 0 && <p className="text-sm text-gray-600">Nenhum termo encontrado.</p>}
          {sections.map(({ cat, items }) => (
            <section key={cat}>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-brand-800 mb-2">{cat}</h3>
              <dl className="space-y-2">
                {items.map(e => (
                  <div
                    key={e.term}
                    id={entryId(e.term)}
                    tabIndex={-1}
                    className={`rounded-lg border bg-white p-3 focus:outline-none ${
                      e.term === target ? 'border-brand-600 ring-2 ring-brand-600/40' : 'border-gray-200'
                    }`}
                  >
                    <dt className="text-sm font-semibold text-gray-900">{e.term}</dt>
                    <dd className="text-sm text-gray-600 mt-0.5">{e.definition}</dd>
                  </div>
                ))}
              </dl>
            </section>
          ))}
        </div>
      </div>
    </div>
  )
}

// Turns glossary terms found in text into dotted, clickable links that open the panel on that entry.
export function GlossaryText({ text }: { text: string }) {
  const open = useGlossary()
  return (
    <>
      {text.split(TERM_RE).map((p, i) => {
        if (i % 2 === 0) return p
        const e = BY_FORM.get(p)!
        return (
          <button
            key={i}
            type="button"
            title={e.definition}
            onClick={() => open(e.term)}
            className="underline decoration-dotted cursor-help hover:text-brand-800"
          >
            {p}
          </button>
        )
      })}
    </>
  )
}
