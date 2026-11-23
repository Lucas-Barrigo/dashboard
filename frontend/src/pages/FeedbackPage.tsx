import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { checklistApi, type ControlFeedback } from '../api'
import { Card, Badge, Spinner, Empty, Table, Td } from '../components/ui'
import { Breadcrumbs } from '../components/Layout'

export default function FeedbackPage() {
  const [items, setItems] = useState<ControlFeedback[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    checklistApi.listFeedback().then(f => { setItems(f); setLoading(false) })
  }, [])

  return (
    <div>
      <Breadcrumbs items={[{ label: 'Feedbacks' }]} />
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Feedbacks</h1>
        <p className="text-sm text-gray-500 mt-0.5">Feedback deixado pelos utilizadores sobre os controlos</p>
      </div>

      {loading ? <Spinner /> : items.length === 0 ? (
        <Empty message="Ainda não há feedback." />
      ) : (
        <Card>
          <Table headers={['Data', 'Projeto', 'Controlo', 'Tipo', 'Comentário']}>
            {items.map(f => (
              <tr key={f.id} className="align-top">
                <Td className="whitespace-nowrap">{new Date(f.created_at).toLocaleString('pt-PT')}</Td>
                <Td>{f.project_name}</Td>
                <Td>
                  <Link to={`/projects/${f.project_id}/checklist?control=${f.question_id}`} title={f.control_description}>
                    <Badge className="bg-gray-200 text-gray-800 text-xs hover:underline">Controlo {f.question_id}</Badge>
                  </Link>
                  <p className="text-xs text-gray-500 mt-1">{f.fase}</p>
                </Td>
                <Td>{f.category}</Td>
                <Td className="whitespace-pre-wrap">{f.comment ?? '-'}</Td>
              </tr>
            ))}
          </Table>
        </Card>
      )}
    </div>
  )
}
