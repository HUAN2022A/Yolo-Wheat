import axios from 'axios';
import type { AxiosInstance, AxiosError, AxiosResponse, InternalAxiosRequestConfig } from 'axios';

// 创建axios实例
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 60000, // 60秒超时
  headers: {
    'Content-Type': 'application/json'
  }
});

// 请求拦截器
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig<any>) => {
    // 可以在这里添加认证token等
    // const token = localStorage.getItem('token');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response.data;
  },
  (error: AxiosError) => {
    // 统一错误处理
    const errorMessage = getErrorMessage(error);
    console.error('API请求错误:', errorMessage);
    
    // 可以在这里添加全局错误通知
    // showNotification(errorMessage, 'error');
    
    return Promise.reject(error);
  }
);

/**
 * 获取错误信息
 * @param error axios错误对象
 * @returns 格式化的错误信息
 */
function getErrorMessage(error: AxiosError): string {
  if (error.response) {
    // 服务器返回了错误状态码
    const responseData = error.response.data as any;
    if (responseData && typeof responseData === 'object') {
      if (responseData.message) {
        return responseData.message;
      }
      if (responseData.error) {
        return responseData.error;
      }
    }
    return `请求失败: ${error.response.status} ${error.response.statusText}`;
  } else if (error.request) {
    // 请求已发送但没有收到响应
    return '网络错误，请检查您的网络连接';
  } else {
    // 请求配置出错
    return error.message || '请求失败';
  }
}

/**
 * 上传图片进行检测
 * @param files 要检测的图片文件列表
 * @param model 选择的模型名称
 * @param confidence 置信度阈值
 * @param iou IOU阈值
 * @returns Promise<检测结果>
 */
/**
 * 上传图片进行检测
 * @param files 要检测的图片文件列表
 * @param model 选择的模型名称
 * @param confidence 置信度阈值
 * @param iou IOU阈值
 * @param advancedOptions 高级检测选项
 * @returns Promise<检测结果>
 */
export async function detectImages(
  files: File[], 
  model: string = 'YoloNet',
  confidence: number | null = null,
  iou: number | null = null,
  advancedOptions: Record<string, any> = {}
): Promise<any> {
  const formData = new FormData();
  files.forEach(file => formData.append('images', file));
  
  // 构建查询参数
  const params: Record<string, any> = {
    model,
    visualize: true // 默认可视化
  };
  
  // 添加置信度和IOU阈值（如果提供）
  if (confidence !== null) {
    params.confidence = confidence;
  }
  if (iou !== null) {
    params.iou = iou;
  }
  
  // 添加高级选项（支持 imgsz 与 model_path 等）
  Object.assign(params, advancedOptions);
  
  console.log('[前端检测请求] 参数:', params);
  
  return apiClient.post('/detect', formData, {
    params,
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 300000 // 5分钟超时
  });
}

/**
 * 获取示例图片列表
 * @returns Promise<示例图片列表>
 */
export async function getSampleImages(): Promise<string[]> {
  return apiClient.get('/sample-images');
}

/**
 * 下载检测结果
 * @param resultId 结果ID
 * @returns Promise<文件下载URL>
 */
export async function downloadDetectionResult(resultId: string): Promise<string> {
  // 使用axios原始方法以确保正确处理blob响应
  return axios.get(`/api/results/${resultId}/download`, {
    baseURL: import.meta.env.VITE_API_BASE_URL || '',
    responseType: 'blob'
  }).then(response => {
    // 创建下载URL
    const blob = response.data as Blob;
    const url = window.URL.createObjectURL(blob);
    return url;
  });
}

/**
 * 获取历史检测结果
 * @returns Promise<历史结果列表>
 */
export async function getDetectionHistory(): Promise<any> {
  return apiClient.get('/get_history');
}

/**
 * 获取后端返回的检测结果图片（透传URL）
 * 仅供需要单张拉取时使用，正常流程直接用processedImage即可
 */
export function getProcessedImageUrl(absPathOrApiPath: string): string {
  const base = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  return absPathOrApiPath.startsWith('http') ? absPathOrApiPath : `${base}${absPathOrApiPath}`;
}

/**
 * 清空历史检测结果
 * @returns Promise<操作结果>
 */
export async function clearDetectionHistory(): Promise<any> {
  return apiClient.post('/clear_history');
}

/**
 * 获取系统状态信息
 * @returns Promise<系统状态>
 */
export async function getSystemStatus(): Promise<any> {
  return apiClient.get('/status');
}

/**
 * 获取模型信息
 * @returns Promise<模型信息>
 */
export async function getModelInfo(): Promise<any> {
  return apiClient.get('/model-info');
}

export interface AnnotationInstance {
  id: number;
  classId: number;
  className: string;
  confidence: number;
  bbox: number[];
  polygon: number[][];
  normalizedPolygon: number[][];
  enabled?: boolean;
}

export interface AnnotationResult {
  taskId: string;
  createdAt: string;
  filename: string;
  width: number;
  height: number;
  detector: string;
  samModel: string;
  previewImage: string | null;
  instances: AnnotationInstance[];
}

export interface AnnotationHistoryItem {
  taskId: string;
  filename: string;
  createdAt: string;
  detector: string;
  samModel: string;
  previewImage: string | null;
  instanceCount: number;
}

export async function segmentForAnnotation(
  image: File,
  model: string,
  confidence: number,
  iou: number
): Promise<AnnotationResult> {
  const formData = new FormData();
  formData.append('image', image);
  const response = await apiClient.post<any, { status: string; data: AnnotationResult }>(
    '/annotations/segment',
    formData,
    {
      params: { model, confidence, iou },
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    }
  );
  return response.data;
}

// 导出axios实例供其他地方使用
export async function getAnnotationHistory(): Promise<AnnotationHistoryItem[]> {
  const response = await apiClient.get<any, { status: string; data: { items: AnnotationHistoryItem[] } }>(
    '/annotations'
  );
  return response.data.items;
}

export async function getAnnotationTask(taskId: string): Promise<AnnotationResult> {
  const response = await apiClient.get<any, { status: string; data: AnnotationResult }>(
    `/annotations/${taskId}`
  );
  return response.data;
}

export function getAnnotationDownloadUrl(taskId: string, format: 'json' | 'yolo'): string {
  const base = import.meta.env.VITE_API_BASE_URL || '/api';
  return `${base}/annotations/${taskId}/download?format=${format}`;
}

export { apiClient };
