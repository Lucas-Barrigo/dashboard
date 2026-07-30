import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { checklistApi, projectsApi } from '../api'
import type { ChecklistQuestionWithAnswer, Project } from '../api'
import { Card, Badge, Spinner, Button, Modal, Input, FormField } from '../components/ui'

export default function ChecklistPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState<ChecklistQuestionWithAnswer[]>([])
  const [project, setProject] = useState<Project | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedFase, setSelectedFase] = useState('Planeamento')
  const [expandedControl, setExpandedControl] = useState<number | null>(null)
  const [showSignModal, setShowSignModal] = useState(false)
  const [signedBy, setSignedBy] = useState('')
  const [signatures, setSignatures] = useState<Array<any>>([])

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

  const handleAnswer = async (questionId: number, answer: 'sim' | 'nao' | 'nao_aplicavel') => {
    await checklistApi.submitAnswer(parseInt(projectId!), { question_id: questionId, answer })
    setQuestions(prev => prev.map(q => q.id === questionId ? { ...q, answer } : q))
  }

  if (loading) return <Spinner />

  const fases = ['Planeamento', 'Codificação', 'Construção', 'Teste', 'Deploy', 'Operação', 'Monitorização']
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
    <div className="p-6 max-w-6xl mx-auto">
      <div className="flex justify-between items-start mb-6">
        <div>
          <h1 className="text-3xl font-bold mb-2">Checklist DORA</h1>
          {project?.qualification_signed_by && (
            <p className="text-sm text-gray-600">
              ✓ Qualificação assinada por <strong>{project.qualification_signed_by}</strong>
            </p>
          )}
        </div>
        <div className="flex gap-2">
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
              selectedFase === fase ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-700'
            }`}
          >
            {fase}
          </button>
        ))}
      </div>

      <div className="flex justify-end gap-3 mb-6">
        {currentFaseSignature ? (
          <div className="text-sm text-green-700 mr-4">✓ Assinado por <strong>{currentFaseSignature.signed_by}</strong></div>
        ) : null}
        <Button variant="secondary" onClick={handleSave} size="sm">Guardar</Button>
        <Button onClick={() => setShowSignModal(true)} className="bg-blue-600 text-white" size="sm">Guardar e Assinar</Button>
      </div>

      {/* Questions grouped by Pillar */}
      {['P1', 'P2', 'P3', 'P4', 'P5'].map(pillar => {
        const pillarQs = currentFaseQuestions.filter(q => q.pillar === pillar)
        if (!pillarQs.length) return null

        return (
          <div key={pillar} className="mb-8">
            <h2 className="text-lg font-semibold mb-3 flex items-center gap-2">
              {pillar}
              {!pillarQs[0].pillar_active && <Badge>Pilar não ativo</Badge>}
            </h2>

            {pillarQs.map(q => (
              <Card key={q.id} className={`mb-4 p-4 ${!q.pillar_active ? 'opacity-60' : ''}`}>
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <Badge className="bg-gray-200 text-gray-800 text-xs">{q.dora_article}</Badge>
                      <span className="text-sm text-gray-600">{q.topic_title}</span>
                    </div>
                    <p className="font-medium mb-2">{q.question_text}</p>
                    <button
                      onClick={() => setExpandedControl(expandedControl === q.id ? null : q.id)}
                      className="text-blue-600 text-sm underline"
                    >
                      {expandedControl === q.id ? 'Ocultar' : 'Ver'} controlo
                    </button>
                    {expandedControl === q.id && <p className="text-sm text-gray-700 mt-2 bg-gray-50 p-2 rounded">{q.control_description}</p>}
                  </div>

                  <div className="flex gap-2">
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
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )
      })}

      {/* Bottom action bar — repeats save/sign at the end of the phase */}
      <div className="flex justify-end items-center gap-3 mt-4 mb-8 border-t pt-6">
        {currentFaseSignature ? (
          <div className="text-sm text-green-700 mr-4">✓ Assinado por <strong>{currentFaseSignature.signed_by}</strong></div>
        ) : null}
        <Button variant="secondary" onClick={handleSave} size="sm">Guardar</Button>
        <Button onClick={() => setShowSignModal(true)} className="bg-blue-600 text-white" size="sm">Guardar e Assinar</Button>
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
    </div>
  )
}
