// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

// The prayer requests this browser has tapped "I prayed" on, so a tap counts once and the
// button shows it after a reload. Kept in the browser only: it may be empty in a private
// window, and then the page simply lets the visitor pray again.
import { reactive } from 'vue'
import { call } from 'frappe-ui'

const KEY = 'missions:prayed'
const KEEP = 500

function load() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '[]')
  } catch {
    return []
  }
}

export const prayed = reactive(new Set(load()))

function save() {
  try {
    localStorage.setItem(KEY, JSON.stringify([...prayed].slice(-KEEP)))
  } catch {
    // Storage may be blocked; the count on the server is what matters.
  }
}

// Count one prayer for *request*: at once on the page, then on the server. Puts it back if
// the server says no.
export async function prayFor(request) {
  if (prayed.has(request.name)) return
  prayed.add(request.name)
  request.prayed = (request.prayed || 0) + 1
  try {
    const res = await call('missionsit.api.web.pray_for', { name: request.name })
    request.prayed = res.prayed
    save()
  } catch (err) {
    prayed.delete(request.name)
    request.prayed = Math.max(0, request.prayed - 1)
    throw err
  }
}
