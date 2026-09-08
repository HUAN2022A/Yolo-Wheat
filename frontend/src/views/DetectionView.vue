<template>
  <div class="detection-container">
    <!-- 顶部导航 -->
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;">
      <h2 style="margin:0;">小麦籽粒检测</h2>
      <nav style="display:flex;gap:.5rem;">
        <button 
          :class="['nav-btn', viewMode==='detect' ? 'active' : '']"
          @click="viewMode='detect'"
        >检测</button>
        <button 
          :class="['nav-btn', viewMode==='history' ? 'active' : '']"
          @click="openHistory()"
        >历史</button>
      </nav>
    </div>
    
    <!-- 图片上传区域（仅在检测视图显示） -->
    <div class="upload-section" v-if="viewMode==='detect'">
      <div class="upload-options">
        <div class="upload-card">
          <h3>上传图片</h3>
          <input
            type="file"
            id="file-upload"
            ref="fileInput"
            @change="handleFileUpload"
            accept="image/*"
            multiple
            class="file-input"
          />
          <label for="file-upload" class="upload-btn">
            选择本地图片
          </label>
          <p class="upload-hint">支持 JPG、PNG 等常见图片格式</p>
        </div>
        
        <div class="upload-card">
          <h3>从示例图片选择</h3>
          <div class="sample-images">
            <div 
              v-for="(image, index) in detectionStore.sampleImages" 
              :key="index"
              class="sample-image"
              @click="selectSampleImage(image)"
            >
              <!-- 使用img标签直接显示示例图片预览 -->
              <img 
                :src="`/photos/${image}`" 
                :alt="`Sample image ${image}`"
                class="sample-image-preview"
                :title="image"
              />
              <span class="image-name">photos/{{ image }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 已选图片展示（仅在检测视图显示） -->
    <div v-if="viewMode==='detect' && detectionStore.selectedImages.length > 0" class="selected-images-section">
      <h3>已选图片</h3>
      <div class="image-grid">
        <div v-for="(image, index) in detectionStore.selectedImages" :key="image.id" class="image-item">
          <div class="image-wrapper">
            <img :src="image.url" :alt="`Selected image ${index + 1}`" class="preview-image" />
            <button @click="removeImage(image.id)" class="remove-btn">×</button>
          </div>
          <p class="image-filename">{{ image.name }}</p>
        </div>
      </div>
    </div>

    <!-- 检测按钮、模型选择和参数调控（仅在检测视图显示） -->
    <div v-if="viewMode==='detect' && detectionStore.selectedImages.length > 0" class="action-section">
      <div class="model-selection">
        <label for="model-select">选择模型：</label>
        <select id="model-select" v-model="selectedModel" class="model-select">
          <option value="YoloNet">YoloNet</option>
          <option value="StarNet">StarNet</option>
          <option value="ShapeNwdNet">ShapeNwdNet</option>
        </select>
      </div>
      
      <!-- 检测参数调控 -->
      <div class="detection-params">
        <div class="param-item">
          <label for="confidence-threshold">置信度阈值：</label>
          <input 
            id="confidence-threshold"
            type="range"
            min="0.1"
            max="0.9"
            step="0.05"
            v-model="confidenceThreshold"
            class="param-slider"
          />
          <span class="param-value">{{ confidenceThreshold }}</span>
        </div>
        
        <div class="param-item">
          <label for="iou-threshold">IOU阈值：</label>
          <input 
            id="iou-threshold"
            type="range"
            min="0.1"
            max="0.9"
            step="0.05"
            v-model="iouThreshold"
            class="param-slider"
          />
          <span class="param-value">{{ iouThreshold }}</span>
        </div>

        <div class="param-item">
          <label for="img-size">输入尺寸(imgsz)：</label>
          <input 
            id="img-size"
            type="number"
            min="320"
            step="32"
            v-model.number="imgSize"
            class="param-slider"
            style="max-width: 140px; height: 32px;"
          />
          <span class="param-value">{{ imgSize }}</span>
        </div>
        
        <!-- 高级配置按钮 -->
        <div class="param-item">
          <button 
            @click="showAdvancedOptions = !showAdvancedOptions"
            class="advanced-btn"
          >
            {{ showAdvancedOptions ? '隐藏' : '显示' }}高级配置
          </button>
        </div>
      </div>
      
      <!-- 高级配置选项 -->
      <div v-if="showAdvancedOptions" class="advanced-options">
        <div class="advanced-item">
          <label><input type="checkbox" v-model="visualize"> 可视化特征图</label>
        </div>
        <div class="advanced-item">
          <label><input type="checkbox" v-model="agnosticNMS"> 类别无关NMS</label>
        </div>
        <div class="advanced-item">
          <label for="line-width">线宽：</label>
          <input 
            id="line-width"
            type="range"
            min="1"
            max="10"
            step="1"
            v-model="lineWidth"
            class="param-slider small-slider"
          />
          <span class="param-value">{{ lineWidth }}</span>
        </div>
        <div class="advanced-item">
          <label><input type="checkbox" v-model="showConf"> 显示置信度</label>
        </div>
        <div class="advanced-item">
          <label><input type="checkbox" v-model="showLabels"> 显示标签</label>
        </div>
        <div class="advanced-item">
          <label><input type="checkbox" v-model="saveTxt"> 保存TXT结果</label>
        </div>
        <div class="advanced-item">
          <label><input type="checkbox" v-model="saveCrop"> 保存裁剪图片</label>
        </div>
      </div>
      
      <button 
        @click="startDetection" 
        class="detect-btn"
        :disabled="detectionStore.isProcessing"
      >
        {{ detectionStore.isProcessing ? '检测中...' : '开始检测' }}
      </button>
    </div>

    <!-- 后端返回结果展示：处理后图片 + 参数 + 阶段特征图（仅在检测视图显示） -->
    <div v-if="viewMode==='detect' && backendResults.length > 0" class="results-section">
      <h3>检测结果</h3>
      <div v-for="(res, idx) in backendResults" :key="res.id || idx" class="result-item">
        <div class="result-header">
          <h4>结果 {{ idx + 1 }}</h4>
          <button class="download-btn" v-if="res.processedImageAbs" @click="download(res.processedImageAbs)">下载结果图</button>
        </div>
        <div class="data-grid">
          <div class="data-item">
            <span class="data-label">保存目录</span>
            <span class="data-value">{{ saveDir || '-' }}</span>
          </div>
          <div class="data-item">
            <span class="data-label">总籽粒数</span>
            <span class="data-value">{{ res.totalGrains ?? '-' }}</span>
          </div>
          <div class="data-item">
            <span class="data-label">平均面积</span>
            <span class="data-value">{{ res.avgSize ?? '-' }}</span>
          </div>
          <div class="data-item">
            <span class="data-label">模型</span>
            <span class="data-value">{{ res.model ?? selectedModel }}</span>
          </div>
        </div>

        <div class="result-images">
          <div class="image-container" v-if="res.processedImageAbs">
            <h5>渲染结果</h5>
            <img :src="res.processedImageAbs" class="result-image" alt="processed" />
          </div>

          <div v-if="res.stageImagesCount > 0" class="image-container">
            <h5 style="display:flex;justify-content:space-between;align-items:center;">
              <span>阶段特征图（{{ res.stageImagesCount }}）</span>
              <button class="download-btn" @click="toggleStages(idx)">{{ res.showStages ? '收起' : '展开' }}</button>
            </h5>
            <div v-if="res.showStages" class="grid" style="grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 12px;">
              <div v-for="(u, i) in res.stageImagesAbs" :key="i" class="thumb">
                <img :src="u" alt="stage" style="width:100%;height:140px;object-fit:cover;border-radius:6px;" />
              </div>
            </div>
          </div>
        </div>

        <div v-if="res.params" class="distribution-section" style="margin-top:16px;">
          <h6>检测参数</h6>
          <ul class="distribution-list">
            <li>conf: {{ res.params.conf ?? '-' }}</li>
            <li>iou: {{ res.params.iou ?? '-' }}</li>
            <li>imgsz: {{ res.params.imgsz ?? '-' }}</li>
            <li>visualize: {{ String(res.params.visualize) }}</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- 加载动画 -->
    <div v-if="detectionStore.isProcessing" class="loading-overlay">
      <div class="loading-spinner"></div>
      <p>正在进行小麦籽粒检测，请稍候...</p>
    </div>
  <!-- 历史视图：扫描项目目录下所有检测记录（results） -->
  <div v-if="viewMode==='history'" class="history-section">
    <div class="history-header">
      <h3>检测历史（全量）</h3>
      <button 
        class="toggle-history-btn" 
        @click="refreshAll()"
      >
        刷新
      </button>
    </div>
    <div class="history-content">
      <div v-if="isLoadingAll" class="loading-history">
        <div class="loading-spinner"></div>
        <p>正在扫描历史记录...</p>
      </div>
      <div v-else-if="allRecords.length === 0" class="no-history">暂无历史记录</div>
      <div v-else class="history-list">
        <div v-for="item in allRecords" :key="item.url" class="history-item">
          <div class="history-item-header">
            <span class="history-item-title">{{ item.file }}</span>
            <span class="history-item-time">{{ new Date(item.mtime * 1000).toLocaleString() }}</span>
          </div>
          <div class="history-item-summary">
            <div class="history-item-stats">
              <a :href="BACKEND + item.url" target="_blank">查看结果图</a>
              <p>大小: {{ (item.size/1024).toFixed(1) }} KB</p>
              <p>目录: {{ item.exp || '-' }}</p>
            </div>
          </div>
          <div v-if="item.stageImages && item.stageImages.length" class="result-images">
            <div class="image-container">
              <h5>阶段特征图（{{ item.stageImages.length }}）</h5>
              <div class="grid" style="grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 12px;">
                <div v-for="(u,i) in item.stageImages" :key="i" class="thumb">
                  <img :src="BACKEND + u" style="width:100%;height:140px;object-fit:cover;border-radius:6px;"/>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  </div>

</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useDetectionStore, fileToImageInfo, createSampleImageInfo } from '../store/detection';
import { detectImages, getDetectionHistory, clearDetectionHistory } from '../services/api.service';

