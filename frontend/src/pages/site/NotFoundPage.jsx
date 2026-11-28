import { Link } from 'react-router-dom'
import Layout from '../../components/Layout'

export default function NotFoundPage() {
  return (
    <Layout>
      <h1>Страница не найдена</h1>
      <p><Link to="/">На главную</Link></p>
    </Layout>
  )
}