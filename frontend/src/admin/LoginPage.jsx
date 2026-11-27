import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, clearAdminToken, setAdminToken } from '../api'

export default function LoginPage() {
  const navigate = useNavigate()
  const [token, setToken] = useState('')
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setError(null)
    setLoading(true)
    setAdminToken(token.trim())
    try {
      await api.ping()
      navigate('/admin', { replace: true })
    } catch {
      clearAdminToken()
      setError('Неверный токен')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="admin-login">
      <form className="card" onSubmit={submit}>
        <h1>Вход в админку</h1>
        <input
          type="password"
          placeholder="Токен"
          value={token}
          onChange={(e) => setToken(e.target.value)}
          autoFocus
          required
        />
        <button className="btn" disabled={loading}>{loading ? 'Проверяем…' : 'Войти'}</button>
        {error && <p className="error">{error}</p>}
      </form>
    </div>
  )
}