// 使用检测store
const detectionStore = useDetectionStore();
// 后端地址（前端运行在 http://localhost:3000 时，后端为 http://localhost:5000）
const BACKEND = 'http://localhost:5000';
// 视图模式：detect / history
const viewMode = ref<'detect' | 'history'>('detect');
// 当前会话的后端结果
const backendResults = ref<any[]>([]);
const saveDir = ref<string>('');

// 文件输入引用
const fileInput = ref<HTMLInputElement | null>(null);

// 选择的模型
const selectedModel = ref<string>('YoloNet');

// 检测参数
const confidenceThreshold = ref<number>(0.25);
const iouThreshold = ref<number>(0.45);
const imgSize = ref<number>(640);

// 高级配置参数
const showAdvancedOptions = ref<boolean>(false);
const visualize = ref<boolean>(true);
const agnosticNMS = ref<boolean>(false);
const lineWidth = ref<number>(2);
const showConf = ref<boolean>(true);
const showLabels = ref<boolean>(true);
const saveTxt = ref<boolean>(false);
const saveCrop = ref<boolean>(false);

// 历史记录相关状态
const historyRecords = ref<any[]>([]);
const showHistory = ref(false);
const isLoadingHistory = ref(false);
// 全量扫描记录
const allRecords = ref<any[]>([]);
const isLoadingAll = ref(false);

