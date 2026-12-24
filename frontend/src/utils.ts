export function formatDate(isoDate: string): string {
  if (!isoDate) return ''
  const [year, month, day] = isoDate.slice(0, 10).split('-')
  if (!year || !month || !day) return isoDate
  return `${year}.${month}.${day}`
}

export function dateParts(isoDate: string): { day: string; monthYear: string } {
  const [year, month, day] = (isoDate || '').slice(0, 10).split('-')
  return {
    day: day || '--',
    monthYear: year && month ? `${year}.${month}` : '',
  }
}

export function externalUrl(value: string): string {
  const url = value.trim()
  if (!url) return ''
  if (/^https?:\/\//i.test(url)) return url
  if (url.startsWith('mailto:')) return url
  return `https://${url}`
}

export function parseTags(value: string): string[] {
  const seen: string[] = []
  for (const raw of value.split(/[,，、]/)) {
    const tag = raw.trim()
    if (tag && !seen.includes(tag)) seen.push(tag)
  }
  return seen
}

export function excerpt(text: string, length = 120): string {
  const flat = text.replace(/\s+/g, ' ').trim()
  return flat.length > length ? `${flat.slice(0, length)}…` : flat
}

export function todayString(): string {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}
