import type {
  Hobby,
  HobbyPayload,
  Note,
  NotePayload,
  NoteSummary,
  Post,
  PostPayload,
  Profile,
  ProfilePayload,
  ResumeData,
  ResumeItem,
  ResumeItemPayload,
} from './types'

const API_BASE = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '')
const TOKEN_KEY = 'pp_admin_token'

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

function errorMessage(data: unknown, status: number): string {
  if (data && typeof data === 'object' && 'detail' in data) {
    const detail = (data as { detail: unknown }).detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      return detail
        .map((item) => (item && typeof item === 'object' && 'msg' in item ? String(item.msg) : String(item)))
        .join('；')
    }
  }
  return `请求失败（${status}）`
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }

  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  } catch {
    throw new ApiError(0, '无法连接服务器，请检查网络或后端服务是否启动')
  }

  if (response.status === 204) return undefined as T

  const text = await response.text()
  let data: unknown = null
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = text
    }
  }

  if (!response.ok) {
    if (response.status === 401 && token) {
      setToken(null)
      window.dispatchEvent(new Event('pp:unauthorized'))
    }
    throw new ApiError(response.status, errorMessage(data, response.status))
  }
  return data as T
}

export const api = {
  // Public
  getProfile: () => request<Profile>('/api/profile'),
  getPosts: () => request<Post[]>('/api/posts'),
  getPost: (id: number) => request<Post>(`/api/posts/${id}`),
  getResume: () => request<ResumeData>('/api/resume'),
  getHobbies: () => request<Hobby[]>('/api/hobbies'),
  getNotes: () => request<NoteSummary[]>('/api/notes'),
  getNote: (id: number) => request<Note>(`/api/notes/${id}`),

  // Auth
  login: (username: string, password: string) =>
    request<{ access_token: string; token_type: string }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<{ username: string }>('/api/auth/me'),

  // Admin
  updateProfile: (payload: ProfilePayload) =>
    request<Profile>('/api/admin/profile', { method: 'PUT', body: JSON.stringify(payload) }),

  adminListPosts: () => request<Post[]>('/api/admin/posts'),
  createPost: (payload: PostPayload) =>
    request<Post>('/api/admin/posts', { method: 'POST', body: JSON.stringify(payload) }),
  updatePost: (id: number, payload: Partial<PostPayload>) =>
    request<Post>(`/api/admin/posts/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deletePost: (id: number) => request<void>(`/api/admin/posts/${id}`, { method: 'DELETE' }),

  adminListResume: () => request<ResumeItem[]>('/api/admin/resume-items'),
  createResumeItem: (payload: ResumeItemPayload) =>
    request<ResumeItem>('/api/admin/resume-items', { method: 'POST', body: JSON.stringify(payload) }),
  updateResumeItem: (id: number, payload: Partial<ResumeItemPayload>) =>
    request<ResumeItem>(`/api/admin/resume-items/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteResumeItem: (id: number) =>
    request<void>(`/api/admin/resume-items/${id}`, { method: 'DELETE' }),

  adminListHobbies: () => request<Hobby[]>('/api/admin/hobbies'),
  createHobby: (payload: HobbyPayload) =>
    request<Hobby>('/api/admin/hobbies', { method: 'POST', body: JSON.stringify(payload) }),
  updateHobby: (id: number, payload: Partial<HobbyPayload>) =>
    request<Hobby>(`/api/admin/hobbies/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteHobby: (id: number) => request<void>(`/api/admin/hobbies/${id}`, { method: 'DELETE' }),

  adminListNotes: () => request<Note[]>('/api/admin/notes'),
  createNote: (payload: NotePayload) =>
    request<Note>('/api/admin/notes', { method: 'POST', body: JSON.stringify(payload) }),
  updateNote: (id: number, payload: Partial<NotePayload>) =>
    request<Note>(`/api/admin/notes/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteNote: (id: number) => request<void>(`/api/admin/notes/${id}`, { method: 'DELETE' }),

  uploadFile: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return request<{ url: string }>('/api/admin/uploads', { method: 'POST', body: form })
  },
}