// 获取检测历史
async function fetchHistory() {
  isLoadingHistory.value = true;
  try {
    const history = await detectionStore.getDetectionHistory();
    historyRecords.value = history || [];
  } catch (error) {
    console.error('获取检测历史失败:', error);
    alert('获取检测历史失败，请稍后再试');
  } finally {
    isLoadingHistory.value = false;
  }
}

async function refreshAll() {
  isLoadingAll.value = true;
  try {
    const res = await fetch(`${BACKEND}/api/scan_results`);
    const data = await res.json();
    if (data && data.status === 'success' && data.data && Array.isArray(data.data.items)) {
      allRecords.value = data.data.items;
    } else {
      allRecords.value = [];
    }
  } catch (e) {
    console.error('扫描历史失败', e);
    allRecords.value = [];
  } finally {
    isLoadingAll.value = false;
  }
}

function openHistory(){
  viewMode.value = 'history';
  refreshAll();
}

// 清空检测历史
async function resetHistory() {
  if (confirm('确定要清空所有检测历史记录吗？此操作无法撤销。')) {
    try {
      await detectionStore.clearDetectionHistory();
      historyRecords.value = [];
      alert('检测历史已清空');
    } catch (error) {
      console.error('清空检测历史失败:', error);
      alert('清空检测历史失败，请稍后再试');
    }
  }
}

