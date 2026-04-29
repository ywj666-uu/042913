import random
from datetime import datetime
from typing import Dict, Any, List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class YOLODetector:
    def __init__(self, use_mock: bool = True):
        self.use_mock = use_mock
        self.model = None
        
        if not use_mock:
            try:
                from ultralytics import YOLO
                self.model = YOLO('yolov8n.pt')
                print("YOLOv8模型加载成功")
            except ImportError:
                print("警告: ultralytics未安装，将使用模拟模式")
                self.use_mock = True
            except Exception as e:
                print(f"警告: YOLO模型加载失败 ({e})，将使用模拟模式")
                self.use_mock = True
        
        self._detectable_classes = {
            'person': 0,
            'car': 2,
            'bicycle': 1,
            'motorcycle': 3,
            'bus': 5,
            'truck': 7,
        }
        
        self._vegetation_classes = {
            'tree': 'vegetation_tree',
            'grass': 'vegetation_grass',
            'plant': 'vegetation_plant',
        }

    def detect(self, image_data: Any = None, camera_info: Dict[str, Any] = None) -> Dict[str, Any]:
        if self.use_mock or self.model is None:
            return self._mock_detect(camera_info)
        
        if image_data is None:
            return self._mock_detect(camera_info)
        
        return self._real_detect(image_data)

    def _mock_detect(self, camera_info: Dict[str, Any] = None) -> Dict[str, Any]:
        base_vegetation = 0.5
        if camera_info and 'location_type' in camera_info:
            loc_type = camera_info['location_type']
            if loc_type == 'park':
                base_vegetation = 0.75
            elif loc_type == 'parking':
                base_vegetation = 0.25
            elif loc_type == 'commercial':
                base_vegetation = 0.15
            elif loc_type == 'entrance':
                base_vegetation = 0.35
            elif loc_type == 'recreation':
                base_vegetation = 0.55
        
        detections = {
            'timestamp': datetime.now().isoformat(),
            'model': 'YOLOv8-Simulated',
            'objects': [],
            'summary': {
                'person_count': 0,
                'vehicle_count': 0,
                'car_count': 0,
                'bicycle_count': 0,
                'motorcycle_count': 0,
                'bus_count': 0,
                'truck_count': 0,
            },
            'vegetation': {
                'vegetation_ratio': round(random.uniform(base_vegetation - 0.1, base_vegetation + 0.1), 3),
                'tree_count': random.randint(3, 25),
                'grass_area_sqm': round(random.uniform(40, 250), 2),
                'tree_health': round(random.uniform(0.7, 1.0), 2),
            }
        }
        
        person_count = random.randint(0, 20)
        car_count = random.randint(0, 10)
        bicycle_count = random.randint(0, 5)
        motorcycle_count = random.randint(0, 3)
        bus_count = random.randint(0, 1)
        truck_count = random.randint(0, 2)
        
        for _ in range(person_count):
            detections['objects'].append({
                'class': 'person',
                'confidence': round(random.uniform(0.75, 0.98), 2),
                'bbox': [
                    random.randint(0, 600),
                    random.randint(0, 400),
                    random.randint(20, 50),
                    random.randint(50, 100)
                ],
                'tracking_id': random.randint(1000, 9999)
            })
        
        for _ in range(car_count):
            detections['objects'].append({
                'class': 'car',
                'confidence': round(random.uniform(0.8, 0.99), 2),
                'bbox': [
                    random.randint(0, 550),
                    random.randint(0, 420),
                    random.randint(80, 150),
                    random.randint(50, 80)
                ],
                'tracking_id': random.randint(10000, 99999)
            })
        
        for _ in range(bicycle_count):
            detections['objects'].append({
                'class': 'bicycle',
                'confidence': round(random.uniform(0.7, 0.95), 2),
                'bbox': [
                    random.randint(0, 620),
                    random.randint(0, 440),
                    random.randint(40, 70),
                    random.randint(60, 90)
                ],
                'tracking_id': random.randint(20000, 29999)
            })
        
        for _ in range(motorcycle_count):
            detections['objects'].append({
                'class': 'motorcycle',
                'confidence': round(random.uniform(0.72, 0.96), 2),
                'bbox': [
                    random.randint(0, 610),
                    random.randint(0, 430),
                    random.randint(35, 60),
                    random.randint(55, 85)
                ],
                'tracking_id': random.randint(30000, 39999)
            })
        
        for _ in range(bus_count):
            detections['objects'].append({
                'class': 'bus',
                'confidence': round(random.uniform(0.85, 0.99), 2),
                'bbox': [
                    random.randint(0, 450),
                    random.randint(0, 400),
                    random.randint(200, 300),
                    random.randint(80, 120)
                ],
                'tracking_id': random.randint(40000, 49999)
            })
        
        for _ in range(truck_count):
            detections['objects'].append({
                'class': 'truck',
                'confidence': round(random.uniform(0.82, 0.98), 2),
                'bbox': [
                    random.randint(0, 480),
                    random.randint(0, 410),
                    random.randint(150, 250),
                    random.randint(70, 110)
                ],
                'tracking_id': random.randint(50000, 59999)
            })
        
        detections['summary']['person_count'] = person_count
        detections['summary']['car_count'] = car_count
        detections['summary']['bicycle_count'] = bicycle_count
        detections['summary']['motorcycle_count'] = motorcycle_count
        detections['summary']['bus_count'] = bus_count
        detections['summary']['truck_count'] = truck_count
        detections['summary']['vehicle_count'] = car_count + bicycle_count + motorcycle_count + bus_count + truck_count
        
        return detections

    def _real_detect(self, image_data: Any) -> Dict[str, Any]:
        if self.model is None:
            return self._mock_detect()
        
        results = self.model(image_data)
        
        detections = {
            'timestamp': datetime.now().isoformat(),
            'model': 'YOLOv8-Real',
            'objects': [],
            'summary': {
                'person_count': 0,
                'vehicle_count': 0,
                'car_count': 0,
                'bicycle_count': 0,
                'motorcycle_count': 0,
                'bus_count': 0,
                'truck_count': 0,
            },
            'vegetation': {
                'vegetation_ratio': 0.5,
                'tree_count': 0,
                'grass_area_sqm': 0,
                'tree_health': 0.8,
            }
        }
        
        class_counts = {
            'person': 0,
            'car': 0,
            'bicycle': 0,
            'motorcycle': 0,
            'bus': 0,
            'truck': 0,
        }
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls = int(box.cls[0])
                class_name = result.names[cls]
                
                if class_name in class_counts:
                    class_counts[class_name] += 1
                    
                    detections['objects'].append({
                        'class': class_name,
                        'confidence': round(float(box.conf[0]), 2),
                        'bbox': [int(x) for x in box.xyxy[0]],
                        'tracking_id': int(box.id[0]) if box.id is not None else None
                    })
        
        detections['summary']['person_count'] = class_counts['person']
        detections['summary']['car_count'] = class_counts['car']
        detections['summary']['bicycle_count'] = class_counts['bicycle']
        detections['summary']['motorcycle_count'] = class_counts['motorcycle']
        detections['summary']['bus_count'] = class_counts['bus']
        detections['summary']['truck_count'] = class_counts['truck']
        detections['summary']['vehicle_count'] = (
            class_counts['car'] + class_counts['bicycle'] + 
            class_counts['motorcycle'] + class_counts['bus'] + class_counts['truck']
        )
        
        return detections

    def estimate_vegetation_from_image(self, image_data: Any) -> Dict[str, Any]:
        if self.use_mock:
            return {
                'vegetation_ratio': round(random.uniform(0.3, 0.8), 3),
                'tree_count': random.randint(5, 20),
                'grass_area_sqm': round(random.uniform(50, 200), 2),
                'tree_health': round(random.uniform(0.7, 0.95), 2),
                'method': 'color_segmentation_simulated'
            }
        
        import cv2
        import numpy as np
        
        hsv = cv2.cvtColor(image_data, cv2.COLOR_BGR2HSV)
        
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        total_pixels = image_data.shape[0] * image_data.shape[1]
        green_pixels = cv2.countNonZero(mask)
        vegetation_ratio = green_pixels / total_pixels
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        tree_like_contours = []
        grass_like_contours = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = h / w if w > 0 else 0
                if aspect_ratio > 0.8:
                    tree_like_contours.append(contour)
                else:
                    grass_like_contours.append(contour)
        
        tree_count = len(tree_like_contours)
        grass_area = sum(cv2.contourArea(c) for c in grass_like_contours)
        
        scale_factor = 0.01
        grass_area_sqm = grass_area * scale_factor
        
        return {
            'vegetation_ratio': round(vegetation_ratio, 3),
            'tree_count': tree_count,
            'grass_area_sqm': round(grass_area_sqm, 2),
            'tree_health': 0.85,
            'method': 'color_segmentation'
        }


