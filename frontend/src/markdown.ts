import DOMPurify from 'dompurify'
import hljs from 'highlight.js/lib/common'
import { marked } from 'marked'
import 'highlight.js/styles/github.css'

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function renderCodeBlock(token: { text: string; lang?: string }): string {
  const language = (token.lang || '').trim().split(/\s+/)[0]
  // 只对 highlight.js 认识的代码语言做高亮，其它语言按纯文本转义输出，避免报错
  const highlighted =
    language && hljs.getLanguage(language)
      ? `<code class="hljs language-${escapeHtml(language)}">${hljs.highlight(token.text, { language }).value}</code>`
      : `<code class="hljs">${escapeHtml(token.text)}</code>`
  const badge = language ? `<span class="code-lang">${escapeHtml(language)}</span>` : ''
  return `<div class="code-block">${badge}<pre>${highlighted}</pre></div>`
}

marked.use({
  gfm: true,
  // 中文笔记里很多内容依赖单换行排版，开启后单换行也会渲染成 <br>
  breaks: true,
  renderer: {
    code(token) {
      return renderCodeBlock(token)
    },
  },
})

// 给外部链接统一加上新窗口打开，并避免 window.opener 泄漏
DOMPurify.addHook('afterSanitizeAttributes', (node) => {
  if (node.tagName === 'A') {
    const href = node.getAttribute('href') || ''
    if (/^https?:\/\//i.test(href)) {
      node.setAttribute('target', '_blank')
      node.setAttribute('rel', 'noopener noreferrer')
    }
  }
})

/**
 * 把笔记里的 Markdown 原文转成可安全插入页面的 HTML。
 * marked 负责语法解析，DOMPurify 负责过滤脚本等危险标签，防止 XSS。
 */
export function renderMarkdown(source: string): string {
  const raw = marked.parse(source || '', { async: false }) as string
  return DOMPurify.sanitize(raw, {
    ADD_ATTR: ['target'],
  })
}
