<script setup lang="ts">
import { ref } from 'vue'
import { api } from '../api'

const props = withDefaults(
  defineProps<{
    modelValue: string
    label?: string
    hint?: string
  }>(),
  {
    label: '简历 PDF',
    hint: '支持 PDF 文件，最大 5MB；上传并保存后，简历页会显示在线预览与下载按钮',
  },
)

const emit = defineEmits<{ (e: 'update:modelValue', value: string): void }>()

const fileInput = ref<HTMLInputElement | null>(null)
const uploading = ref(false)
const error = ref('')

function pickFile() {
  fileInput.value?.click()
}

async function onFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  error.value = ''
  if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
    error.value = '请选择 PDF 文件'
    return
  }
  if (file.size > 5 * 1024 * 1024) {
    error.value = 'PDF 不能超过 5MB'
    return
  }
  uploading.value = true
  try {
    const result = await api.uploadFile(file)
    emit('update:modelValue', result.url)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '上传失败，请重试'
  } finally {
    uploading.value = false
  }
}

function removeFile() {
  emit('update:modelValue', '')
  error.value = ''
}
</script>

<template>
  <div class="resume-uploader">
    <span class="resume-label">{{ props.label }}</span>
    <div class="resume-box">
      <span class="file-badge" aria-hidden="true">PDF</span>
      <div class="file-info">
        <template v-if="props.modelValue">
          <strong>简历 PDF 已上传</strong>
          <a :href="props.modelValue" target="_blank" rel="noopener noreferrer">在线预览 ↗</a>
        </template>
        <template v-else>
          <strong>还没有上传简历 PDF</strong>
          <span>上传并保存后，简历页会出现在线预览与下载按钮</span>
        </template>
      </div>
      <div class="resume-controls">
        <button type="button" class="btn btn-ghost btn-sm" :disabled="uploading" @click="pickFile">
          {{ uploading ? '上传中…' : props.modelValue ? '更换 PDF' : '选择 PDF' }}
        </button>
        <button
          v-if="props.modelValue"
          type="button"
          class="btn btn-danger btn-sm"
          :disabled="uploading"
          @click="removeFile"
        >
          移除
        </button>
      </div>
    </div>
    <p v-if="props.hint" class="field-hint">{{ props.hint }}</p>
    <p v-if="error" class="resume-error">{{ error }}</p>
    <input
      ref="fileInput"
      type="file"
      accept="application/pdf,.pdf"
      class="sr-input"
      @change="onFileChange"
    />
  </div>
</template>

<style scoped>
.resume-uploader {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.resume-label {
  font-size: 13px;
  font-weight: 800;
  color: var(--purple-deep);
}

.resume-box {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  padding: 14px 16px;
  border: 1.5px dashed #d9c6ee;
  border-radius: 16px;
  background: #fbf6fd;
}

.file-badge {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 54px;
  border-radius: 12px;
  background: linear-gradient(145deg, #f08b9d, #8a6bc1);
  color: #fff;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.04em;
}

.file-info {
  flex: 1;
  min-width: 180px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.file-info strong {
  font-size: 14px;
  font-weight: 800;
}

.file-info span {
  font-size: 12.5px;
  color: var(--ink-soft);
}

.file-info a {
  font-size: 12.5px;
  font-weight: 800;
  color: var(--purple-deep);
}

.resume-controls {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.resume-error {
  margin: 0;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--danger);
}

.sr-input {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
</style>