// 查看历史记录详情
function viewHistoryDetails(record: any) {
  alert(`查看 ${record.filename} 的检测详情\n\n时间: ${new Date(record.timestamp).toLocaleString()}\n总籽粒数: ${record.summary.totalGrains}\n平均大小: ${record.summary.avgSize}px\n\n模型: ${record.model}`);
  // 实际应用中应该跳转到详情页面或在当前页面显示更多信息
}

// 组件挂载时初始化
onMounted(() => {
  // 可以在这里初始化一些数据
});

// 处理文件上传
function handleFileUpload(event: Event) {
  const input = event.target as HTMLInputElement;
  if (input.files) {
    const files = Array.from(input.files);
    console.log('[前端] 选择文件', files.map(f => ({ name: f.name, size: f.size })));
    const images = files.map(file => fileToImageInfo(file));
    detectionStore.addImages(images);
  }
}

// 选择示例图片
function selectSampleImage(imageName: string) {
  const imageInfo = createSampleImageInfo(imageName);
  detectionStore.addImage(imageInfo);
}

// 移除图片
function removeImage(imageId: string) {
  detectionStore.removeImage(imageId);
}

// 开始检测
async function startDetection() {
  detectionStore.setProcessingState(true);
  detectionStore.clearDetectionResults();

  try {
    // 构建需要上传的文件列表：
    // - 本地上传的图片直接使用 File
    // - 示例图片先通过URL拉取为Blob再封装为File
    const files: File[] = [];
    const filesImages: any[] = [];
    for (const img of detectionStore.selectedImages) {
      if (img.file) {
        files.push(img.file);
        filesImages.push(img);
      } else if (img.url) {
        try {
          console.log('[前端] 拉取示例图片为文件', img.url);
          const resp = await fetch(img.url, { cache: 'no-cache' });
          if (!resp.ok) throw new Error(`获取示例图片失败: ${resp.status}`);
          const blob = await resp.blob();
          const fileName = img.name || `sample_${Date.now()}.jpg`;
          const file = new File([blob], fileName, { type: blob.type || 'image/jpeg' });
          files.push(file);
          filesImages.push({ ...img, file });
        } catch (e) {
          console.error('示例图片转换失败:', e);
          alert('示例图片读取失败，请重试或改用本地上传');
        }
      }
    }

    if (files.length > 0) {
      // 调用后端API，所有数据必须来源于后端
        try {
          // 构建高级选项
        const advancedOptions: Record<string, any> = {};
        // 始终传入关键对齐参数
        if (imgSize.value) advancedOptions['imgsz'] = imgSize.value;
        advancedOptions['visualize'] = visualize.value;
        
        // 如果显示高级选项，则添加高级参数
        if (showAdvancedOptions.value) {
          advancedOptions.agnostic_nms = agnosticNMS.value;
          advancedOptions.line_width = lineWidth.value;
          advancedOptions.show_conf = showConf.value;
          advancedOptions.show_labels = showLabels.value;
          advancedOptions.save_txt = saveTxt.value;
          advancedOptions.save_crop = saveCrop.value;
        }
        
        console.log('[前端] 即将发起检测请求 /api/detect', { model: selectedModel.value, confidence: confidenceThreshold.value, iou: iouThreshold.value, advancedOptions });
        const results = await detectImages(
          files,
          selectedModel.value,
          confidenceThreshold.value > 0 ? confidenceThreshold.value : null,
          iouThreshold.value > 0 ? iouThreshold.value : null,
          advancedOptions
        );
        console.log('[前端] 检测响应结果', results);
        if (!results || !results.results || results.results.length === 0) {
          throw new Error('后端未返回检测结果');
        }
        // 绑定后端返回，用于页面展示（处理相对URL为绝对URL）
        saveDir.value = results.save_dir || '';
        backendResults.value = (results.results || []).map((r: any) => ({
          ...r,
          processedImageAbs: r.processedImage ? `${BACKEND}${r.processedImage}` : '',
          stageImagesAbs: Array.isArray(r.stageImages) ? r.stageImages.map((u: string) => `${BACKEND}${u}`) : [],
          stageImagesCount: Array.isArray(r.stageImages) ? r.stageImages.length : 0,
          showStages: false
        }));
      } catch (error) {
        console.error('检测失败:', error);
        alert(`检测失败: ${error instanceof Error ? error.message : '未知错误'}`);
      }
    } else {
        alert('请选择要检测的图片');
    }
  } catch (error) {
    console.error('检测过程中出错:', error);
    // 在实际应用中，这里应该显示错误信息给用户
  } finally {
    detectionStore.setProcessingState(false);
  }
}

