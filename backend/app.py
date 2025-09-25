import warnings
import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

# 导入配置
from config import CONFIG_BY_ENV, MODEL_PATH, ensure_directories

# 导入服务初始化函数
from services.detection_service import init_detection_service

# 导入API蓝图
from routes.api_routes import api_bp

# 忽略警告
warnings.filterwarnings('ignore')

# 初始化Flask应用
app = Flask(__name__)

# 加载配置
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(CONFIG_BY_ENV[env])

CORS(app)  # 启用CORS以允许前端访问

# 确保必要的目录存在
ensure_directories()

# 初始化检测服务
try:
    init_detection_service(MODEL_PATH)
    app.logger.info("检测服务初始化成功")
except Exception as e:
    app.logger.error(f"检测服务初始化失败: {str(e)}")

# 注册API蓝图
app.register_blueprint(api_bp, url_prefix='/api')

@app.route('/')
def index():
    """主页，检查服务是否运行"""
    return jsonify({
        'status': 'success',
        'message': 'Flask YOLO Detection Server is running',
        'api_endpoints': '/api'
    })

@app.route('/demo')
def demo():
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'static'), 'demo.html')

if __name__ == '__main__':
    print("=" * 50)
    print("CC-Wheat 后端服务启动中...")
    print(f"服务地址: http://localhost:5000")
    print(f"API地址: http://localhost:5000/api")
    print("=" * 50)
    # 注意：在生产环境中不应该使用debug=True
    app.run(host='0.0.0.0', port=5000, debug=True)