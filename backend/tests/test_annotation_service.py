import os
import sys
import tempfile
import unittest
from unittest.mock import patch

import cv2
import numpy as np

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from services.annotation_service import AnnotationService


class FakeMasks:
    xy = [np.array([[10, 10], [30, 10], [30, 30], [10, 30]], dtype=np.float32)]


class FakeResult:
    masks = FakeMasks()


class FakeSam:
    def predict(self, **kwargs):
        return [FakeResult()]


class AnnotationServiceTestCase(unittest.TestCase):
    def test_segment_converts_mask_to_exportable_polygon(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image_path = os.path.join(temp_dir, 'grain.jpg')
            cv2.imwrite(image_path, np.zeros((100, 200, 3), dtype=np.uint8))
            service = AnnotationService('fake.pt')
            service.model = FakeSam()
            detections = [{
                'class': 'grain',
                'confidence': 0.9,
                'bbox': [10, 10, 30, 30]
            }]

            with patch('services.annotation_service.RESULT_FOLDER', temp_dir):
                result = service.segment(image_path, detections)

            self.assertEqual(result['width'], 200)
            self.assertEqual(result['height'], 100)
            self.assertIn('taskId', result)
            self.assertEqual(result['instances'][0]['className'], 'grain')
            self.assertEqual(result['instances'][0]['normalizedPolygon'][0], [0.05, 0.1])
            self.assertTrue(result['previewImage'].endswith('/preview.jpg'))

    def test_saved_annotation_can_be_listed_and_exported(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            service = AnnotationService('fake.pt')
            annotation = {
                'taskId': 'task-1',
                'createdAt': '2026-07-12T12:00:00',
                'filename': 'grain.jpg',
                'detector': 'YoloNet',
                'samModel': 'fake.pt',
                'previewImage': '/api/results/annotations/task-1/preview.jpg',
                'instances': [{
                    'id': 1,
                    'classId': 0,
                    'className': 'grain',
                    'confidence': 0.9,
                    'bbox': [10, 10, 30, 30],
                    'polygon': [[10, 10], [30, 10], [30, 30]],
                    'normalizedPolygon': [[0.05, 0.1], [0.15, 0.1], [0.15, 0.3]]
                }]
            }

            with patch('services.annotation_service.RESULT_FOLDER', temp_dir):
                service.save_annotation(annotation)
                items = service.list_annotations()
                saved = service.get_annotation('task-1')
                yolo = service.build_yolo_export(saved)

            self.assertEqual(items[0]['taskId'], 'task-1')
            self.assertEqual(items[0]['instanceCount'], 1)
            self.assertEqual(yolo, '0 0.050000 0.100000 0.150000 0.100000 0.150000 0.300000')


if __name__ == '__main__':
    unittest.main()
