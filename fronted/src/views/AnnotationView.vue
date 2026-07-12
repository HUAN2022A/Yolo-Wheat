<template>
  <div class="annotation-page">
    <header class="page-header">
      <div>
        <h2>SAM 辅助实例标注</h2>
        <p>YOLO 自动定位籽粒，SAM 生成实例轮廓，结果可复查和导出。</p>
      </div>
      <div class="export-actions">
        <button :disabled="!activeInstances.length" @click="exportJson">导出 JSON</button>
        <button :disabled="!activeInstances.length" @click="exportYolo">导出 YOLO</button>
        <button :disabled="!result?.taskId" @click="downloadSaved('json')">下载已保存 JSON</button>
        <button :disabled="!result?.taskId" @click="downloadSaved('yolo')">下载已保存 YOLO</button>
      </div>
    </header>

    <div class="workspace">
      <aside class="controls">
        <label class="upload-zone">
          <span>{{ selectedFile ? selectedFile.name : '选择一张籽粒图片' }}</span>
          <input type="file" accept="image/png,image/jpeg,image/bmp" @change="selectImage">
        </label>

        <label>检测模型
          <select v-model="model">
            <option>YoloNet</option>
            <option>StarNet</option>
            <option>ShapeNwdNet</option>
          </select>
        </label>
        <label>置信度 {{ confidence.toFixed(2) }}
          <input v-model.number="confidence" type="range" min="0.05" max="0.9" step="0.05">
        </label>
        <label>IoU {{ iou.toFixed(2) }}
          <input v-model.number="iou" type="range" min="0.1" max="0.9" step="0.05">
        </label>
        <button class="primary" :disabled="!selectedFile || loading" @click="runSegmentation">
          {{ loading ? '正在生成轮廓...' : '生成实例标注' }}
        </button>
        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>

        <div v-if="result" class="summary">
          <strong>{{ activeInstances.length }} / {{ result.instances.length }}</strong>
          <span> 个实例已启用</span>
          <small v-if="result.taskId">任务 {{ result.taskId.slice(0, 8) }}</small>
        </div>

        <section class="history-panel">
          <div class="history-header">
            <h3>标注历史</h3>
            <button :disabled="historyLoading" @click="loadHistory">刷新</button>
          </div>
          <div v-if="history.length" class="history-list">
            <button
              v-for="item in history"
              :key="item.taskId"
              class="history-item"
              :class="{ active: item.taskId === result?.taskId }"
              @click="loadTask(item.taskId)"
            >
              <strong>{{ item.filename }}</strong>
              <span>{{ item.instanceCount }} 个实例 · {{ item.detector }}</span>
              <small>{{ formatTime(item.createdAt) }}</small>
            </button>
          </div>
          <p v-else class="muted">暂无已保存标注</p>
        </section>
      </aside>

      <section class="canvas-panel">
        <div v-if="displayImageUrl && result" class="image-stage">
          <img :src="displayImageUrl" alt="待标注图片">
          <svg :viewBox="`0 0 ${result.width} ${result.height}`" aria-label="实例分割轮廓">
            <polygon
              v-for="(instance, index) in result.instances"
              :key="instance.id"
              :points="polygonPoints(instance.polygon)"
              :class="{ disabled: !instance.enabled }"
              :style="{ '--instance-color': colors[index % colors.length] }"
              @click="instance.enabled = !instance.enabled"
            />
          </svg>
        </div>
        <div v-else class="empty-state">选择图片并生成标注后，可在此检查实例轮廓。</div>
      </section>

      <aside class="instance-list">
        <div class="list-header">
          <h3>实例</h3>
          <button v-if="result" @click="toggleAll">{{ activeInstances.length ? '全部关闭' : '全部启用' }}</button>
        </div>
        <div v-if="result" class="instances">
          <label v-for="(instance, index) in result.instances" :key="instance.id" class="instance-row">
            <input v-model="instance.enabled" type="checkbox">
            <span class="swatch" :style="{ backgroundColor: colors[index % colors.length] }"></span>
            <input v-model="instance.className" class="class-name" aria-label="类别名称">
            <span>{{ Math.round(instance.confidence * 100) }}%</span>
          </label>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import {
  getAnnotationDownloadUrl,
  getAnnotationHistory,
  getAnnotationTask,
  segmentForAnnotation,
  type AnnotationHistoryItem,
  type AnnotationInstance,
  type AnnotationResult
} from '../services/api.service';

