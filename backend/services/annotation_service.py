import os
import uuid

import cv2
import numpy as np
from ultralytics import SAM

from config import RESULT_FOLDER, SAM_MODEL_PATH


class AnnotationService:
    def __init__(self, model_path=SAM_MODEL_PATH):
        self.model_path = model_path
        self.model = None

    def load_model(self):
        if self.model is None:
            self.model = SAM(self.model_path)
        return self.model

    def segment(self, image_path, detections):
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError('无法读取上传的图片')

        height, width = image.shape[:2]
        if not detections:
            return {
                'width': width,
                'height': height,
                'instances': [],
                'previewImage': None
            }

        boxes = [item['bbox'] for item in detections]
        results = self.load_model().predict(
            source=image_path,
            bboxes=boxes,
            verbose=False,
            save=False
        )
        masks = results[0].masks if results else None
        polygons = masks.xy if masks is not None else []

        instances = []
        for index, polygon in enumerate(polygons):
            if index >= len(detections) or len(polygon) < 3:
                continue
            points = [[round(float(x), 2), round(float(y), 2)] for x, y in polygon]
            normalized = [
                [round(point[0] / width, 6), round(point[1] / height, 6)]
                for point in points
            ]
            detection = detections[index]
            instances.append({
                'id': index + 1,
                'classId': 0,
                'className': detection['class'],
                'confidence': round(float(detection['confidence']), 6),
                'bbox': [round(float(value), 2) for value in detection['bbox']],
                'polygon': points,
                'normalizedPolygon': normalized
            })

        preview_path = self._save_preview(image, instances)
        preview_relative = os.path.relpath(preview_path, RESULT_FOLDER).replace('\\', '/')
        return {
            'width': width,
            'height': height,
            'instances': instances,
            'previewImage': f'/api/results/{preview_relative}'
        }

    def _save_preview(self, image, instances):
        overlay = image.copy()
        palette = [
            (40, 180, 99),
            (52, 152, 219),
            (241, 196, 15),
            (231, 76, 60),
            (155, 89, 182)
        ]
        for index, instance in enumerate(instances):
            polygon = np.array(instance['polygon'], dtype=np.int32)
            color = palette[index % len(palette)]
            cv2.fillPoly(overlay, [polygon], color)
            cv2.polylines(image, [polygon], True, color, 2)

        preview = cv2.addWeighted(overlay, 0.38, image, 0.62, 0)
        output_dir = os.path.join(RESULT_FOLDER, 'annotations', uuid.uuid4().hex)
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, 'preview.jpg')
        if not cv2.imwrite(output_path, preview):
            raise OSError('无法保存分割预览图')
        return output_path


annotation_services = {}


def get_annotation_service(model_path=None):
    selected_path = model_path or SAM_MODEL_PATH
    if selected_path not in annotation_services:
        annotation_services[selected_path] = AnnotationService(selected_path)
    return annotation_services[selected_path]
