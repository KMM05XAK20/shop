const rub = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })

// бэк хранит копейки
export const formatRub = (kopecks) => rub.format(kopecks / 100)

export const formatDate = (iso) =>
  new Date(iso).toLocaleString('ru-RU', { dateStyle: 'long', timeStyle: 'short' })

export const formatDateShort = (iso) =>
  new Date(iso).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })

// "2 500,50" -> 250050 (копейки); мусор -> null
export function parseRub(str) {
  const n = Number(String(str).replace(/\s/g, '').replace(',', '.'))
  return Number.isFinite(n) && n > 0 ? Math.round(n * 100) : null
}

export const STATUS_LABELS = {
  awaiting_payment: 'Ждёт оплаты',
  paid: 'Оплачен',
  expired: 'Истёк',
  cancelled: 'Отменён',
  refunded: 'Возврат',
  draft: 'Черновик',
}

// статус "истёк" бэк ставит лениво — показываем честно сразу
export function displayStatus(order) {
  if (
    order.status === 'awaiting_payment' &&
    order.expires_at &&
    new Date(order.expires_at) < new Date()
  ) {
    return 'expired'
  }
  return order.status
}

export const VAT_OPTIONS = [
  { value: 'none', label: 'Без НДС' },
  { value: 'vat0', label: 'НДС 0%' },
  { value: 'vat10', label: 'НДС 10%' },
  { value: 'vat22', label: 'НДС 22%' },
]