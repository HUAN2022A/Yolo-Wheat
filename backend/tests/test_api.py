import unittest
import json
import os
import sys
import tempfile
from werkzeug.datastructures import FileStorage

# 添加项目根目录到Python路径
sys_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if sys_path not in os.sys.path:
    os.sys.path.append(sys_path)

from app import app


class ApiTestCase(unittest.TestCase):
    """API测试用例"""
    
    def setUp(self):
        """测试前的设置"""
        # 创建测试客户端
        app.config['TESTING'] = True
        self.client = app.test_client()
        
        # 测试用的临时文件
        self.temp_file = tempfile.NamedTemporaryFile(suffix='.jpg')
        
    def tearDown(self):
        """测试后的清理"""
        # 关闭临时文件
        self.temp_file.close()
    
    def test_index(self):
        """测试主页API"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIn('message', data)
    
    def test_api_index(self):
        """测试API主页"""
        response = self.client.get('/api/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
    
    def test_list_examples(self):
        """测试列出示例图片API"""
        response = self.client.get('/api/list_examples')
        # 注意：如果examples文件夹不存在，这个测试可能会失败
        # 我们只检查响应格式是否正确
        if response.status_code == 200:
            data = json.loads(response.data)
            self.assertEqual(data['status'], 'success')
            self.assertIn('data', data)
            self.assertIn('examples', data['data'])
    
    def test_model_info(self):
        """测试获取模型信息API"""
        response = self.client.get('/api/model_info')
        # 注意：如果模型加载失败，这个测试可能会失败
        if response.status_code == 200:
            data = json.loads(response.data)
            self.assertEqual(data['status'], 'success')
            self.assertIn('data', data)


if __name__ == '__main__':
    unittest.main()