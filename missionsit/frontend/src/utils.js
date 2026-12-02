// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

export function money(value, currency) {
  const amount = Number(value || 0)
  try {
    return new Intl.NumberFormat(undefined, {
      style: 'currency',
      currency: currency || 'USD',
      maximumFractionDigits: 0,
    }).format(amount)
  } catch {
    return amount.toLocaleString()
  }
}

export function day(iso, options = { day: 'numeric', month: 'short', year: 'numeric' }) {
  if (!iso) return ''
  return new Date(`${String(iso).slice(0, 10)}T00:00:00`).toLocaleDateString(undefined, options)
}

export function percent(part, whole) {
  if (!whole) return 0
  return Math.max(0, Math.min(100, Math.round((Number(part || 0) / Number(whole)) * 100)))
}

// Where the existing server-rendered pages live; the web app links out to them.
export const links = {
  give: (slug) => `/donate/${encodeURIComponent(slug)}`,
  apply: (trip) => `/apply/${encodeURIComponent(trip)}`,
  signIn: (to = '/missions/portal') => `/login?redirect-to=${encodeURIComponent(to)}`,
  account: '/me',
  desk: '/desk',
}

// How long ago a date was, in words: "today", "3 days ago", "2 weeks ago". Past two months it
// gives the date itself.
export function ago(iso) {
  if (!iso) return ''
  const then = new Date(`${String(iso).slice(0, 10)}T00:00:00`)
  const now = new Date()
  now.setHours(0, 0, 0, 0)
  const days = Math.round((now - then) / 86400000)
  if (days <= 0) return 'today'
  if (days === 1) return 'yesterday'
  if (days < 14) return `${days} days ago`
  if (days < 60) return `${Math.round(days / 7)} weeks ago`
  return `on ${day(iso)}`
}

// "1 church" or "3 churches".
export function plural(n, one, many) {
  return n === 1 ? `1 ${one}` : `${Number(n || 0).toLocaleString()} ${many}`
}
