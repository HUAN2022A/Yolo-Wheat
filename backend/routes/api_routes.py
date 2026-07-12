from flask import Blueprint, request, jsonify, send_file, send_from_directory, Response
from werkzeug.utils import secure_filename
import os
import time
import json
from datetime import datetime

# 导入Flask相关模块
from flask_cors import cross_origin

# 导入工具函数和服务
from utils.file_utils import save_uploaded_file, list_files_in_folder
from models.model import ApiResponse, DetectionRequest
from services.detection_service import get_detection_service
from services.annotation_service import get_annotation_service

# 创建蓝图
api_bp = Blueprint('api', __name__)
# 检测历史存储文件
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../results/history.json')

# 确保历史文件存在
def ensure_history_file():
    directory = os.path.dirname(HISTORY_FILE)
    if not os.path.exists(directory):
        os.makedirs(directory)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w') as f:
            json.dump([], f)

# 读取历史记录
def read_history():
    ensure_history_file()
    with open(HISTORY_FILE, 'r') as f:
        return json.load(f)

# 保存历史记录
def save_history(history):
    ensure_history_file()
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2, default=str)

# 添加记录到历史
def add_to_history(record):
    history = read_history()
    # 限制历史记录数量为100条
    if len(history) >= 100:
        history.pop(0)
    history.append(record)
    save_history(history)


@api_bp.route('/')
def api_index():
    """API主页"""
    return jsonify(ApiResponse('success', message='API is running').to_dict())


