import os

# 要创建的目录列表
dirs_to_create = ['utils', 'routes', 'services', 'models', 'tests']

# 为每个目录创建文件夹
for dir_name in dirs_to_create:
    dir_path = os.path.join(os.path.dirname(__file__), dir_name)
    os.makedirs(dir_path, exist_ok=True)
    print(f"目录创建成功: {dir_path}")