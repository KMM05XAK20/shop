import { useCallback, useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { api } from '../api'
import { displayStatus, formatDateShort, formatRub, STATUS_LABELS } from '../format'

export default function OrdersPage() {
  const location = useLocation()
  const [orders, setOrders] = useState(null)
  const [status, setStatus] = useState('')
  const [msg, setMsg] = useState(location.state?.flash ?? null)
  const [busy, setBusy] = useState(null) // id заказа, по которому идёт действие

  const load = useCallback(() => {
    api.listOrders(status)
      .then(setOrders)
      .catch((e) => setMsg({ type: 'error', text: e.message }))
  }, [status])

  useEffect(() => {
    load()
  }, [load])

  async function act(id, fn, okText) {
    setBusy(id)
    setMsg(null)
    try {
      const updated = await fn()
      setOrders((os) => os.map((o) => (o.id === updated.id ? updated : o)))
      setMsg({ type: 'success', text: okText })
    } catch (e) {
      setMsg({ type: 'error', text: e.message })
    } finally {
      setBusy(null)
    }
  }

  async function copy(url) {
    await navigator.clipboard.writeText(url)
    setMsg({ type: 'success', text: 'Ссылка скопирована' })
  }

  return (
    <>
      <div className="admin-head">
        <h1>Заказы</h1>
        <select value={status} onChange={(e) => setStatus(e.target.value)} style={{ width: 'auto' }}>
          <option value="">Все статусы</option>
          {Object.entries(STATUS_LABELS).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
      </div>

      {msg && <p className={msg.type}>{msg.text}</p>}

      {!orders ? (
        <p>Загрузка…</p>
      ) : orders.length === 0 ? (
        <p className="muted">Заказов нет</p>
      ) : (
        <div className="table-wrap">
          <table className="items admin-table">
            <thead>
              <tr>
                <th>№</th><th>Создан</th><th>Клиент</th><th>Сумма</th>
                <th>Статус</th><th>Счёт отправлен</th><th></th>
              </tr>
            </thead>
            <tbody>
              {orders.map((o) => {
                const st = displayStatus(o)
                return (
                  <tr key={o.id}>
                    <td>{o.id}</td>
                    <td>{formatDateShort(o.created_at)}</td>
                    <td>
                      {o.customer.full_name}
                      <div className="muted">{o.customer.email}</div>
                    </td>
                    <td>{formatRub(o.total)}</td>
                    <td><span className={`badge badge-${st}`}>{STATUS_LABELS[st]}</span></td>
                    <td>{o.invoice_sent_at ? formatDateShort(o.invoice_sent_at) : '—'}</td>
                    <td className="actions">
                      <button onClick={() => copy(o.pay_url)}>Ссылка</button>
                      {st === 'awaiting_payment' && (
                        <>
                          <button
                            disabled={busy === o.id}
                            onClick={() =>
                              act(o.id, () => api.sendInvoice(o.id), `Счёт по заказу №${o.id} отправлен`)
                            }
                          >
                            {o.invoice_sent_at ? 'Отправить ещё раз' : 'Отправить счёт'}
                          </button>
                          <button
                            className="danger"
                            disabled={busy === o.id}
                            onClick={() =>
                              window.confirm(`Отменить заказ №${o.id}?`) &&
                              act(o.id, () => api.cancelOrder(o.id), `Заказ №${o.id} отменён`)
                            }
                          >
                            Отменить
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}