@api_bp.route('/detect', methods=['POST'])
def detect():
    """接收图片并进行目标检测"""
    try:
        print("=" * 50)
        print("收到检测请求")
        print(f"请求方法: {request.method}")
        print(f"请求头: {dict(request.headers)}")
        print(f"请求参数: {dict(request.args)}")
        print("=" * 50)
        
        # 检查是否有文件上传
        if 'images' not in request.files:
            print("错误：没有文件上传")
            return jsonify(ApiResponse('error', message='没有文件上传').to_dict()), 400
        
        files = request.files.getlist('images')
        if not files or all(file.filename == '' for file in files):
            return jsonify(ApiResponse('error', message='没有选择文件').to_dict()), 400
        
        # 从请求中获取检测参数并打印到控制台
        print("[API请求] 接收检测请求，文件数量: {}".format(len(files)))
        print("[API请求] 请求参数: {}".format(dict(request.args)))
        
        # 标准配置参数
        visualize = request.args.get('visualize', 'true').lower() == 'true'
        model_name = request.args.get('model', 'YoloNet')
        override_model_path = request.args.get('model_path')
        imgsz = request.args.get('imgsz', type=int)
        
        # 获取高级选项参数（这些参数默认不设置，只有明确指定时才会使用）
        # 与YOLO官方参数名保持一致
        conf = request.args.get('confidence', type=float) or request.args.get('conf', type=float)
        iou = request.args.get('iou', type=float)
        agnostic_nms = request.args.get('agnostic_nms', type=lambda v: v.lower() == 'true')
        line_width = request.args.get('line_width', type=int)
        show_conf = request.args.get('show_conf', type=lambda v: v.lower() == 'true')
        show_labels = request.args.get('show_labels', type=lambda v: v.lower() == 'true')
        save_txt = request.args.get('save_txt', type=lambda v: v.lower() == 'true')
        save_crop = request.args.get('save_crop', type=lambda v: v.lower() == 'true')
        
        # 根据模型名称确定模型路径
        from config import UPLOAD_FOLDER, get_model_path
        model_path = get_model_path(model_name)
        if override_model_path:
            # 允许通过绝对/相对路径覆盖模型权重
            model_path = os.path.abspath(override_model_path) if not os.path.isabs(override_model_path) else override_model_path
        
        # 保存上传的文件并执行检测
        results = []
        
        for file in files:
            # 保存上传的文件
            file_path = save_uploaded_file(file, UPLOAD_FOLDER)
            
            # 准备检测参数
            detect_kwargs = {
                'visualize': visualize,
                # 以下为高级选项，只有非None时才会添加
            }
            if imgsz is not None:
                detect_kwargs['imgsz'] = imgsz
            
            # 添加高级选项参数，与YOLO官方参数名保持一致
            if conf is not None:
                detect_kwargs['conf'] = conf
            if iou is not None:
                detect_kwargs['iou'] = iou
            if agnostic_nms is not None:
                detect_kwargs['agnostic_nms'] = agnostic_nms
            if line_width is not None:
                detect_kwargs['line_width'] = line_width
            if show_conf is not None:
                detect_kwargs['show_conf'] = show_conf
            if show_labels is not None:
                detect_kwargs['show_labels'] = show_labels
            if save_txt is not None:
                detect_kwargs['save_txt'] = save_txt
            if save_crop is not None:
                detect_kwargs['save_crop'] = save_crop
            
            # 执行检测，传入指定的模型路径
            detection_service = get_detection_service(model_path)
            detections, result_image_path = detection_service.detect(
                image_path=file_path,
                **detect_kwargs
            )
            
            # 计算统计信息
            totalGrains = len(detections)
            
            # 使用替代分析数据，因为模型无法检测饱满度
            # 计算籽粒大小统计
            avgSize = 0
            minSize = float('inf')
            maxSize = 0
            sizeDistribution = {}
            
            if totalGrains > 0:
                areas = []
                for d in detections:
                    area = (d['bbox'][2] - d['bbox'][0]) * (d['bbox'][3] - d['bbox'][1])
                    areas.append(area)
                    
                    # 计算大小分布（小、中、大）
                    if area < 1000:
                        sizeDistribution['small'] = sizeDistribution.get('small', 0) + 1
                    elif area < 3000:
                        sizeDistribution['medium'] = sizeDistribution.get('medium', 0) + 1
                    else:
                        sizeDistribution['large'] = sizeDistribution.get('large', 0) + 1
                
                avgSize = sum(areas) / len(areas)
                minSize = min(areas)
                maxSize = max(areas)
            
            # 基于置信度和大小分析籽粒质量
            highQualityGrains = len([d for d in detections if d['confidence'] > 0.7])
            mediumQualityGrains = len([d for d in detections if 0.5 <= d['confidence'] <= 0.7])
            lowQualityGrains = len([d for d in detections if d['confidence'] < 0.5])
            
            # 构建结果，使用替代分析数据
            result = {
                'id': f'result_{os.path.basename(file_path)}_{int(time.time())}',
                'totalGrains': totalGrains,
                'avgSize': round(avgSize, 2) if totalGrains > 0 else 0,
                'minSize': round(minSize, 2) if totalGrains > 0 else 0,
                'maxSize': round(maxSize, 2) if totalGrains > 0 else 0,
                'sizeDistribution': sizeDistribution,
                'qualityDistribution': {
                    'high': highQualityGrains,
                    'medium': mediumQualityGrains,
                    'low': lowQualityGrains
                },
                'analysis': generate_analysis(totalGrains, highQualityGrains / totalGrains * 100 if totalGrains > 0 else 0),
                # 将本次检测的参数与模型一并返回，便于前端直接展示
                'params': {
                    'conf': conf if conf is not None else None,
                    'iou': iou if iou is not None else None,
                    'imgsz': imgsz if imgsz is not None else 640,
                    'visualize': visualize
                },
                'model': model_name
            }
            
            stage_images = []
            if result_image_path:
                # 返回相对URL，避免绝对Windows路径导致浏览器无法访问
                from config import RESULT_FOLDER
                try:
                    rel = os.path.relpath(os.path.abspath(result_image_path), os.path.abspath(RESULT_FOLDER))
                except Exception:
                    rel = os.path.basename(result_image_path)
                rel = rel.replace('\\', '/')
                result['processedImage'] = f"/api/results/{rel}"

                # 追加同一save_dir下各阶段特征图（*.png），用于前端展示
                save_dir = os.path.dirname(os.path.abspath(result_image_path))
                try:
                    for fname in os.listdir(save_dir):
                        if fname.lower().endswith('.png'):
                            subrel = os.path.relpath(os.path.join(save_dir, fname), os.path.abspath(RESULT_FOLDER)).replace('\\','/')
                            stage_images.append(f"/api/results/{subrel}")
                except Exception:
                    pass
            
            if stage_images:
                result['stageImages'] = stage_images
            results.append(result)
            
            # 保存到检测历史
            history_record = {
                'id': result['id'],
                'filename': os.path.basename(file_path),
                'timestamp': datetime.now().isoformat(),
                'model': model_name,
                'parameters': {
                    'conf': conf if conf is not None else None,
                    'iou': iou if iou is not None else None,
                    'imgsz': imgsz if imgsz is not None else 640
                },
                'summary': {
                    'totalGrains': totalGrains,
                    'avgSize': result['avgSize'],
                    'qualityScore': round(highQualityGrains / totalGrains * 100 if totalGrains > 0 else 0, 2)
                }
            }
            add_to_history(history_record)
        
        # 构建响应
        # 如果有保存目录，返回当前exp目录名，便于展示
        exp_dir = None
        try:
            from config import RESULT_FOLDER
            if results and 'processedImage' in results[0]:
                # 解析 /api/results/<subpath> 里的子路径前缀
                subpath = results[0]['processedImage'].replace('/api/results/', '')
                parts = subpath.split('/')
                if len(parts) > 1:
                    exp_dir = parts[0]
        except Exception:
            exp_dir = None

        response_data = {
            'results': results,
            'save_dir': exp_dir
        }
        
        return jsonify(response_data)
        
    except ValueError as e:
        return jsonify(ApiResponse('error', message=str(e)).to_dict()), 400
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'检测失败: {str(e)}').to_dict()), 500

