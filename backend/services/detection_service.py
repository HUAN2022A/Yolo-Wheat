import os
import warnings
warnings.filterwarnings('ignore')
import time
from ultralytics import YOLO
from config import RESULT_FOLDER
from utils.detection_utils import process_detection_results
from models.model import DetectionResult, DetectionRequest


class DetectionService:
    """YOLO检测服务"""
    
    def __init__(self, model_path):
        """初始化检测服务"""
        self.model_path = model_path
        self.model = None
        
    def load_model(self):
        """加载YOLO模型"""
        if self.model is None:
            try:
                self.model = YOLO(self.model_path)
                return True
            except Exception as e:
                raise Exception(f"加载YOLO模型失败: {str(e)}")
        return True
    
    def detect(self, image_path, **kwargs):
        """执行目标检测，默认使用YOLO官方检测模式配置"""
        # 确保模型已加载
        if not self.load_model():
            raise Exception("模型加载失败")
        
        # 准备检测参数，默认使用与用户提供的YOLO官方检测模式一致的配置
        detect_params = {
            'imgsz': kwargs.get('imgsz', 640),
            'project': kwargs.get('project', RESULT_FOLDER),
            'name': kwargs.get('name', 'exp'),
            'save': kwargs.get('save', True),
            'visualize': kwargs.get('visualize', True),
            # 以下为高级选项，默认不启用（与用户提供的配置一致）
            'conf': kwargs.get('conf'),  # 重命名为conf，与YOLO官方参数名一致
            'iou': kwargs.get('iou'),    # 重命名为iou，与YOLO官方参数名一致
            'agnostic_nms': kwargs.get('agnostic_nms'),
            'line_width': kwargs.get('line_width'),
            'show_conf': kwargs.get('show_conf'),
            'show_labels': kwargs.get('show_labels'),
            'save_txt': kwargs.get('save_txt'),
            'save_crop': kwargs.get('save_crop')
        }
        
        # 过滤掉值为None的参数
        detect_params = {k: v for k, v in detect_params.items() if v is not None}
        
        # 打印当前使用的配置，帮助调试
        print(f"[当前检测配置] 与YOLO官方模式保持一致")
        
        # 控制台打印检测信息
        print(f"[检测开始] 图片路径: {image_path}")
        print(f"[检测参数] {detect_params}")
        
        # 执行检测
        try:
            start_time = time.time()
            results = self.model.predict(source=image_path, **detect_params)
            end_time = time.time()
            print(f"[检测完成] 耗时: {end_time - start_time:.2f}秒")
        except Exception as e:
            print(f"[检测错误] {str(e)}")
            raise Exception(f"检测过程中出错: {str(e)}")
        
        # 处理检测结果
        detection_results = process_detection_results(results, self.model)
        
        # 获取结果图片路径
        result_image_path = None
        if results and hasattr(results[0], 'save_dir') and os.path.exists(results[0].save_dir):
            # 优先使用YOLO返回的结果对象路径，确保与YOLO保存的文件名一致
            result_obj_path = None
            try:
                # results[0].path 可能是Path对象或字符串
                result_obj_path = str(getattr(results[0], 'path', ''))
            except Exception:
                result_obj_path = ''

            # 如果拿不到，则退回到原始image_path
            base_name = os.path.basename(result_obj_path) if result_obj_path else os.path.basename(image_path)
            result_image_candidate = os.path.join(results[0].save_dir, base_name)
            
            if os.path.exists(result_image_candidate):
                result_image_path = result_image_candidate
            else:
                # 如果没有找到同名文件，尝试查找保存目录下的任意图片文件
                for file in os.listdir(results[0].save_dir):
                    if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                        result_image_path = os.path.join(results[0].save_dir, file)
                        break
        
        return detection_results, result_image_path
    
    def detect_with_request(self, detection_request):
        """使用DetectionRequest对象执行检测"""
        if not isinstance(detection_request, DetectionRequest):
            raise TypeError("参数必须是DetectionRequest类型")
        
        # 准备参数，只包含非None的值
        kwargs = detection_request.to_dict()
        image_path = kwargs.pop('image_path')  # 单独取出image_path
        
        return self.detect(
            image_path=image_path,
            **kwargs
        )
    
    def get_model_info(self):
        """获取模型信息"""
        if not self.load_model():
            raise Exception("模型加载失败")
        
        # 获取模型信息
        model_info = {
            'path': self.model_path,
            'names': self.model.names if hasattr(self.model, 'names') else [],
            'num_classes': len(self.model.names) if hasattr(self.model, 'names') else 0
        }
        
        return model_info


# 创建全局检测服务实例
detection_service_cache = {}

def init_detection_service(model_path):
    """初始化全局检测服务"""
    global detection_service_cache
    detection_service_cache[model_path] = DetectionService(model_path)
    

def get_detection_service(model_path=None):
    """获取检测服务实例，如果指定了模型路径则返回对应模型的服务"""
    global detection_service_cache
    
    # 如果没有指定模型路径，使用默认模型
    if model_path is None:
        from config import MODEL_PATH
        model_path = MODEL_PATH
    
    # 如果缓存中没有该模型的服务实例，创建一个
    if model_path not in detection_service_cache:
        detection_service_cache[model_path] = DetectionService(model_path)
        
    return detection_service_cache[model_path]