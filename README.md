# Yolo-Wheat

一个基于 Flask + Ultralytics YOLO 的后端与 Vue 3 + Vite 的前端小麦籽粒检测示例项目。

- **后端**: Flask 提供 API，集成 Ultralytics YOLO 推理，处理图片上传、检测、结果保存与历史记录。
- **前端**: Vue 3 + Pinia + Vue Router + Vite，提供检测、历史、示例等可视化页面。

---

## 环境与依赖

### 系统要求与准备
- Git（用于拉取代码）
- Conda（Anaconda/Miniconda，推荐 Miniconda）
- Node.js 18+（内含 npm，用于前端开发与构建）
- Windows PowerShell（建议以“普通用户”运行即可）
- 可选（仅当需要 GPU 加速时）：
  - NVIDIA 显卡驱动（与 CUDA 版本匹配）
  - CUDA Toolkit 与 cuDNN（与 PyTorch/Ultralytics 兼容的版本）
- 可选（Windows 编译工具，通常不需要；如需本地编译扩展时）：
  - Visual Studio Build Tools（含 C++ 构建工具）
  - CMake（3.20+）
- 网络访问权限（Ultralytics 首次运行可能会下载依赖或权重）
- 防火墙放行本地端口：后端默认 5000，前端开发默认 5173

### 后端（Python）
- Python 3.8+
- 依赖（见 `backend/requirements.txt`）：
  - flask
  - flask-cors
  - ultralytics
  - opencv-python
  - numpy
  - pillow

> 说明：首次使用 ultralytics 运行时可能自动下载/初始化模型依赖，需网络访问。

### 前端（Node）
- Node.js 18+（建议 18 或 20）
- 包管理器：npm (内置于 Node)
- 依赖（见 `frontend/package.json`）：
  - 运行时：`vue`, `vue-router`, `pinia`, `axios`, `@vitejs/plugin-vue`
  - 开发构建：`vite`, `typescript`

---

## 快速开始

### 1) 克隆与准备
```bash
# Windows PowerShell
cd Yolo-Wheat
```

### 2) 后端启动（使用 conda 虚拟环境）
```bash
# 创建并激活 conda 环境（示例使用 Python 3.10）
conda create -n wheat python=3.10 -y
conda activate wheat

# 安装依赖
pip install -r backend/requirements.txt

# 运行后端（默认 http://localhost:5000）
python backend/app.py
```
后端启动后会自动：
- 使用 `FLASK_ENV` 环境变量加载配置（默认为 `development`）
- 创建 `backend/uploads` 与 `backend/results` 目录
- 初始化检测服务并加载模型（默认 `models/YoloNet.pt`）

可选环境变量：
```powershell
$env:FLASK_ENV="production"  # development/testing/production
$env:SAM_MODEL_PATH="mobile_sam.pt" # SAM权重路径或Ultralytics模型名称
```

> 实例标注页首次运行 SAM 时可能下载 `mobile_sam.pt`。离线环境请提前下载权重，并通过 `SAM_MODEL_PATH` 指向本地文件。

> GPU 环境提示：若希望使用 GPU，请先安装匹配的 CUDA/驱动，然后按 PyTorch 官方指引安装对应该 CUDA 版本的 `torch` 与 `torchvision`，再安装 `ultralytics`。若无 GPU，按上述步骤安装即可使用 CPU 推理。

### 3) 前端启动
```bash
cd frontend
npm install
npm run dev
```
- 默认本地开发地址由 Vite 输出（通常 `http://localhost:5173`）。
- 前端通过 `VITE_API_BASE_URL` 指向后端 API，未设置时默认使用相对路径 `/api`。

开发时推荐在 `frontend/.env.local` 设置：
```bash
VITE_API_BASE_URL=http://localhost:5000/api
```

### 4) 模型与示例
- 预置模型在 `models/`：`YoloNet.pt`, `StarNet.pt`, `ShapeNwdNet.pt`
- 示例图片在 `examples/` 与 `photos/`
- 在后端 `backend/config.py` 中可通过 `get_model_path(model_name)` 切换默认模型（`MODEL_PATH`）。

---

## 目录结构与说明（摘）

```text
Yolo-Wheat/
  backend/
    app.py                 # Flask 应用入口，注册蓝图、初始化检测服务、CORS
    config.py              # 路径与检测参数配置、环境配置、目录创建
    routes/
      api_routes.py        # API 蓝图：/api/detect, /api/results/*, /api/get_history 等
    services/
      detection_service.py # YOLO 推理服务（Ultralytics YOLO），结果保存与解析
    utils/
      detection_utils.py   # YOLO 结果解析工具
      file_utils.py        # 文件校验/保存、目录工具
    models/
      model.py             # ApiResponse, DetectionRequest 等数据模型
    uploads/               # 上传原图保存目录（运行时创建）
    results/               # 检测结果保存目录（运行时创建，含 exp* 子目录）
    tests/
      test_api.py          # API 测试用例（示例）

  frontend/
    src/
      main.ts              # Vue 应用入口，注册 Router 与 Pinia
      router/index.ts      # 路由：Auth/Detection/History/Home 等
      services/api.service.ts # 与后端交互的 axios 封装
      views/*.vue          # 页面：检测、历史、登录等
    package.json           # Vite/Vue/TypeScript 依赖与脚本

  models/                  # 预置权重
  examples/                # 示例图片
  photos/                  # 其它图片样例
  ultralytics/             # Ultralytics 源码/配置（项目内附带）
```

---

## 后端 API 摘要
- `GET /` 运行状态
- `GET /api/` API 首页
- `POST /api/detect` 上传字段 `images`（多文件）进行检测
  - 可选查询参数：
    - `model`（默认 `YoloNet`，可选 `StarNet`, `ShapeNwdNet`）
    - `model_path`（绝对/相对路径覆盖权重）
    - `imgsz`, `conf`/`confidence`, `iou`, `agnostic_nms`, `line_width`, `show_conf`, `show_labels`, `save_txt`, `save_crop`, `visualize`
- `GET /api/results/<subpath>` 获取检测结果图片（相对 `backend/results`）
- `GET /api/scan_results` 扫描结果目录，返回结果清单
- `GET /api/get_history` 获取最近 100 条历史记录
- `POST /api/clear_history` 清空历史
- `GET /api/model_info` 模型信息（类别名、类数、权重路径）
- `POST /api/annotations/segment` 使用 YOLO 检测框提示 SAM，返回实例多边形和预览图

返回结构通用：
```json
{
  "status": "success|error",
  "data": {},
  "message": "..."
}
```

---

## 前端交互要点
- `frontend/src/services/api.service.ts` 使用 `axios` 封装：
  - `detectImages(files, model, confidence, iou, advancedOptions)`
  - `getDetectionHistory()` / `clearDetectionHistory()`
  - `getModelInfo()`
  - 通过 `VITE_API_BASE_URL` 控制后端地址（默认 `/api`）
- `/annotation` 提供半自动实例标注，可逐个启用、停用和修改类别，并导出 JSON 或 YOLO segmentation 文本。

---

## 常见问题
- Ultralytics 第一次运行时间较长：可能在下载依赖或初始化。请耐心等待并保持网络畅通。
- 结果图访问路径：后端会保存至 `backend/results/exp*/`，前端通过 `/api/results/<subpath>` 访问。
- Windows 权限：若虚拟环境激活受限，可执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 后重试。

---

## 许可证
本项目原创代码采用 [MIT License](LICENSE) 开源；附带的第三方组件（如 `ultralytics`）及模型权重遵循其各自许可协议。
