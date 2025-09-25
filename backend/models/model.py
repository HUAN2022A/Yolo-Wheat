class DetectionResult:
    """检测结果模型"""
    def __init__(self, class_name, confidence, bbox):
        self.class_name = class_name
        self.confidence = confidence
        self.bbox = bbox  # [x1, y1, x2, y2]
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'class': self.class_name,
            'confidence': self.confidence,
            'bbox': self.bbox
        }


class ImageInfo:
    """图片信息模型"""
    def __init__(self, filename, path, size=None, mimetype=None):
        self.filename = filename
        self.path = path
        self.size = size
        self.mimetype = mimetype
    
    def to_dict(self):
        """转换为字典格式"""
        result = {
            'filename': self.filename,
            'path': self.path
        }
        
        if self.size is not None:
            result['size'] = self.size
        
        if self.mimetype is not None:
            result['mimetype'] = self.mimetype
        
        return result


class DetectionRequest:
    """检测请求模型，参数名与YOLO官方保持一致"""
    def __init__(self, image_path, conf=None, iou=None, visualize=True,
                 imgsz=640, project='runs/detect', name='exp', save=True, agnostic_nms=None,
                 line_width=None, show_conf=None, show_labels=None, save_txt=None, save_crop=None):
        self.image_path = image_path
        self.imgsz = imgsz
        self.project = project
        self.name = name
        self.save = save
        self.visualize = visualize
        # 以下为高级选项，默认不启用（与YOLO官方参数名保持一致）
        self.conf = conf
        self.iou = iou
        self.agnostic_nms = agnostic_nms
        self.line_width = line_width
        self.show_conf = show_conf
        self.show_labels = show_labels
        self.save_txt = save_txt
        self.save_crop = save_crop
    
    def to_dict(self):
        """转换为字典格式"""
        result = {
            'image_path': self.image_path,
            'imgsz': self.imgsz,
            'project': self.project,
            'name': self.name,
            'save': self.save,
            'visualize': self.visualize
        }
        
        # 只添加有值的高级参数
        if self.conf is not None:
            result['conf'] = self.conf
        if self.iou is not None:
            result['iou'] = self.iou
        if self.agnostic_nms is not None:
            result['agnostic_nms'] = self.agnostic_nms
        if self.line_width is not None:
            result['line_width'] = self.line_width
        if self.show_conf is not None:
            result['show_conf'] = self.show_conf
        if self.show_labels is not None:
            result['show_labels'] = self.show_labels
        if self.save_txt is not None:
            result['save_txt'] = self.save_txt
        if self.save_crop is not None:
            result['save_crop'] = self.save_crop
        
        return result


class ApiResponse:
    """API响应模型"""
    def __init__(self, status, data=None, message=None):
        self.status = status  # 'success' 或 'error'
        self.data = data
        self.message = message
    
    def to_dict(self):
        """转换为字典格式"""
        result = {
            'status': self.status
        }
        
        if self.data is not None:
            result['data'] = self.data
        
        if self.message is not None:
            result['message'] = self.message
        
        return result