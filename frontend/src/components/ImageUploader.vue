<script setup lang="ts">
import { ref } from 'vue'
import { api } from '../api'

const props = withDefaults(
  defineProps<{
    modelValue: string
    label?: string
    hint?: string
  }>(),
  { label: '', hint: '支持 JPG / PNG / GIF / WebP，最大 5MB' },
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
  if (!file.type.startsWith('image/')) {
    error.value = '请选择图片文件'
    return
  }
  if (file.size > 5 * 1024 * 1024) {
    error.value = '图片不能超过 5MB'
    return
  }
  uploading.value = true
  try {
    const result = await api.uploadImage(file)
    emit('update:modelValue', result.url)
  } catch (e) {
    error.value = e instanceof Error ? e.message : '上传失败，请重试'
  } finally {
    uploading.value = false
  }
}

function removeImage() {
  emit('update:modelValue', '')
}
</script>

<template>
  <div class="uploader">
    <span v-if="props.label" class="uploader-label">{{ props.label }}</span>
    <div class="uploader-body">
      <div class="uploader-preview" :class="{ empty: !props.modelValue }">
        <img v-if="props.modelValue" :src="props.modelValue" alt="图片预览" />
        <span v-else aria-hidden="true">＋</span>
      </div>
      <div class="uploader-controls">
        <div class="uploader-buttons">
          <button type="button" class="btn btn-ghost btn-sm" :disabled="uploading" @click="pickFile">
            {{ uploading ? '上传中…' : props.modelValue ? '更换图片' : '选择图片' }}
          </button>
          <button v-if="props.modelValue" type="button" class="btn btn-danger btn-sm" :disabled="uploading" @click="removeImage">
            移除
          </button>
        </div>
        <p v-if="props.hint" class="field-hint">{{ props.hint }}</p>
        <p v-if="error" class="uploader-error">{{ error }}</p>
      </div>
    </div>
    <input
      ref="fileInput"
      type="file"
      accept="image/png,image/jpeg,image/gif,image/webp"
      class="sr-input"
      @change="onFileChange"
    />
  </div>
</template>

<style scoped>
.uploader {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.uploader-label {
  font-size: 13px;
  font-weight: 800;
  color: var(--purple-deep);
}

.uploader-body {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.uploader-preview {
  width: 108px;
  height: 84px;
  border-radius: 16px;
  overflow: hidden;
  border: 1.5px solid #eadff1;
  background: #fbf6fd;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

.uploader-preview.empty {
  border-style: dashed;
  color: var(--purple);
  font-size: 24px;
}

.uploader-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.uploader-controls {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
  flex: 1;
}

.uploader-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.uploader-error {
  font-size: 12.5px;
  color: var(--danger);
  font-weight: 700;
}

.sr-input {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
  pointer-events: none;
}
</style>
