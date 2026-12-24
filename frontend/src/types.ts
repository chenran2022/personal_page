export type ResumeKind = 'experience' | 'education' | 'project' | 'skill'

export interface Profile {
  id: number
  name: string
  tagline: string
  bio: string
  avatar_url: string
  location: string
  email: string
  github_url: string
  resume_url: string
  quote: string
  quote_author: string
  updated_at: string
}

export interface Post {
  id: number
  title: string
  content: string
  entry_date: string
  mood: string
  tags: string[]
  cover_url: string
  is_published: boolean
  created_at: string
  updated_at: string
}

export interface PostPayload {
  title: string
  content: string
  entry_date: string | null
  mood: string
  tags: string[]
  cover_url: string
  is_published: boolean
}

export interface ResumeItem {
  id: number
  kind: ResumeKind
  title: string
  subtitle: string
  period: string
  description: string
  level: number | null
  tags: string[]
  link: string
  sort_order: number
  created_at: string
  updated_at: string
}

export interface ResumeItemPayload {
  kind: ResumeKind
  title: string
  subtitle: string
  period: string
  description: string
  level: number | null
  tags: string[]
  link: string
  sort_order: number
}

export interface ResumeData {
  experience: ResumeItem[]
  education: ResumeItem[]
  project: ResumeItem[]
  skill: ResumeItem[]
}

export interface Hobby {
  id: number
  parent_id: number | null
  title: string
  category: string
  description: string
  emoji: string
  image_url: string
  link: string
  sort_order: number
  created_at: string
  updated_at: string
}

export interface HobbyPayload {
  title: string
  parent_id: number | null
  category: string
  description: string
  emoji: string
  image_url: string
  link: string
  sort_order: number
}

export interface ProfilePayload {
  name: string
  tagline: string
  bio: string
  avatar_url: string
  location: string
  email: string
  github_url: string
  resume_url: string
  quote: string
  quote_author: string
}

export interface NoteSummary {
  id: number
  title: string
  category: string
  summary: string
  tags: string[]
  attachment_url: string
  attachment_name: string
  sort_order: number
  is_published: boolean
  created_at: string
  updated_at: string
}

export interface Note extends NoteSummary {
  content: string
}

export interface NotePayload {
  title: string
  category: string
  summary: string
  content: string
  tags: string[]
  attachment_url: string
  attachment_name: string
  sort_order: number
  is_published: boolean
}
