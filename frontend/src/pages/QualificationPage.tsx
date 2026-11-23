import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { qualificationApi, projectsApi } from '../api'
import type { PillarQuestion, Project } from '../api'
import { Card, Button, Spinner, Input, FormField, Modal } from '../components/ui'

export default function QualificationPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState<PillarQuestion[]>([])
  const [answers, setAnswers] = useState<Record<string, boolean>>({})
  const [project, setProject] = useState<Project | null>(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [showSignModal, setShowSignModal] = useState(false)
  const [signedBy, setSignedBy] = useState('')

  useEffect(() => {
    const load = async () => {
      const p = await projectsApi.get(parseInt(projectId!))
      setProject(p)
      const qs = await qualificationApi.getQuestions(parseInt(projectId!))
      setQuestions(qs)
      const ans = await qualificationApi.getAnswers(parseInt(projectId!))
      const answerMap: Record<string, boolean> = {}
      ans.forEach(a => {
        answerMap[a.question_key] = a.answer
      })
      setAnswers(answerMap)
      setLoading(false)
    }
    load()
  }, [projectId])

  const handleAnswer = (key: string, value: boolean) => {
    setAnswers(prev => ({ ...prev, [key]: value }))
  }

  const handleSubmit = async () => {
    setSubmitting(true)
    const answersList = questions.map(q => ({ question_key: q.question_key, answer: answers[q.question_key] ?? false }))
    await qualificationApi.submit(parseInt(projectId!), answersList)
    setShowSignModal(true)
    setSubmitting(false)
  }

  const handleSign = async () => {
    if (!signedBy.trim()) return
    await qualificationApi.sign(parseInt(projectId!), signedBy)
    setShowSignModal(false)
    navigate(`/projects/${projectId}/checklist`)
  }

  if (loading) return <Spinner />
  if (!project) return <div>Projeto não encontrado</div>

  const pillarGroups = ['P1', 'P2', 'P3', 'P4', 'P5'].map(p => ({
    pillar: p,
    questions: questions.filter(q => q.pillar === p),
  }))

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl md:text-3xl font-bold mb-2">DORA Pillar Qualification</h1>
        <p className="text-gray-600">Responda as 15 perguntas para ativar os pilares aplicáveis ao seu projeto</p>
        {project.qualification_signed_by && (
          <div className="mt-3 p-3 bg-green-50 border border-green-200 rounded-lg">
            <p className="text-sm text-green-700">
              ✓ Assinado por <strong>{project.qualification_signed_by}</strong> em {new Date(project.qualification_signed_at!).toLocaleDateString('pt-PT')}
            </p>
            <p className="text-xs text-green-600 mt-1">Pode editar as respostas e assinar novamente</p>
          </div>
        )}
      </div>

      {pillarGroups.map(group => (
        <div key={group.pillar} className="mb-5">
          <h2 className="text-lg font-semibold mb-2 text-brand-800">{group.pillar}</h2>
          {group.questions.map(q => (
            <Card key={q.question_key} className="mb-2 px-4 py-2 flex flex-col sm:flex-row sm:items-center justify-between gap-3 sm:gap-4">
              <p className="font-medium flex-1">{q.question_text}</p>
              <div className="flex flex-wrap gap-2 sm:shrink-0">
                <button
                  onClick={() => handleAnswer(q.question_key, true)}
                  className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                    answers[q.question_key] === true
                      ? 'bg-green-600 text-white'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  Sim
                </button>
                <button
                  onClick={() => handleAnswer(q.question_key, false)}
                  className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                    answers[q.question_key] === false
                      ? 'bg-red-600 text-white'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  Não
                </button>
              </div>
            </Card>
          ))}
        </div>
      ))}

      <div className="flex gap-4">
        <Button onClick={() => navigate(`/projects/${projectId}/checklist`)} variant="secondary" className="flex-1 py-3">
          Continuar sem Assinar
        </Button>
        <Button onClick={handleSubmit} disabled={submitting} className="flex-1 py-3 bg-brand-600 text-gray-900 font-bold">
          {submitting ? 'A guardar...' : 'Guardar e Assinar'}
        </Button>
      </div>

      {showSignModal && (
        <Modal title="Assinar Qualificação" onClose={() => setShowSignModal(false)}>
          <div className="space-y-4">
            <p className="text-gray-600">Insira o nome de quem assina esta qualificação:</p>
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
