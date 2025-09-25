# Flask YOLO Detection Server

这是一个基于Flask和YOLO的目标检测后端系统，可以接收图片并返回检测结果。

## 目录结构

```
backend/
├── app.py                # Flask应用主文件
├── run.py                # 应用启动脚本
├── config.py             # 配置文件
├── requirements.txt      # 依赖包列表
├── utils/                # 工具函数
│   ├── file_utils.py     # 文件处理工具
│   └── detection_utils.py # 检测相关工具
├── models/               # 数据模型
│   └── model.py          # 定义数据结构
├── services/             # 业务逻辑服务
│   └── detection_service.py # YOLO检测服务
├── routes/               # API路由
│   └── api_routes.py     # 定义API端点
├── tests/                # 测试文件
│   └── test_api.py       # API测试用例
├── uploads/              # 上传文件存储目录（自动创建）
└── results/              # 检测结果存储目录（自动创建）
```

## 环境要求

- Python 3.8+ （建议使用PyCharm环境pytorch）
- 安装依赖：`pip install -r requirements.txt`

## 配置

在`config.py`文件中可以修改以下配置：

- `MODEL_PATH`: YOLO模型的路径
- `UPLOAD_FOLDER`: 上传文件的存储目录
- `RESULT_FOLDER`: 检测结果的存储目录
- `EXAMPLES_FOLDER`: 示例图片的存储目录
- `DETECTION_CONFIG`: 检测参数配置

## 使用方法

### 1. 激活conda环境

```bash
conda activate pytorch
```

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 修改模型路径

打开`config.py`文件，修改`MODEL_PATH`变量为你的YOLO模型路径。

### 4. 启动服务

```bash
python run.py
```

或者使用Flask命令：

```bash
flask run --host=0.0.0.0 --port=5000
```

服务将在 http://localhost:5000 启动。

## API端点

### 基础信息

- **GET /** - 检查服务是否运行
- **GET /api/** - API主页

### 模型信息

- **GET /api/model_info** - 获取模型信息

### 示例图片

- **GET /api/list_examples** - 列出所有示例图片
- **GET /api/detect_example/<image_name>** - 检测指定的示例图片
  - 参数: `confidence` (可选，置信度阈值), `iou` (可选，IoU阈值), `visualize` (可选，是否可视化)

### 文件检测

- **POST /api/detect** - 上传图片进行检测
  - 表单参数: `file` (图片文件)
  - URL参数: `confidence` (可选，置信度阈值), `iou` (可选，IoU阈值), `visualize` (可选，是否可视化)

### 结果获取

- **GET /api/get_result_image/<path:image_path>** - 获取检测结果图片

## 响应格式

所有API端点的响应格式遵循以下结构：

```json
{
  "status": "success" or "error",
  "data": { /* 响应数据 */ },
  "message": "错误信息或其他说明" /* 可选 */
}
```

## 错误处理

- 400: 请求参数错误
- 403: 访问被拒绝
- 404: 资源不存在
- 500: 服务器内部错误

## 注意事项

1. 确保YOLO模型路径正确
2. 示例图片需要放在项目根目录的`photos`文件夹中
3. 在生产环境中，应该关闭`debug`模式
4. 可以通过设置环境变量`FLASK_ENV`来切换环境（development, testing, production）