import { useParams, useNavigate, useSearchParams } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { checklistApi, projectsApi } from '../api'
import type { ChecklistQuestionWithAnswer, Project } from '../api'
import { Card, Badge, Spinner, Button, Modal, Input, Textarea, FormField, LinkedText } from '../components/ui'
import { doraUrl } from '../components/Layout'

const FEEDBACK_OPTIONS = [
  'Controlo de difícil interpretação',
  'Evidência pouco clara ou difícil de obter',
  'Controlo não se aplica a este contexto',
  'Controlo redundante ou duplicado',
  'Fase do ciclo de vida inadequada',
  'Sugestão de melhoria',
  'Outro',
]

export default function ChecklistPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState<ChecklistQuestionWithAnswer[]>([])
  const [project, setProject] = useState<Project | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedFase, setSelectedFase] = useState('Requisitos e Planeamento')
  const [expandedControl, setExpandedControl] = useState<number | null>(null)
  const [showSignModal, setShowSignModal] = useState(false)
  const [signedBy, setSignedBy] = useState('')
  const [signatures, setSignatures] = useState<Array<any>>([])
  const [highlightId, setHighlightId] = useState<number | null>(null)
  const [searchParams] = useSearchParams()
  const [feedbackFor, setFeedbackFor] = useState<ChecklistQuestionWithAnswer | null>(null)
  const [feedbackCategory, setFeedbackCategory] = useState('')
  const [feedbackComment, setFeedbackComment] = useState('')
  const [feedbackSent, setFeedbackSent] = useState(false)

  useEffect(() => {
    const load = async () => {
      // Reload project to get updated pillar flags
      const p = await projectsApi.get(parseInt(projectId!))
      setProject(p)
      const qs = await checklistApi.getQuestions(parseInt(projectId!), selectedFase)
      setQuestions(qs)
      setLoading(false)
    }
    load()
  }, [projectId, selectedFase])

  useEffect(() => {
    const loadSigs = async () => {
      const s = await checklistApi.getSignatures(parseInt(projectId!))
      setSignatures(s)
    }
    loadSigs()
  }, [projectId])

  // Scroll to a referenced control once its fase is loaded
  useEffect(() => {
    if (highlightId === null) return
    const el = document.getElementById(`q-${highlightId}`)
    if (!el) return
    el.scrollIntoView({ behavior: 'smooth', block: 'center' })
    const t = setTimeout(() => setHighlightId(null), 2500)
    return () => clearTimeout(t)
  }, [highlightId, questions])

  const goToControl = async (id: number) => {
    const all = await checklistApi.getQuestions(parseInt(projectId!))
    const target = all.find(q => q.id === id)
    if (!target) return
    setSelectedFase(target.fase)
    setHighlightId(id)
  }

  // Deep link from Summary: ?control=<id>
  useEffect(() => {
    const id = Number(searchParams.get('control'))
    if (id) goToControl(id)
  }, [searchParams])

  const openFeedback = (q: ChecklistQuestionWithAnswer) => {
    setFeedbackFor(q)
    setFeedbackCategory('')
    setFeedbackComment('')
    setFeedbackSent(false)
  }

  const handleSendFeedback = async () => {
    if (!feedbackFor) return
    await checklistApi.sendFeedback(parseInt(projectId!), {
      question_id: feedbackFor.id,
      category: feedbackCategory,
      comment: feedbackComment.trim() || undefined,
    })
    setFeedbackSent(true)
  }

  const handleAnswer = async (questionId: number, answer: 'sim' | 'nao' | 'nao_aplicavel' | 'em_curso' | null) => {
    await checklistApi.submitAnswer(parseInt(projectId!), { question_id: questionId, answer })
    setQuestions(prev => prev.map(q => q.id === questionId ? { ...q, answer } : q))
  }

  // Responde Sim a todos os controlos da fase atual em pilares ativos
  const handleAnswerAllSim = async () => {
    const targets = questions.filter(q => q.fase === selectedFase && q.pillar_active)
    if (!targets.length || !window.confirm(`Responder "Sim" a ${targets.length} controlos desta fase? Isto substitui as respostas existentes.`)) return
    await Promise.all(targets.map(q => checklistApi.submitAnswer(parseInt(projectId!), { question_id: q.id, answer: 'sim' })))
    const ids = new Set(targets.map(q => q.id))
    setQuestions(prev => prev.map(q => ids.has(q.id) ? { ...q, answer: 'sim' } : q))
  }

  if (loading) return <Spinner />

  const fases = ['Requisitos e Planeamento', 'Design e Arquitetura', 'Implementação', 'Testes', 'Deployment e Operações']
  const currentFaseQuestions = questions.filter(q => q.fase === selectedFase)
  const currentFaseSignature = signatures.find(s => s.fase === selectedFase)

  const handleSave = async () => {
    // answers are saved per-question, but force reload to reflect persisted state
    setLoading(true)
    const qs = await checklistApi.getQuestions(parseInt(projectId!), selectedFase)
    setQuestions(qs)
    setLoading(false)
  }

  const handleSign = async () => {
    setShowSignModal(false)
    if (!signedBy.trim()) return
    await checklistApi.sign(parseInt(projectId!), selectedFase, signedBy)
    // reload signatures and project
    const s = await checklistApi.getSignatures(parseInt(projectId!))
    setSignatures(s)
    const p = await projectsApi.get(parseInt(projectId!))
    setProject(p)
    setSignedBy('')
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-start gap-3 mb-6">
        <div>
          <h1 className="text-2xl md:text-3xl font-bold mb-2">Framework DSIF</h1>
          {project?.qualification_signed_by && (
            <p className="text-sm text-gray-600">
              ✓ Qualificação assinada por <strong>{project.qualification_signed_by}</strong>
            </p>
          )}
        </div>
        <div className="flex flex-wrap gap-2">
          <Button onClick={() => navigate(`/projects/${projectId}/qualification`)} variant="secondary" size="sm">
            Editar Qualificação
          </Button>
          <Button onClick={() => navigate(`/projects/${projectId}/summary`)} variant="secondary" size="sm">
            Ver Resumo
          </Button>
        </div>
      </div>

      {/* Fase Tabs */}
      <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
        {fases.map(fase => (
          <button
            key={fase}
            onClick={() => setSelectedFase(fase)}
            className={`px-4 py-2 rounded whitespace-nowrap font-medium ${
              selectedFase === fase ? 'bg-brand-600 text-gray-900' : 'bg-gray-200 text-gray-700'
            }`}
          >
            {fase}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap justify-end items-center gap-3 mb-6">
        {currentFaseSignature ? (
          <div className="text-sm text-green-700 mr-4">✓ Assinado por <strong>{currentFaseSignature.signed_by}</strong></div>
        ) : null}
        <Button variant="secondary" onClick={handleAnswerAllSim} size="sm">Responder Sim a tudo</Button>
        <Button variant="secondary" onClick={handleSave} size="sm">Guardar</Button>
        <Button onClick={() => setShowSignModal(true)} className="bg-brand-600 text-gray-900" size="sm">Guardar e Assinar</Button>
      </div>

      {/* Questions grouped by Pillar */}
      {['P1', 'P2', 'P3', 'P4', 'P5'].map(pillar => {
        const pillarQs = currentFaseQuestions.filter(q => q.pillar === pillar)
        if (!pillarQs.length) return null

        return (
          <div key={pillar} className="mb-5">
            <h2 className="text-lg font-semibold mb-2 flex items-center gap-2">
              {pillar}
              {!pillarQs[0].pillar_active && <Badge>Pilar não ativo</Badge>}
            </h2>

            {pillarQs.map(q => (
              <Card key={q.id} className={`mb-2 px-4 py-2 ${!q.pillar_active ? 'opacity-60' : ''} ${highlightId === q.id ? 'ring-2 ring-brand-500' : ''}`}>
                <div id={`q-${q.id}`} className="flex flex-col md:flex-row md:items-center justify-between gap-3 md:gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-1">
                      <Badge className="bg-gray-200 text-gray-800 text-xs">Controlo {q.id}</Badge>
                      {q.dora_article && (
                        <a href={doraUrl(`art_${q.dora_article}`)} target="_blank" rel="noreferrer" title="Abrir artigo no EUR-Lex">
                          <Badge className="bg-brand-100 text-brand-900 text-xs hover:bg-brand-200">Art. {q.dora_article}</Badge>
                        </a>
                      )}
                    </div>
                    <p className="font-medium mb-1"><LinkedText text={q.control_description} onRef={goToControl} /></p>
                    <button
                      onClick={() => setExpandedControl(expandedControl === q.id ? null : q.id)}
                      className="text-brand-800 text-sm underline"
                    >
                      {expandedControl === q.id ? 'Ocultar' : 'Ver'} Evidência
                    </button>
                    <button onClick={() => openFeedback(q)} className="text-gray-500 text-sm underline ml-4">
                      Feedback
                    </button>
                    {expandedControl === q.id && <p className="text-sm text-gray-700 mt-2 bg-gray-50 p-2 rounded"><LinkedText text={q.question_text} /></p>}
                  </div>

                  <div className="flex flex-wrap gap-2 md:shrink-0">
                    <button
                      onClick={() => handleAnswer(q.id, 'sim')}
                      disabled={!q.pillar_active}
                      className={`px-3 py-1 rounded text-sm font-medium ${
                        q.answer === 'sim' ? 'bg-green-600 text-white' : 'bg-gray-200'
                      } ${!q.pillar_active ? 'cursor-not-allowed opacity-50' : ''}`}
                    >
                      Sim
                    </button>
                    <button
                      onClick={() => handleAnswer(q.id, 'nao')}
                      disabled={!q.pillar_active}
                      className={`px-3 py-1 rounded text-sm font-medium ${
                        q.answer === 'nao' ? 'bg-red-600 text-white' : 'bg-gray-200'
                      } ${!q.pillar_active ? 'cursor-not-allowed opacity-50' : ''}`}
                    >
                      Não
                    </button>
                    <button
                      onClick={() => handleAnswer(q.id, 'nao_aplicavel')}
                      disabled={!q.pillar_active}
                      className={`px-3 py-1 rounded text-sm font-medium ${
                        q.answer === 'nao_aplicavel' ? 'bg-yellow-600 text-white' : 'bg-gray-200'
                      } ${!q.pillar_active ? 'cursor-not-allowed opacity-50' : ''}`}
                    >
                      N/A
                    </button>
                    <button
                      onClick={() => handleAnswer(q.id, 'em_curso')}
                      disabled={!q.pillar_active}
                      className={`px-3 py-1 rounded text-sm font-medium whitespace-nowrap ${
                        q.answer === 'em_curso' ? 'bg-amber-500 text-white' : 'bg-gray-200'
                      } ${!q.pillar_active ? 'cursor-not-allowed opacity-50' : ''}`}
                    >
                      On Going
                    </button>
                    <button
                      onClick={() => handleAnswer(q.id, null)}
                      disabled={!q.pillar_active || q.answer === null}
                      className={`px-3 py-1 rounded text-sm font-medium whitespace-nowrap bg-gray-100 text-gray-600 ${
                        !q.pillar_active || q.answer === null ? 'cursor-not-allowed opacity-50' : 'hover:bg-gray-200'
                      }`}
                    >
                      Limpar resposta
                    </button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )
      })}

      {/* Bottom action bar - repeats save/sign at the end of the phase */}
      <div className="flex flex-wrap justify-end items-center gap-3 mt-4 mb-8 border-t pt-6">
        {currentFaseSignature ? (
          <div className="text-sm text-green-700 mr-4">✓ Assinado por <strong>{currentFaseSignature.signed_by}</strong></div>
        ) : null}
        <Button variant="secondary" onClick={handleSave} size="sm">Guardar</Button>
        <Button onClick={() => setShowSignModal(true)} className="bg-brand-600 text-gray-900" size="sm">Guardar e Assinar</Button>
      </div>

      {showSignModal && (
        <Modal title={`Assinar fase ${selectedFase}`} onClose={() => setShowSignModal(false)}>
          <div className="space-y-4">
            <p className="text-gray-600">Insira o nome de quem assina esta fase:</p>
            <FormField label="Nome do Responsável *">
              <Input
                value={signedBy}
                onChange={e => setSignedBy(e.target.value)}
                placeholder="Ex: João Silva"
                autoFocus
              />
            </FormField>
            <div className="flex justify-end gap-2 pt-2">
              <Button variant="secondary" onClick={() => setShowSignModal(false)}>
                Cancelar
              </Button>
              <Button onClick={handleSign} disabled={!signedBy.trim()}>
                Assinar
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {feedbackFor && (
        <Modal title={`Feedback - Controlo ${feedbackFor.id}`} onClose={() => setFeedbackFor(null)}>
          {feedbackSent ? (
            <div className="space-y-4">
              <p className="text-green-700">Obrigado! O seu feedback foi registado.</p>
              <div className="flex justify-end">
                <Button onClick={() => setFeedbackFor(null)}>Fechar</Button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <p className="text-sm text-gray-600">{feedbackFor.control_description}</p>
              <FormField label="Tipo de feedback *">
                <div className="space-y-1">
                  {FEEDBACK_OPTIONS.map(opt => (
                    <label key={opt} className="flex items-center gap-2 text-sm cursor-pointer">
                      <input
                        type="radio"
                        name="feedback-category"
                        value={opt}
                        checked={feedbackCategory === opt}
                        onChange={() => setFeedbackCategory(opt)}
                      />
                      {opt}
                    </label>
                  ))}
                </div>
              </FormField>
              <FormField label="Comentário">
                <Textarea
                  value={feedbackComment}
                  onChange={e => setFeedbackComment(e.target.value)}
                  placeholder="Descreva o problema ou sugestão (opcional)"
                />
              </FormField>
              <div className="flex justify-end gap-2 pt-2">
                <Button variant="secondary" onClick={() => setFeedbackFor(null)}>Cancelar</Button>
                <Button onClick={handleSendFeedback} disabled={!feedbackCategory}>Enviar</Button>
              </div>
            </div>
          )}
        </Modal>
      )}
    </div>
  )
}
