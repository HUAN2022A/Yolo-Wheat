import { defineStore } from 'pinia';
import axios from 'axios';

// 定义检测相关的状态接口
export interface ImageInfo {
  id: string;
  name: string;
  url: string;
  file?: File;
}

export interface DefectInfo {
  type: string;
  count: number;
}

export interface SizeDistribution {
  small?: number;
  medium?: number;
  large?: number;
}

export interface QualityDistribution {
  high: number;
  medium: number;
  low: number;
}

export interface DetectionResult {
  id: string;
  originalImage: ImageInfo;
  processedImage: string;
  totalGrains: number;
  avgSize: number;
  minSize?: number;
  maxSize?: number;
  sizeDistribution?: SizeDistribution;
  qualityDistribution?: QualityDistribution;
  analysis?: string;
  timestamp: Date;
}

export interface DetectionState {
  selectedImages: ImageInfo[];
  detectionResults: DetectionResult[];
  isProcessing: boolean;
  currentTaskId: string | null;
  sampleImages: string[];
}

// 创建检测相关的store
export const useDetectionStore = defineStore('detection', {
  state: (): DetectionState => ({
    selectedImages: [],
    detectionResults: [],
    isProcessing: false,
    currentTaskId: null,
    sampleImages: ['a.jpg', 'b.jpg', 'c.jpg', 'd.jpg', 'e.jpg', 'f.jpg', 'g.jpg', 'h.jpg']
  }),

  getters: {
    // 获取已选图片数量
    selectedImagesCount: (state) => state.selectedImages.length,
    
    // 获取检测结果数量
    detectionResultsCount: (state) => state.detectionResults.length,
    
    // 检查是否有正在处理的任务
    hasActiveTask: (state) => state.isProcessing,
    
    // 获取最新的检测结果
    latestResult: (state) => {
      if (state.detectionResults.length === 0) return null;
      return [...state.detectionResults].sort((a, b) => 
        b.timestamp.getTime() - a.timestamp.getTime()
      )[0];
    }
  },

  actions: {
    // 添加图片到已选列表
    addImage(image: ImageInfo) {
      this.selectedImages.push(image);
    },

    // 批量添加图片
    addImages(images: ImageInfo[]) {
      this.selectedImages.push(...images);
    },

    // 从已选列表移除图片
    removeImage(imageId: string) {
      const index = this.selectedImages.findIndex(img => img.id === imageId);
      if (index !== -1) {
        this.selectedImages.splice(index, 1);
      }
    },

    // 清空已选图片
    clearSelectedImages() {
      this.selectedImages = [];
    },

    // 添加检测结果
    addDetectionResult(result: DetectionResult) {
      this.detectionResults.push(result);
    },

    // 批量添加检测结果
    addDetectionResults(results: DetectionResult[]) {
      this.detectionResults.push(...results);
    },

    // 清空检测结果
    clearDetectionResults() {
      this.detectionResults = [];
    },

    // 设置处理状态
    setProcessingState(isProcessing: boolean) {
      this.isProcessing = isProcessing;
    },

    // 检测历史相关方法
    async getDetectionHistory() {
      try {
        // 调用API获取历史记录
        const { getDetectionHistory } = await import('../services/api.service');
        const historyData = await getDetectionHistory();
        return historyData || [];
      } catch (error) {
        console.error('获取检测历史失败:', error);
        return [];
      }
    },

    async clearDetectionHistory() {
      try {
        // 调用API清空历史记录
        const { clearDetectionHistory } = await import('../services/api.service');
        await clearDetectionHistory();
      } catch (error) {
        console.error('清空检测历史失败:', error);
        throw error;
      }
    },

    // 设置当前任务ID
    setCurrentTaskId(taskId: string | null) {
      this.currentTaskId = taskId;
    },

    // 模拟检测过程
    async simulateDetection(image: ImageInfo, confidenceThreshold: number = 0.25, _iouThreshold: number = 0.45): Promise<DetectionResult> {
      // 模拟网络延迟
      await new Promise(resolve => setTimeout(resolve, 2000 + Math.random() * 3000));
      
      // 根据置信度阈值调整生成的籽粒总数（阈值越高，检测到的籽粒越少）
      const baseGrains = Math.floor(Math.random() * 50) + 30; // 30-80个基础籽粒
      // 置信度阈值调整因子：阈值越高，因子越小
      const confidenceFactor = 1 - (confidenceThreshold - 0.25) * 2;
      const totalGrains = Math.max(5, Math.floor(baseGrains * confidenceFactor)); // 至少5个籽粒
      
      // 计算大小统计数据
      const avgSize = Math.floor(Math.random() * 30) + 80; // 80-110px平均大小
      const minSize = avgSize - Math.floor(Math.random() * 20); // 比平均小0-20px
      const maxSize = avgSize + Math.floor(Math.random() * 30); // 比平均大0-30px
      
      // 生成大小分布
      const sizeDistribution: SizeDistribution = {};
      const smallCount = Math.floor(totalGrains * 0.3 + Math.random() * totalGrains * 0.2);
      const mediumCount = Math.floor(totalGrains * 0.5 + Math.random() * totalGrains * 0.1);
      const largeCount = totalGrains - smallCount - mediumCount;
      
      if (smallCount > 0) sizeDistribution.small = smallCount;
      if (mediumCount > 0) sizeDistribution.medium = mediumCount;
      if (largeCount > 0) sizeDistribution.large = largeCount;
      
      // 生成质量分布
      const qualityScore = Math.random() * 30 + 70; // 70%-100%质量评分
      const highQualityGrains = Math.floor(totalGrains * qualityScore / 100);
      const mediumQualityGrains = Math.floor((totalGrains - highQualityGrains) * 0.6);
      const lowQualityGrains = totalGrains - highQualityGrains - mediumQualityGrains;
      
      const qualityDistribution: QualityDistribution = {
        high: highQualityGrains,
        medium: mediumQualityGrains,
        low: lowQualityGrains
      };
      
      // 生成模拟分析报告
      const analysis = generateMockAnalysis(totalGrains, qualityScore);

      // 返回模拟结果
      return {
        id: `result_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        originalImage: image,
        processedImage: image.url, // 实际应用中应该是后端返回的处理后的图片URL
        totalGrains,
        avgSize,
        minSize,
        maxSize,
        sizeDistribution,
        qualityDistribution,
        analysis,
        timestamp: new Date()
      };
    },

    // 调用后端API进行真实检测
    async detectImages(files: File[], confidence: number | null = null, iou: number | null = null): Promise<DetectionResult[]> {
      try {
        this.setProcessingState(true);
        this.setCurrentTaskId(`task_${Date.now()}`);
        
        // 创建FormData对象
        const formData = new FormData();
        files.forEach(file => formData.append('images', file));
        
        // 构建查询参数
        const params: Record<string, any> = {
          model: 'YoloNet', // 默认使用YoloNet模型
          visualize: true // 默认可视化
        };
        
        // 添加置信度和IOU阈值（如果提供）
        if (confidence !== null) {
          params.confidence = confidence;
        }
        if (iou !== null) {
          params.iou = iou;
        }
        
        console.log('[Store检测请求] 参数:', params);
        
        // 调用后端API
        const response = await axios.post('/api/detect', formData, {
          params,
          headers: {
            'Content-Type': 'multipart/form-data'
          },
          timeout: 300000 // 5分钟超时
        });
        
        // 处理API返回的结果
        const results: DetectionResult[] = response.data.results.map((result: any, index: number) => ({
          id: result.id || `result_${Date.now()}_${index}`,
          originalImage: this.selectedImages[index],
          processedImage: result.processedImage || this.selectedImages[index].url,
          totalGrains: result.totalGrains || 0,
          fullGrains: result.fullGrains || 0,
          fullRatio: result.fullRatio || 0,
          avgSize: result.avgSize || 0,
          defects: result.defects,
          analysis: result.analysis,
          timestamp: new Date()
        }));
        
        // 保存检测结果
        this.addDetectionResults(results);
        
        return results;
      } catch (error) {
        console.error('检测过程中发生错误:', error);
        // 实际应用中应该显示更友好的错误信息给用户
        throw error;
      } finally {
        this.setProcessingState(false);
        this.setCurrentTaskId(null);
      }
    },

    // 生成检测报告
    async generateReport(resultIds: string[]): Promise<string> {
      try {
        const response = await axios.post('/api/report', {
          resultIds
        });
        
        return response.data.reportUrl;
      } catch (error) {
        console.error('生成报告失败:', error);
        throw error;
      }
    },

    // 获取历史检测记录
    async fetchHistoryRecords(page: number = 1, pageSize: number = 10) {
      try {
        const response = await axios.get('/api/history', {
          params: {
            page,
            pageSize
          }
        });
        
        // 实际应用中应该处理返回的历史记录
        console.log('历史记录:', response.data);
      } catch (error) {
        console.error('获取历史记录失败:', error);
        throw error;
      }
    }
  }
});

// 生成模拟分析报告
function generateMockAnalysis(totalGrains: number, qualityScore: number): string {
  let analysis = `检测到${totalGrains}个小麦籽粒。`;
  
  if (qualityScore >= 90) {
    analysis += `质量评分${qualityScore.toFixed(1)}%，籽粒整体质量优良，建议优先使用。`;
  } else if (qualityScore >= 70) {
    analysis += `质量评分${qualityScore.toFixed(1)}%，籽粒整体质量良好，适合常规使用。`;
  } else if (qualityScore >= 50) {
    analysis += `质量评分${qualityScore.toFixed(1)}%，籽粒整体质量中等，可以考虑分级使用。`;
  } else {
    analysis += `质量评分${qualityScore.toFixed(1)}%，籽粒整体质量欠佳，建议筛选后使用。`;
  }
  
  if (totalGrains >= 50) {
    analysis += `籽粒数量较多，样本具有较好的代表性。`;
  } else if (totalGrains >= 20) {
    analysis += `籽粒数量适中，样本基本满足分析需求。`;
  } else {
    analysis += `籽粒数量较少，建议增加样本量以提高分析准确性。`;
  }
  
  return analysis;
}

// 工具函数：生成唯一ID
export function generateId(prefix: string = 'id'): string {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// 工具函数：将File对象转换为ImageInfo
export function fileToImageInfo(file: File): ImageInfo {
  return {
    id: generateId('image'),
    name: file.name,
    url: URL.createObjectURL(file),
    file
  };
}



// 工具函数：从示例图片名称创建ImageInfo
export function createSampleImageInfo(imageName: string): ImageInfo {
  return {
    id: generateId('sample'),
    name: imageName,
    url: `/photos/${imageName}`  // 这里的路径是相对于项目根目录的，Vite会正确处理
  };
}