def generate_analysis(totalGrains, fullRatio):
    """生成分析报告"""
    analysis = ''
    
    if totalGrains >= 60:
        analysis += '籽粒密度较高，样本代表性好。'
    elif totalGrains >= 30:
        analysis += '籽粒密度适中，基本满足检测需求。'
    else:
        analysis += '籽粒密度较低，建议增加样本量以提高检测准确性。'
    
    if fullRatio >= 90:
        analysis += '饱满率极高，小麦品质优秀。'
    elif fullRatio >= 80:
        analysis += '饱满率良好，小麦品质优良。'
    elif fullRatio >= 70:
        analysis += '饱满率一般，小麦品质中等。'
    else:
        analysis += '饱满率较低，小麦品质有待提高。'
    
    return analysis


@api_bp.route('/annotations/segment', methods=['POST'])
def segment_for_annotation():
    """使用YOLO检测框提示SAM生成籽粒实例标注。"""
    try:
        if 'image' not in request.files or request.files['image'].filename == '':
            return jsonify(ApiResponse('error', message='请选择一张待标注图片').to_dict()), 400

        from config import UPLOAD_FOLDER, get_model_path

        image_path = save_uploaded_file(request.files['image'], UPLOAD_FOLDER)
        model_name = request.args.get('model', 'YoloNet')
        confidence = request.args.get('confidence', 0.25, type=float)
        iou = request.args.get('iou', 0.45, type=float)
        detection_service = get_detection_service(get_model_path(model_name))
        detections, _ = detection_service.detect(
            image_path=image_path,
            conf=confidence,
            iou=iou,
            visualize=False,
            save=False
        )
        annotation_service = get_annotation_service()
        annotation = annotation_service.segment(image_path, detections)
        annotation.update({
            'filename': os.path.basename(image_path),
            'detector': model_name,
            'samModel': annotation_service.model_path
        })
        annotation_service.save_annotation(annotation)
        return jsonify(ApiResponse('success', data=annotation).to_dict())
    except ValueError as error:
        return jsonify(ApiResponse('error', message=str(error)).to_dict()), 400
    except Exception as error:
        return jsonify(ApiResponse('error', message=f'SAM分割失败: {str(error)}').to_dict()), 500


