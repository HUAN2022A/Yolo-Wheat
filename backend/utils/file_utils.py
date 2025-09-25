import os
import uuid
from werkzeug.utils import secure_filename

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    """检查文件扩展名是否被允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, upload_folder):
    """保存上传的文件并返回文件路径"""
    if not allowed_file(file.filename):
        raise ValueError(f"不支持的文件类型: {file.filename}")
    
    # 确保目录存在
    os.makedirs(upload_folder, exist_ok=True)
    
    # 生成安全的文件名
    filename = secure_filename(file.filename)
    
    # 如果文件名已存在，生成唯一的文件名
    if os.path.exists(os.path.join(upload_folder, filename)):
        file_ext = os.path.splitext(filename)[1]
        filename = f"{uuid.uuid4().hex[:8]}{file_ext}"
    
    # 保存文件
    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)
    
    return file_path


def get_file_path(folder, filename):
    """获取文件的完整路径"""
    return os.path.join(folder, filename)


def list_files_in_folder(folder, extensions=None):
    """列出文件夹中的所有文件，可选过滤文件扩展名"""
    if not os.path.exists(folder):
        return []
    
    files = []
    for file in os.listdir(folder):
        file_path = os.path.join(folder, file)
        if os.path.isfile(file_path):
            if extensions:
                if any(file.lower().endswith(ext) for ext in extensions):
                    files.append(file)
            else:
                files.append(file)
    
    return files


def ensure_directory(path):
    """确保目录存在，如果不存在则创建"""
    os.makedirs(path, exist_ok=True)


def get_unique_filename(directory, base_filename):
    """生成唯一的文件名"""
    name, ext = os.path.splitext(base_filename)
    counter = 1
    
    while os.path.exists(os.path.join(directory, f"{name}_{counter}{ext}")):
        counter += 1
    
    return f"{name}_{counter}{ext}"