const selectedFile = ref<File | null>(null);
const imageUrl = ref('');
const result = ref<AnnotationResult | null>(null);
const history = ref<AnnotationHistoryItem[]>([]);
const model = ref('YoloNet');
const confidence = ref(0.25);
const iou = ref(0.45);
const loading = ref(false);
const historyLoading = ref(false);
const errorMessage = ref('');
const colors = ['#16a085', '#2980b9', '#d4ac0d', '#c0392b', '#8e44ad', '#2c3e50'];
const activeInstances = computed(() => result.value?.instances.filter(instance => instance.enabled) ?? []);
const displayImageUrl = computed(() => imageUrl.value || result.value?.previewImage || '');

onMounted(loadHistory);

function selectImage(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0];
  if (!file) return;
  clearImageUrl();
  selectedFile.value = file;
  imageUrl.value = URL.createObjectURL(file);
  result.value = null;
  errorMessage.value = '';
}

async function runSegmentation() {
  if (!selectedFile.value) return;
  loading.value = true;
  errorMessage.value = '';
  try {
    const annotation = await segmentForAnnotation(
      selectedFile.value,
      model.value,
      confidence.value,
      iou.value
    );
    result.value = withEnabledInstances(annotation);
    await loadHistory();
    if (!annotation.instances.length) errorMessage.value = '当前参数下未检测到籽粒，请降低置信度后重试。';
  } catch (error: any) {
    errorMessage.value = error?.response?.data?.message || '实例分割失败，请检查后端与 SAM 权重。';
  } finally {
    loading.value = false;
  }
}

async function loadHistory() {
  historyLoading.value = true;
  try {
    history.value = await getAnnotationHistory();
  } catch (error: any) {
    errorMessage.value = error?.response?.data?.message || '获取标注历史失败。';
  } finally {
    historyLoading.value = false;
  }
}

async function loadTask(taskId: string) {
  loading.value = true;
  errorMessage.value = '';
  try {
    clearImageUrl();
    selectedFile.value = null;
    result.value = withEnabledInstances(await getAnnotationTask(taskId));
  } catch (error: any) {
    errorMessage.value = error?.response?.data?.message || '加载标注任务失败。';
  } finally {
    loading.value = false;
  }
}

function withEnabledInstances(annotation: AnnotationResult): AnnotationResult {
  return {
    ...annotation,
    instances: annotation.instances.map(instance => ({ ...instance, enabled: instance.enabled ?? true }))
  };
}

function polygonPoints(polygon: number[][]) {
  return polygon.map(point => point.join(',')).join(' ');
}

function toggleAll() {
  if (!result.value) return;
  const enabled = activeInstances.value.length === 0;
  result.value.instances.forEach(instance => { instance.enabled = enabled; });
}

function exportJson() {
  if (!result.value) return;
  download(
    `${baseName(result.value.filename)}.annotations.json`,
    JSON.stringify({ ...result.value, instances: exportableInstances() }, null, 2),
    'application/json'
  );
}

function exportYolo() {
  if (!result.value) return;
  const lines = exportableInstances().map(instance => {
    const coordinates = instance.normalizedPolygon.flat().map(value => value.toFixed(6));
    return [instance.classId, ...coordinates].join(' ');
  });
  download(`${baseName(result.value.filename)}.txt`, lines.join('\n'), 'text/plain');
}

function downloadSaved(format: 'json' | 'yolo') {
  if (!result.value?.taskId) return;
  window.open(getAnnotationDownloadUrl(result.value.taskId, format), '_blank');
}

function exportableInstances(): AnnotationInstance[] {
  return activeInstances.value.map(instance => ({ ...instance, enabled: undefined }));
}

function baseName(filename: string) {
  return filename.replace(/\.[^.]+$/, '');
}

function formatTime(value: string) {
  if (!value) return '';
  return new Date(value).toLocaleString();
}