@api_bp.route('/annotations', methods=['GET'])
def list_annotations():
    """Return saved SAM-assisted annotation tasks."""
    try:
        annotation_service = get_annotation_service()
        return jsonify(ApiResponse('success', data={
            'items': annotation_service.list_annotations()
        }).to_dict())
    except Exception as error:
        return jsonify(ApiResponse('error', message=f'获取标注历史失败: {str(error)}').to_dict()), 500


@api_bp.route('/annotations/<task_id>', methods=['GET'])
def get_annotation(task_id):
    """Return a saved SAM-assisted annotation task."""
    try:
        annotation_service = get_annotation_service()
        annotation = annotation_service.get_annotation(task_id)
        return jsonify(ApiResponse('success', data=annotation).to_dict())
    except FileNotFoundError:
        return jsonify(ApiResponse('error', message='标注任务不存在').to_dict()), 404
    except ValueError as error:
        return jsonify(ApiResponse('error', message=str(error)).to_dict()), 400
    except Exception as error:
        return jsonify(ApiResponse('error', message=f'获取标注任务失败: {str(error)}').to_dict()), 500


@api_bp.route('/annotations/<task_id>/download', methods=['GET'])
def download_annotation(task_id):
    """Download a saved annotation task as JSON or YOLO segmentation text."""
    try:
        annotation_service = get_annotation_service()
        annotation = annotation_service.get_annotation(task_id)
        export_format = request.args.get('format', 'json').lower()
        filename = os.path.splitext(annotation.get('filename', task_id))[0]

        if export_format == 'yolo':
            content = annotation_service.build_yolo_export(annotation)
            return Response(
                content,
                mimetype='text/plain',
                headers={'Content-Disposition': f'attachment; filename={filename}.txt'}
            )

        content = json.dumps(annotation, indent=2, ensure_ascii=False)
        return Response(
            content,
            mimetype='application/json',
            headers={'Content-Disposition': f'attachment; filename={filename}.annotations.json'}
        )
    except FileNotFoundError:
        return jsonify(ApiResponse('error', message='标注任务不存在').to_dict()), 404
    except ValueError as error:
        return jsonify(ApiResponse('error', message=str(error)).to_dict()), 400
    except Exception as error:
        return jsonify(ApiResponse('error', message=f'导出标注失败: {str(error)}').to_dict()), 500


@api_bp.route('/detect_example/<image_name>', methods=['GET'])
def detect_example(image_name):
    """检测示例图片"""
    try:
        # 构建示例图片路径
        from config import EXAMPLES_FOLDER
        example_image_path = os.path.join(EXAMPLES_FOLDER, secure_filename(image_name))
        
        if not os.path.exists(example_image_path):
            return jsonify(ApiResponse('error', message=f'示例图片 {image_name} 不存在').to_dict()), 404
        
        # 从请求中获取检测参数
        confidence_threshold = request.args.get('confidence', 0.25, type=float)
        iou_threshold = request.args.get('iou', 0.45, type=float)
        visualize = request.args.get('visualize', 'true').lower() == 'true'
        
        # 执行检测
        detection_service = get_detection_service()
        detections, result_image_path = detection_service.detect(
            image_path=example_image_path,
            confidence_threshold=confidence_threshold,
            iou_threshold=iou_threshold,
            visualize=visualize
        )
        
        # 构建响应
        response_data = {
            'detections': detections,
            'example_image_path': example_image_path
        }
        
        if result_image_path:
            response_data['result_image_path'] = result_image_path
        
        return jsonify(ApiResponse('success', data=response_data).to_dict())
        
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'检测失败: {str(e)}').to_dict()), 500


@api_bp.route('/list_examples', methods=['GET'])
def list_examples():
    """列出所有示例图片"""
    try:
        from config import EXAMPLES_FOLDER
        
        if not os.path.exists(EXAMPLES_FOLDER):
            return jsonify(ApiResponse('error', message='示例图片文件夹不存在').to_dict()), 404
        
        # 获取所有图片文件
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        examples = list_files_in_folder(EXAMPLES_FOLDER, image_extensions)
        
        return jsonify(ApiResponse('success', data={'examples': examples}).to_dict())
        
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'获取示例列表失败: {str(e)}').to_dict()), 500


