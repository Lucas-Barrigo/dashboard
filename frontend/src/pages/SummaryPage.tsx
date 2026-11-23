import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { checklistApi } from '../api'
import type { ChecklistSummary, ChecklistQuestionWithAnswer } from '../api'
import { Card, Spinner, Button, Badge, ScoreRing, LinkedText } from '../components/ui'

export default function SummaryPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const navigate = useNavigate()
  const [summary, setSummary] = useState<ChecklistSummary | null>(null)
  const [questions, setQuestions] = useState<ChecklistQuestionWithAnswer[]>([])
  const [loading, setLoading] = useState(true)
  const [showGaps, setShowGaps] = useState(true)

  useEffect(() => {
    const load = async () => {
      const [data, qs] = await Promise.all([
        checklistApi.getSummary(parseInt(projectId!)),
        checklistApi.getQuestions(parseInt(projectId!)),
      ])
      setSummary(data)
      setQuestions(qs)
      setLoading(false)
    }
    load()
  }, [projectId])

  if (loading) return <Spinner />
  if (!summary) return <div>Erro ao carregar summary</div>

  const overallPercent = summary.total > 0 ? Math.round((summary.answered / summary.total) * 100) : 0
  // Conformidade = controlos conformes (Sim) sobre os aplicáveis (Sim + Não + On Going); N/A excluído
  const applicable = summary.sim + summary.nao + summary.em_curso
  const compliancePercent = applicable > 0 ? Math.round((summary.sim / applicable) * 100) : 0

  // Non-compliant items: answered "Não" on an active pillar
  const gaps = questions.filter(q => q.pillar_active && q.answer === 'nao')
  // Unanswered items on active pillars
  const unanswered = questions.filter(q => q.pillar_active && q.answer === null)
  // In-progress items: answered "On Going" - shown as warnings
  const ongoing = questions.filter(q => q.pillar_active && q.answer === 'em_curso')

  const fases = ['Requisitos e Planeamento', 'Design e Arquitetura', 'Implementação', 'Testes', 'Deployment e Operações']
  const gapsByFase = fases
    .map(fase => ({ fase, items: gaps.filter(g => g.fase === fase) }))
    .filter(g => g.items.length > 0)

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header with back button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
        <h1 className="text-2xl md:text-3xl font-bold">Resumo da Framework</h1>
        <Button variant="secondary" onClick={() => navigate(`/projects/${projectId}/checklist`)}>
          ← Voltar ao Projeto
        </Button>
      </div>

      {/* Overall Stats */}
      <Card className="p-4 md:p-6 mb-8">
        <div className="flex flex-col sm:flex-row items-center gap-4 md:gap-8">
          <div className="text-center">
            <ScoreRing score={compliancePercent} size={96} />
            <p className="text-xs text-gray-500 mt-1 font-medium">Conformidade</p>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4 md:gap-6 flex-1 w-full">
            <div>
              <p className="text-gray-600 text-sm">Total</p>
              <p className="text-3xl font-bold">{summary.total}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Respondidas</p>
              <p className="text-3xl font-bold text-brand-800">{summary.answered}</p>
              <p className="text-sm text-gray-500">{overallPercent}%</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Conformes (Sim)</p>
              <p className="text-3xl font-bold text-green-600">{summary.sim}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Em falta (Não)</p>
              <p className="text-3xl font-bold text-red-600">{summary.nao}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">On Going</p>
              <p className="text-3xl font-bold text-amber-500">{summary.em_curso}</p>
            </div>
          </div>
        </div>
      </Card>

      {/* Gaps / Warnings */}
      {(gaps.length > 0 || unanswered.length > 0 || ongoing.length > 0) && (
        <Card className="mb-8 border-red-200">
          <button
            onClick={() => setShowGaps(v => !v)}
            className="w-full flex items-center justify-between px-5 py-4 text-left"
          >
            <div className="flex items-center gap-3">
              <span className="text-2xl">⚠️</span>
              <div>
                <h2 className="text-lg font-semibold text-red-700">
                  {gaps.length} controlo{gaps.length === 1 ? '' : 's'} em falta
                </h2>
                <p className="text-sm text-gray-500">
                  Respostas "Não" em pilares ativos
                  {ongoing.length > 0 && ` · ${ongoing.length} on going`}
                  {unanswered.length > 0 && ` · ${unanswered.length} por responder`}
                </p>
              </div>
            </div>
            <span className="text-gray-400 text-sm">{showGaps ? 'Ocultar ▲' : 'Expandir ▼'}</span>
          </button>

          {showGaps && (
            <div className="px-5 pb-5 space-y-6">
              {gapsByFase.map(({ fase, items }) => (
                <div key={fase}>
                  <h3 className="text-sm font-semibold text-gray-700 mb-2">{fase}</h3>
                  <div className="space-y-2">
                    {items.map(q => (
                      <div key={q.id} className="flex items-start gap-3 bg-red-50 border border-red-100 rounded-lg p-3">
                        <button onClick={() => navigate(`/projects/${projectId}/checklist?control=${q.id}`)} title="Abrir na checklist" className="shrink-0"><Badge className="bg-red-100 text-red-800 text-xs hover:underline cursor-pointer">{q.id}</Badge></button>
                        <div className="min-w-0">
                          <p className="text-sm font-medium text-gray-800">{q.topic_title}</p>
                          <p className="text-sm text-gray-600"><LinkedText text={q.control_description} /></p>
                        </div>
                        <Badge className="bg-gray-100 text-gray-600 text-xs shrink-0 ml-auto">{q.pillar}</Badge>
                      </div>
                    ))}
                  </div>
                </div>
              ))}

              {ongoing.length > 0 && (
                <div>
                  <h3 className="text-sm font-semibold text-amber-700 mb-2">On Going</h3>
                  <div className="space-y-2">
                    {ongoing.map(q => (
                      <div key={q.id} className="flex items-start gap-3 bg-amber-50 border border-amber-200 rounded-lg p-3">
                        <button onClick={() => navigate(`/projects/${projectId}/checklist?control=${q.id}`)} title="Abrir na checklist" className="shrink-0"><Badge className="bg-amber-100 text-amber-800 text-xs hover:underline cursor-pointer">{q.id}</Badge></button>
                        <div className="min-w-0">
                          <p className="text-sm font-medium text-gray-800">{q.topic_title}</p>
                          <p className="text-sm text-gray-600"><LinkedText text={q.control_description} /></p>
                        </div>
                        <Badge className="bg-gray-100 text-gray-600 text-xs shrink-0 ml-auto">{q.fase}</Badge>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {unanswered.length > 0 && (
                <div>
                  <h3 className="text-sm font-semibold text-gray-700 mb-2">Por responder</h3>
                  <div className="space-y-2">
                    {unanswered.map(q => (
                      <div key={q.id} className="flex items-start gap-3 bg-yellow-50 border border-yellow-100 rounded-lg p-3">
                        <button onClick={() => navigate(`/projects/${projectId}/checklist?control=${q.id}`)} title="Abrir na checklist" className="shrink-0"><Badge className="bg-yellow-100 text-yellow-800 text-xs hover:underline cursor-pointer">{q.id}</Badge></button>
                        <div className="min-w-0">
                          <p className="text-sm font-medium text-gray-800">{q.topic_title}</p>
                          <p className="text-sm text-gray-600"><LinkedText text={q.control_description} /></p>
                        </div>
                        <Badge className="bg-gray-100 text-gray-600 text-xs shrink-0 ml-auto">{q.fase}</Badge>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </Card>
      )}

      {/* By Pillar */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">Por Pilar</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3 md:gap-4">
          {summary.by_pillar.map(p => (
            <Card key={p.pillar} className="p-4 text-center">
              <p className="font-bold text-lg mb-2">{p.pillar}</p>
              <p className="text-sm text-gray-600">
                {p.answered} / {p.total}
              </p>
              <p className="text-xs text-gray-500 mt-1">
                Sim: {p.sim} | Não: {p.nao} | N/A: {p.nao_aplicavel} | On Going: {p.em_curso}
              </p>
            </Card>
          ))}
        </div>
      </div>

      {/* By Fase */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Por Fase</h2>
        <div className="space-y-2">
          {summary.by_fase.map(f => {
            const pct = f.total > 0 ? Math.round((f.answered / f.total) * 100) : 0
            return (
              <Card key={f.fase} className="p-4">
                <div className="flex justify-between items-center">
                  <p className="font-medium">{f.fase}</p>
                  <p className="text-sm text-gray-600">
                    {f.answered} / {f.total} ({pct}%){f.nao > 0 && <span className="text-red-600 ml-2">· {f.nao} em falta</span>}{f.em_curso > 0 && <span className="text-amber-600 ml-2">· {f.em_curso} on going</span>}
                  </p>
                </div>
                <div className="h-2 bg-gray-200 rounded mt-2 overflow-hidden">
                  <div className="h-full bg-brand-600" style={{ width: `${pct}%` }} />
                </div>
              </Card>
            )
          })}
        </div>
      </div>
    </div>
  )
}