// 按要求移除：本地模拟处理、下载与随机框绘制

// 下载工具
function download(url: string) {
  const a = document.createElement('a');
  a.href = url;
  a.download = '';
  a.click();
}

function toggleStages(idx: number){
  const r = backendResults.value[idx];
  if (!r) return;
  r.showStages = !r.showStages;
}
</script>

<style scoped>
.detection-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.detection-container h2 {
  text-align: center;
  font-size: 2.2rem;
  margin-bottom: 2rem;
  color: #333;
}

/* 上传区域 */
.upload-section {
  margin-bottom: 3rem;
}

.upload-options {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.upload-card {
  background-color: white;
  border-radius: 10px;
  padding: 2rem;
  box-shadow: 0 2px 15px rgba(0, 0, 0, 0.05);
}

.upload-card h3 {
  font-size: 1.4rem;
  margin-bottom: 1.5rem;
  color: #1a5fb4;
}

.file-input {
  display: none;
}

.upload-btn {
  display: inline-block;
  background-color: #1a5fb4;
  color: white;
  padding: 0.8rem 1.5rem;
  border-radius: 5px;
  cursor: pointer;
  transition: background-color 0.3s ease;
  font-weight: 500;
}

.upload-btn:hover {
  background-color: #145388;
}

.upload-hint {
  margin-top: 1rem;
  color: #666;
  font-size: 0.9rem;
}

/* 示例图片 */
.sample-images {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.8rem;
}

.sample-image {
  background-color: #f8f9fa;
  border: 2px dashed #ddd;
  border-radius: 5px;
  padding: 1rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  min-height: 180px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.sample-image:hover {
  background-color: #e9ecef;
  border-color: #1a5fb4;
  transform: translateY(-2px);
}

.sample-image-preview {
  width: 100%;
  height: 100%;
  max-height: 120px;
  object-fit: cover;
  border-radius: 5px;
  margin-bottom: 0.5rem;
}

/* 为了兼容旧代码保留此样式，但不再使用 */
.image-placeholder {
  font-size: 1.5rem;
  font-weight: bold;
  color: #1a5fb4;
  margin-bottom: 0.5rem;
}

.image-name {
  font-size: 0.8rem;
  color: #666;
}

/* 已选图片 */
.selected-images-section {
  margin-bottom: 2rem;
}

.selected-images-section h3 {
  font-size: 1.4rem;
  margin-bottom: 1.5rem;
  color: #333;
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 1rem;
}

.image-item {
  background-color: white;
  border-radius: 8px;
  padding: 1rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.image-wrapper {
  position: relative;
  width: 100%;
  padding-top: 100%;
  overflow: hidden;
  border-radius: 5px;
  margin-bottom: 0.5rem;
}

.preview-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.remove-btn {
  position: absolute;
  top: 5px;
  right: 5px;
  background-color: rgba(255, 0, 0, 0.7);
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  cursor: pointer;
  font-size: 16px;
  line-height: 1;
  transition: background-color 0.3s ease;
}

.remove-btn:hover {
  background-color: rgba(255, 0, 0, 0.9);
}

.image-filename {
  font-size: 0.8rem;
  color: #666;
  text-align: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 操作区域 */
.action-section {
  text-align: center;
  margin-bottom: 3rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}

.model-selection {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  font-size: 1rem;
  color: #333;
}

.model-select {
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  border-radius: 5px;
  font-size: 1rem;
  background-color: white;
  cursor: pointer;
  transition: border-color 0.3s ease;
}

.model-select:hover {
  border-color: #1a5fb4;
}

/* 检测参数调控 */
.detection-params {
  width: 100%;
  max-width: 500px;
  background-color: white;
  border-radius: 10px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.advanced-btn {
  background-color: #6c757d;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s;
}

.advanced-btn:hover {
  background-color: #545b62;
}

.advanced-options {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
  padding: 1rem;
  background-color: #f8f9fa;
  border-radius: 4px;
  border: 1px solid #dee2e6;
}

.advanced-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.small-slider {
  width: 80px;
}

.param-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.param-item:last-child {
  margin-bottom: 0;
}

.param-item label {
  min-width: 100px;
  text-align: right;
  color: #666;
  font-size: 0.95rem;
}

.param-slider {
  flex: 1;
  height: 6px;
  background: #ddd;
  border-radius: 3px;
  outline: none;
  -webkit-appearance: none;
}

.param-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  background: #1a5fb4;
  border-radius: 50%;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.param-slider::-webkit-slider-thumb:hover {
  background: #145388;
}

.param-slider::-moz-range-thumb {
  width: 20px;
  height: 20px;
  background: #1a5fb4;
  border-radius: 50%;
  cursor: pointer;
  border: none;
  transition: background-color 0.3s ease;
}

.param-slider::-moz-range-thumb:hover {
  background: #145388;
}

.param-value {
  min-width: 40px;
  text-align: left;
  font-weight: 600;
  color: #1a5fb4;
  font-size: 0.95rem;
}

.detect-btn {
  background-color: #28a745;
  color: white;
  padding: 1rem 3rem;
  border: none;
  border-radius: 50px;
  font-size: 1.2rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.detect-btn:hover:not(:disabled) {
  background-color: #218838;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.detect-btn:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
  transform: none;
}

/* 结果区域 */
.results-section {
  margin-top: 3rem;
}

.results-section h3 {
  font-size: 1.4rem;
  margin-bottom: 1.5rem;
  color: #333;
}

.result-item {
  background-color: white;
  border-radius: 10px;
  padding: 2rem;
  margin-bottom: 2rem;
  box-shadow: 0 2px 15px rgba(0, 0, 0, 0.05);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e0e0e0;
}

.result-header h4 {
  font-size: 1.2rem;
  color: #333;
}

.download-btn {
  background-color: #1a5fb4;
  color: white;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s ease;
}

.download-btn:hover {
  background-color: #145388;
}

.result-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.result-images {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.image-container {
  text-align: center;
}

.image-container h5 {
  font-size: 1rem;
  margin-bottom: 1rem;
  color: #666;
}

.result-image {
  max-width: 100%;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

/* 检测结果图片容器 */
.detection-image-container {
  position: relative;
  display: inline-block;
}

/* 检测框覆盖层 */
.detection-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

/* 检测框样式 */
.detection-box {
  position: absolute;
  border: 2px solid #28a745;
  background-color: rgba(40, 167, 69, 0.2);
  box-sizing: border-box;
  transition: all 0.3s ease;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.detection-box:not(.full-grain) {
  border-color: #dc3545;
  background-color: rgba(220, 53, 69, 0.2);
}

/* 检测标签 */
.detection-label {
  position: absolute;
  top: -20px;
  left: 0;
  background-color: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 2px 8px;
  font-size: 11px;
  border-radius: 4px;
  white-space: nowrap;
  font-weight: 500;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}


.data-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.data-item {
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
}

.data-label {
  display: block;
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 0.5rem;
}

.data-value {
  display: block;
  font-size: 1.5rem;
  font-weight: bold;
  color: #1a5fb4;
}

/* 缺陷分析 */
.defects-section {
  background-color: #fff3cd;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #ffc107;
}

.defects-section h6 {
  font-size: 1rem;
  margin-bottom: 0.8rem;
  color: #856404;
}

.defects-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.defects-list li {
  padding: 0.3rem 0;
  color: #856404;
}

/* 加载动画 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f3f3f3;
  border-top: 5px solid #1a5fb4;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-overlay p {
  font-size: 1.1rem;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .detection-container {
    padding: 1rem;
  }
  
  .detection-container h2 {
    font-size: 1.8rem;
  }
  
  .sample-images {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .result-header {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
  
  .result-images {
    grid-template-columns: 1fr;
  }
  
  .param-item {
    flex-direction: column;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
  }
  
  .param-item label {
    min-width: auto;
    text-align: center;
  }
}

/* 分布区域样式 */
.distribution-section {
  background-color: #f8f9fa;
  border-radius: 8px;
  padding: 1rem;
  margin-top: 1rem;
}

.distribution-section h6 {
  margin-top: 0;
  margin-bottom: 0.75rem;
  color: #333;
  font-size: 1.1rem;
}

.distribution-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.distribution-list li {
  margin-bottom: 0.5rem;
  padding: 0.5rem;
  background-color: #fff;
  border-radius: 4px;
  border-left: 3px solid #6c757d;
}

.distribution-list li.high-quality {
  border-left-color: #28a745;
  color: #28a745;
}

.distribution-list li.medium-quality {
  border-left-color: #ffc107;
  color: #856404;
}

.distribution-list li.low-quality {
  border-left-color: #dc3545;
  color: #721c24;
}

/* 历史记录相关样式 */
.history-section {
  margin-top: 2rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  padding: 1.5rem;
}

.history-section h3 {
  margin-top: 0;
  margin-bottom: 1rem;
  color: #333;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.toggle-history-btn {
  padding: 0.5rem 1rem;
  background-color: #6c757d;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.toggle-history-btn:hover {
  background-color: #545b62;
}

.history-content {
  margin-top: 1rem;
}

.history-controls {
  display: flex;
  justify-content: space-between;
  margin-bottom: 1.5rem;
}

.refresh-history-btn {
  padding: 0.5rem 1rem;
  background-color: #17a2b8;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.refresh-history-btn:hover:not(:disabled) {
  background-color: #138496;
}

.refresh-history-btn:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
}

.clear-history-btn {
  padding: 0.5rem 1rem;
  background-color: #dc3545;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.clear-history-btn:hover:not(:disabled) {
  background-color: #c82333;
}

.clear-history-btn:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
}

.loading-history {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}

.no-history {
  text-align: center;
  padding: 2rem;
  color: #6c757d;
}

.history-list {
  max-height: 400px;
  overflow-y: auto;
}

.history-item {
  background-color: #fff;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1rem;
  transition: all 0.3s ease;
}

.history-item:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.history-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.history-item-title {
  font-weight: 600;
  color: #333;
}

.history-item-time {
  color: #6c757d;
  font-size: 0.875rem;
}

.history-item-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.history-item-stats {
  flex: 1;
  min-width: 200px;
}

.history-item-actions {
  display: flex;
  gap: 0.5rem;
}

.history-item-actions button {
  padding: 0.25rem 0.75rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.875rem;
}

.view-history-btn {
  background-color: #007bff;
  color: white;
}

.view-history-btn:hover {
  background-color: #0056b3;
}

/* 移除重复的clear-history-btn样式定义 */
</style>