@api_bp.route('/results/<path:subpath>', methods=['GET'])
def get_result_image(subpath):
    """从结果目录按相对路径安全地提供图片。"""
    try:
        from config import RESULT_FOLDER
        # send_from_directory 会处理安全性并限制到指定目录
        return send_from_directory(RESULT_FOLDER, subpath)
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'获取图片失败: {str(e)}').to_dict()), 500


@api_bp.route('/scan_results', methods=['GET'])
def scan_results():
    """扫描结果目录，返回所有检测结果图片及关联阶段图。"""
    try:
        from config import RESULT_FOLDER
        results = []
        base_abs = os.path.abspath(RESULT_FOLDER)
        if not os.path.isdir(base_abs):
            return jsonify(ApiResponse('success', data={'items': []}).to_dict())

        # 遍历 exp* 目录
        for root, dirs, files in os.walk(base_abs):
            # 仅收集顶层渲染结果（.jpg/.jpeg/.png），忽略特征图 .png 的 stage 匹配在下方处理
            for fname in files:
                lower = fname.lower()
                if lower.endswith(('.jpg', '.jpeg', '.png')):
                    abs_path = os.path.join(root, fname)
                    # 查找同目录下的阶段特征图（包含 _features.png）
                    stage_list = []
                    try:
                        for sf in os.listdir(root):
                            if sf.lower().endswith('.png') and '_features' in sf:
                                subrel = os.path.relpath(os.path.join(root, sf), base_abs).replace('\\', '/')
                                stage_list.append(f"/api/results/{subrel}")
                    except Exception:
                        pass

                    rel = os.path.relpath(abs_path, base_abs).replace('\\', '/')
                    mtime = int(os.path.getmtime(abs_path))
                    size = os.path.getsize(abs_path)
                    results.append({
                        'file': fname,
                        'url': f"/api/results/{rel}",
                        'mtime': mtime,
                        'size': size,
                        'exp': rel.split('/')[0] if '/' in rel else '',
                        'stageImages': stage_list
                    })

        # 按修改时间倒序
        results.sort(key=lambda x: x['mtime'], reverse=True)
        return jsonify(ApiResponse('success', data={'items': results}).to_dict())
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'扫描失败: {str(e)}').to_dict()), 500

@api_bp.route('/get_history', methods=['GET'])
def get_history():
    """获取检测历史记录"""
    try:
        history = read_history()
        # 按时间倒序排列
        history.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify(ApiResponse('success', data={'history': history}).to_dict())
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'获取历史记录失败: {str(e)}').to_dict()), 500

@api_bp.route('/clear_history', methods=['POST'])
def clear_history():
    """清空检测历史记录"""
    try:
        save_history([])
        return jsonify(ApiResponse('success', message='历史记录已清空').to_dict())
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'清空历史记录失败: {str(e)}').to_dict()), 500
        from config import RESULT_FOLDER
        safe_path = os.path.abspath(image_path)
        result_folder_abs = os.path.abspath(RESULT_FOLDER)
        
        if not safe_path.startswith(result_folder_abs):
            return jsonify(ApiResponse('error', message='访问被拒绝').to_dict()), 403
        
        if not os.path.exists(safe_path):
            return jsonify(ApiResponse('error', message='图片不存在').to_dict()), 404
        
        return send_file(safe_path, mimetype='image/jpeg')
        
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'获取图片失败: {str(e)}').to_dict()), 500


@api_bp.route('/model_info', methods=['GET'])
def model_info():
    """获取模型信息"""
    try:
        detection_service = get_detection_service()
        model_info = detection_service.get_model_info()
        
        return jsonify(ApiResponse('success', data=model_info).to_dict())
        
    except Exception as e:
        return jsonify(ApiResponse('error', message=f'获取模型信息失败: {str(e)}').to_dict()), 500