function download(filename: string, content: string, type: string) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function clearImageUrl() {
  if (imageUrl.value) URL.revokeObjectURL(imageUrl.value);
  imageUrl.value = '';
}

onBeforeUnmount(clearImageUrl);
</script>

<style scoped>
.annotation-page { max-width: 1440px; margin: 0 auto; padding: 24px; }
.page-header { display: flex; justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 18px; }
.page-header h2 { margin-bottom: 4px; font-size: 28px; }
.page-header p { margin: 0; color: #666; }
.export-actions { display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-end; }
button { padding: 9px 14px; border: 1px solid #cbd5df; border-radius: 6px; background: #fff; color: #24415c; cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: .45; }
.primary { width: 100%; border-color: #176b4d; background: #176b4d; color: #fff; }
.workspace { display: grid; grid-template-columns: 280px minmax(0, 1fr) 290px; min-height: 620px; border: 1px solid #d9e0e6; background: #fff; }
.controls, .instance-list { padding: 18px; background: #f7f9fa; }
.controls { border-right: 1px solid #d9e0e6; }
.instance-list { border-left: 1px solid #d9e0e6; }
.controls label { display: grid; gap: 6px; margin-bottom: 16px; color: #425466; font-size: 14px; }
.upload-zone { min-height: 100px; place-items: center; padding: 12px; border: 1px dashed #7992a8; background: #fff; text-align: center; cursor: pointer; }
.upload-zone input { display: none; }
.summary { display: grid; gap: 3px; margin-top: 18px; padding-top: 14px; border-top: 1px solid #d9e0e6; }
.summary small, .muted { color: #6b7785; }
.error { margin-top: 12px; color: #b42318; font-size: 14px; }
.history-panel { margin-top: 20px; padding-top: 16px; border-top: 1px solid #d9e0e6; }
.history-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.history-header h3 { margin: 0; font-size: 17px; }
.history-header button { padding: 5px 8px; font-size: 13px; }
.history-list { display: grid; gap: 8px; max-height: 280px; overflow-y: auto; }
.history-item { display: grid; gap: 3px; width: 100%; padding: 9px; text-align: left; background: #fff; }
.history-item.active { border-color: #176b4d; box-shadow: inset 3px 0 0 #176b4d; }
.history-item strong, .history-item span, .history-item small { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.history-item span, .history-item small { color: #6b7785; font-size: 12px; }
.canvas-panel { display: grid; place-items: center; min-width: 0; padding: 20px; overflow: auto; background: #eef1f3; }
.image-stage { position: relative; display: inline-block; line-height: 0; max-width: 100%; }
.image-stage img { max-height: 70vh; max-width: 100%; }
.image-stage svg { position: absolute; inset: 0; width: 100%; height: 100%; }
polygon { fill: color-mix(in srgb, var(--instance-color) 38%, transparent); stroke: var(--instance-color); stroke-width: 2; vector-effect: non-scaling-stroke; cursor: pointer; }
polygon.disabled { fill: transparent; stroke: #fff; stroke-dasharray: 5 4; opacity: .45; }
.empty-state { color: #6b7785; text-align: center; }
.list-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.list-header h3 { margin: 0; font-size: 18px; }
.list-header button { padding: 5px 8px; font-size: 13px; }
.instances { max-height: 550px; overflow-y: auto; }
.instance-row { display: grid; grid-template-columns: 18px 12px minmax(0, 1fr) 40px; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid #dfe5ea; font-size: 13px; }
.swatch { width: 10px; height: 10px; }
.class-name { min-width: 0; padding: 5px 6px; background: #fff; }
@media (max-width: 980px) {
  .workspace { grid-template-columns: 240px minmax(0, 1fr); }
  .instance-list { grid-column: 1 / -1; border-top: 1px solid #d9e0e6; border-left: 0; }
}
@media (max-width: 680px) {
  .annotation-page { padding: 12px; }
  .page-header { align-items: flex-start; flex-direction: column; }
  .export-actions { justify-content: flex-start; }
  .workspace { display: block; }
  .controls, .instance-list { border: 0; }
  .canvas-panel { min-height: 360px; }
}
</style>
