#!/usr/bin/env python
"""
Flask YOLO Detection Server - 主入口文件

使用方法:
    python run.py
"""
import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

if __name__ == '__main__':
    # 设置环境变量（可选）
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ.setdefault('FLASK_APP', 'app.py')
    
    try:
        # 导入并运行Flask应用
        from app import app
        app.run(host='0.0.0.0', port=5000, debug=True)
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保所有依赖都已安装: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"应用启动失败: {e}")
        sys.exit(1)