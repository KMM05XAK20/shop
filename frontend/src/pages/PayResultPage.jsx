import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { company } from '../company'
import { formatRub } from '../format'
import Layout from '../components/Layout'

const MAX_ATTEMPTS = 6 // ~12 секунд ждём подтверждения от банка

export default function PayResultPage() {
  const { token } = useParams()
  const [order, setOrder] = useState(null)
  const [gaveUp, setGaveUp] = useState(false)

  useEffect(() => {
    let attempts = 0
    let timer
    let stopped = false

    async function check() {
      try {
        const o = await api.getPublicOrder(token)
        if (stopped) return
        setOrder(o)
        if (o.status !== 'awaiting_payment') return // финальный статус — хватит
      } catch {
        /* сеть моргнула — пробуем ещё */
      }
      attempts += 1
      if (attempts < MAX_ATTEMPTS) timer = setTimeout(check, 2000)
      else setGaveUp(true)
    }

    check()
    return () => {
      stopped = true
      clearTimeout(timer)
    }
  }, [token])

  let content
  if (order?.status === 'paid') {
    content = (
      <>
        <h1>Спасибо, оплата прошла ✅</h1>
        <p>Заказ №{order.id} на сумму {formatRub(order.total)} оплачен. Чек придёт на почту.</p>
      </>
    )
  } else if (!gaveUp && (!order || order.status === 'awaiting_payment')) {
    content = <p>Проверяем оплату…</p>
  } else if (order?.status === 'awaiting_payment') {
    content = (
      <>
        <h1>Оплата не прошла</h1>
        <p>Деньги не списаны. Можно попробовать ещё раз.</p>
        <Link className="btn" to={`/pay/${token}`}>Вернуться к заказу</Link>
      </>
    )
  } else {
    content = (
      <p className="error">
        Не удалось подтвердить оплату. Свяжитесь с нами: {company.phone}, {company.email}
      </p>
    )
  }

  return <Layout>{content}</Layout>
}