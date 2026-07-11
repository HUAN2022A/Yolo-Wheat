import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 上传文件和结果存储目录
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
RESULT_FOLDER = os.path.join(BASE_DIR, 'results')

# 示例图片目录
EXAMPLES_FOLDER = os.path.join(os.path.dirname(BASE_DIR), 'examples')

# YOLO模型路径
def get_model_path(model_name: str) -> str:
    """根据模型名称获取模型路径"""
    # 支持的模型列表
    model_paths = {
        'YoloNet': os.path.join(os.path.dirname(BASE_DIR), 'models', 'YoloNet.pt'),
        'StarNet': os.path.join(os.path.dirname(BASE_DIR), 'models', 'StarNet.pt'),
        'ShapeNwdNet': os.path.join(os.path.dirname(BASE_DIR), 'models', 'ShapeNwdNet.pt')
    }
    
    # 返回请求的模型路径，如果不存在则返回默认模型
    return model_paths.get(model_name, model_paths['YoloNet'])
    
# 默认模型路径
MODEL_PATH = get_model_path('YoloNet')

# SAM模型可使用本地权重路径，或使用Ultralytics支持的模型名称。
SAM_MODEL_PATH = os.environ.get('SAM_MODEL_PATH', 'mobile_sam.pt')

# 检测参数配置
DETECTION_CONFIG = {
    'imgsz': 640,
    'confidence_threshold': 0.25,  # 默认置信度阈值
    'iou_threshold': 0.45,         # 默认IoU阈值
    'visualize': True              # 是否可视化特征图
}

# 预测参数配置（Flask配置键）
PREDICTION_CONFIG = {
    'PREDICTION_IMGSZ': 640,
    'PREDICTION_NAME': 'exp',
    'PREDICTION_SAVE': True,
    'PREDICTION_VISUALIZE': True
}

# Flask应用配置
class Config:
    SECRET_KEY = os.urandom(24)
    DEBUG = True
    TESTING = False
    
    # 加载预测参数配置
    for key, value in PREDICTION_CONFIG.items():
        locals()[key] = value
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class TestingConfig(Config):
    TESTING = True
    
class ProductionConfig(Config):
    DEBUG = False
    
    # 生产环境下关闭可视化以提高性能
    PREDICTION_VISUALIZE = False
    
# 根据环境变量选择配置
CONFIG_BY_ENV = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig
}

# 确保必要的目录存在
def ensure_directories():
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(RESULT_FOLDER, exist_ok=True)