if __name__ == "__main__":
    detector = YOLODetector(use_mock=True)
    
    print("测试YOLO目标检测模块...")
    
    camera_locations = {
        '中心花园': {'location_type': 'park'},
        '停车场': {'location_type': 'parking'},
        '商业街': {'location_type': 'commercial'},
    }
    
    for location, info in camera_locations.items():
        print(f"\n{'='*50}")
        print(f"地点: {location}")
        result = detector.detect(camera_info=info)
        
        print(f"\n检测摘要:")
        print(f"  行人数量: {result['summary']['person_count']}")
        print(f"  车辆总数: {result['summary']['vehicle_count']}")
        print(f"    - 汽车: {result['summary']['car_count']}")
        print(f"    - 自行车: {result['summary']['bicycle_count']}")
        print(f"    - 摩托车: {result['summary']['motorcycle_count']}")
        print(f"    - 公交车: {result['summary']['bus_count']}")
        print(f"    - 卡车: {result['summary']['truck_count']}")
        
        print(f"\n植被分析:")
        print(f"  植被覆盖率: {result['vegetation']['vegetation_ratio'] * 100:.1f}%")
        print(f"  树木数量: {result['vegetation']['tree_count']}")
        print(f"  草坪面积: {result['vegetation']['grass_area_sqm']} m²")
        print(f"  树木健康度: {result['vegetation']['tree_health'] * 100:.1f}%")
        
        print(f"\n检测到的对象数: {len(result['objects'])}")
        if result['objects']:
            print("部分检测对象:")
            for obj in result['objects'][:5]:
                print(f"  - {obj['class']} (置信度: {obj['confidence']*100:.0f}%)")
