import json
import os
import uuid
from datetime import datetime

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
            raise ValueError('Unable to read uploaded image')

        height, width = image.shape[:2]
        task_id = uuid.uuid4().hex
        created_at = datetime.now().isoformat()
        output_dir = self._task_dir(task_id)
        os.makedirs(output_dir, exist_ok=True)

        if not detections:
            return {
                'taskId': task_id,
                'createdAt': created_at,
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

        preview_path = self._save_preview(image, instances, output_dir)
        preview_relative = os.path.relpath(preview_path, RESULT_FOLDER).replace('\\', '/')
        return {
            'taskId': task_id,
            'createdAt': created_at,
            'width': width,
            'height': height,
            'instances': instances,
            'previewImage': f'/api/results/{preview_relative}'
        }

    def save_annotation(self, annotation):
        output_dir = self._task_dir(annotation['taskId'])
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, 'annotation.json')
        with open(path, 'w', encoding='utf-8') as file:
            json.dump(annotation, file, indent=2, ensure_ascii=False)
        return path

    def list_annotations(self):
        root = self._annotation_root()
        if not os.path.isdir(root):
            return []

        items = []
        for task_id in os.listdir(root):
            path = os.path.join(root, task_id, 'annotation.json')
            if not os.path.isfile(path):
                continue
            try:
                annotation = self.get_annotation(task_id)
            except (OSError, ValueError, json.JSONDecodeError):
                continue
            items.append({
                'taskId': annotation.get('taskId', task_id),
                'filename': annotation.get('filename', ''),
                'createdAt': annotation.get('createdAt', ''),
                'detector': annotation.get('detector', ''),
                'samModel': annotation.get('samModel', ''),
                'previewImage': annotation.get('previewImage'),
                'instanceCount': len(annotation.get('instances', []))
            })

        return sorted(items, key=lambda item: item.get('createdAt', ''), reverse=True)

    def get_annotation(self, task_id):
        path = os.path.join(self._task_dir(task_id), 'annotation.json')
        with open(path, 'r', encoding='utf-8') as file:
            return json.load(file)

    def build_yolo_export(self, annotation):
        lines = []
        for instance in annotation.get('instances', []):
            polygon = instance.get('normalizedPolygon') or []
            if len(polygon) < 3:
                continue
            coordinates = [f'{value:.6f}' for point in polygon for value in point]
            lines.append(' '.join([str(instance.get('classId', 0)), *coordinates]))
        return '\n'.join(lines)

    def _annotation_root(self):
        return os.path.join(RESULT_FOLDER, 'annotations')

    def _task_dir(self, task_id):
        safe_id = os.path.basename(task_id)
        root = os.path.abspath(self._annotation_root())
        path = os.path.abspath(os.path.join(root, safe_id))
        if not path.startswith(root):
            raise ValueError('Invalid annotation task id')
        return path

    def _save_preview(self, image, instances, output_dir):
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
        output_path = os.path.join(output_dir, 'preview.jpg')
        if not cv2.imwrite(output_path, preview):
            raise OSError('Unable to save annotation preview image')
        return output_path


annotation_services = {}


def get_annotation_service(model_path=None):
    selected_path = model_path or SAM_MODEL_PATH
    if selected_path not in annotation_services:
        annotation_services[selected_path] = AnnotationService(selected_path)
    return annotation_services[selected_path]
