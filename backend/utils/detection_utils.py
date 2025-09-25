from ultralytics import YOLO
import os


def load_yolo_model(model_path):
    """加载YOLO模型"""
    try:
        model = YOLO(model_path)
        return model
    except Exception as e:
        raise Exception(f"加载YOLO模型失败: {str(e)}")


def predict_with_yolo(model, image_path, **kwargs):
    """使用YOLO模型进行预测"""
    try:
        # 执行预测
        results = model.predict(source=image_path, **kwargs)
        return results
    except Exception as e:
        raise Exception(f"YOLO预测失败: {str(e)}")


def process_detection_results(results, model):
    """处理YOLO检测结果"""
    detection_results = []
    
    for result in results:
        boxes = result.boxes
        
        for box in boxes:
            # 获取边界框坐标
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            
            # 获取置信度和类别
            conf = box.conf[0].item()
            cls = int(box.cls[0].item())
            cls_name = model.names[cls] if hasattr(model, 'names') and cls < len(model.names) else f'class_{cls}'
            
            detection_results.append({
                'class': cls_name,
                'confidence': conf,
                'bbox': [x1, y1, x2, y2]
            })
    
    return detection_results


def get_result_image_path(results, output_dir, image_filename):
    """获取保存的结果图片路径"""
    if not results or not hasattr(results[0], 'save_dir'):
        return None
    
    # 结果图片保存在save_dir目录下，文件名与输入图片相同
    result_image_path = os.path.join(results[0].save_dir, image_filename)
    
    # 检查文件是否存在
    if os.path.exists(result_image_path):
        return result_image_path
    
    # 如果文件不存在，尝试查找save_dir下的其他图片文件
    if hasattr(results[0], 'save_dir') and os.path.exists(results[0].save_dir):
        for file in os.listdir(results[0].save_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                return os.path.join(results[0].save_dir, file)
    
    return None