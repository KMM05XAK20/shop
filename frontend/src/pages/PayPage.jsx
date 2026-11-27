import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { company } from '../company'
import { formatDate, formatRub } from '../format'
import Layout from '../components/Layout'

export default function PayPage() {
  const { token } = useParams()
  const [order, setOrder] = useState(null)
  const [error, setError] = useState(null)
  const [paying, setPaying] = useState(false)

  useEffect(() => {
    api.getPublicOrder(token)
      .then(setOrder)
      .catch((e) => setError(e.status === 404 ? 'Заказ не найден' : 'Не удалось загрузить заказ'))
  }, [token])

  async function handlePay() {
    setPaying(true)
    setError(null)
    try {
      const { form_url } = await api.pay(token)
      window.location.href = form_url
    } catch (e) {
      setError(e.message)
      setPaying(false)
      api.getPublicOrder(token).then(setOrder).catch(() => {}) // статус мог поменяться
    }
  }

  if (!order) {
    return <Layout><p className={error ? 'error' : ''}>{error || 'Загрузка…'}</p></Layout>
  }

  return (
    <Layout>
      <h1>Заказ №{order.id}</h1>

      <table className="items">
        <thead>
          <tr><th>Товар</th><th>Кол-во</th><th>Цена</th><th>Сумма</th></tr>
        </thead>
        <tbody>
          {order.items.map((it, i) => (
            <tr key={i}>
              <td>{it.name}</td>
              <td>{it.quantity}</td>
              <td>{formatRub(it.price)}</td>
              <td>{formatRub(it.price * it.quantity)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="total">Итого: {formatRub(order.total)}</p>

      {order.status === 'awaiting_payment' && (
        <div className="pay-block">
          <button className="btn" onClick={handlePay} disabled={paying}>
            {paying ? 'Переходим к оплате…' : `Оплатить ${formatRub(order.total)}`}
          </button>
          {error && <p className="error">{error}</p>}
          <p className="muted">
            Нажимая «Оплатить», вы соглашаетесь с условиями{' '}
            <Link to="/offer">публичной оферты</Link>.
          </p>
          {order.expires_at && (
            <p className="muted">Ссылка действительна до {formatDate(order.expires_at)}</p>
          )}
        </div>
      )}

      {order.status === 'paid' && (
        <p className="success">✅ Заказ оплачен. Чек отправлен на вашу почту.</p>
      )}

      {order.status === 'expired' && (
        <p className="error">
          Срок действия ссылки истёк. Свяжитесь с нами: {company.phone}, {company.email}
        </p>
      )}

      {order.status === 'cancelled' && <p className="error">Заказ отменён.</p>}
    </Layout>
  )
}