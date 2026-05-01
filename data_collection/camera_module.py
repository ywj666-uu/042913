import random
import time
from datetime import datetime
from typing import Dict, Any
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CAMERA_CONFIG


class CameraSimulator:
    def __init__(self):
        self.cameras = CAMERA_CONFIG["locations"]
        self.last_update = datetime.now()
        self._initialize_camera_states()

    def _initialize_camera_states(self):
        self.camera_states = {}
        for cam in self.cameras:
            self.camera_states[cam["id"]] = {
                "vegetation_ratio": random.uniform(0.3, 0.7),
                "person_count": random.randint(0, 10),
                "car_count": random.randint(0, 5),
                "tree_count": random.randint(5, 20),
                "grass_area": random.uniform(50, 200),
            }

    def get_camera_data(self, camera_id: str) -> Dict[str, Any]:
        if camera_id not in self.camera_states:
            raise ValueError(f"Camera {camera_id} not found")
        
        state = self.camera_states[camera_id]
        
        state["vegetation_ratio"] = max(0.1, min(0.9, state["vegetation_ratio"] + random.uniform(-0.05, 0.05)))
        state["person_count"] = max(0, min(30, state["person_count"] + random.randint(-2, 2)))
        state["car_count"] = max(0, min(15, state["car_count"] + random.randint(-1, 1)))
        state["tree_count"] = max(3, min(30, state["tree_count"] + random.randint(-1, 1)))
        state["grass_area"] = max(30, min(300, state["grass_area"] + random.uniform(-10, 10)))
        
        camera_info = next((c for c in self.cameras if c["id"] == camera_id), None)
        
        return {
            "camera_id": camera_id,
            "camera_name": camera_info["name"] if camera_info else "Unknown",
            "latitude": camera_info["lat"] if camera_info else 0,
            "longitude": camera_info["lon"] if camera_info else 0,
            "timestamp": datetime.now().isoformat(),
            "vegetation_ratio": round(state["vegetation_ratio"], 3),
            "person_count": state["person_count"],
            "car_count": state["car_count"],
            "tree_count": state["tree_count"],
            "grass_area_sqm": round(state["grass_area"], 2),
        }

    def get_all_cameras_data(self) -> Dict[str, Any]:
        all_data = []
        for cam in self.cameras:
            data = self.get_camera_data(cam["id"])
            all_data.append(data)
        
        total_persons = sum(d["person_count"] for d in all_data)
        total_cars = sum(d["car_count"] for d in all_data)
        total_trees = sum(d["tree_count"] for d in all_data)
        total_grass_area = sum(d["grass_area_sqm"] for d in all_data)
        avg_vegetation_ratio = sum(d["vegetation_ratio"] for d in all_data) / len(all_data) if all_data else 0
        
        return {
            "timestamp": datetime.now().isoformat(),
            "cameras": all_data,
            "summary": {
                "total_persons": total_persons,
                "total_cars": total_cars,
                "total_trees": total_trees,
                "total_grass_area_sqm": round(total_grass_area, 2),
                "avg_vegetation_ratio": round(avg_vegetation_ratio, 3),
                "camera_count": len(all_data),
            }
        }


if __name__ == "__main__":
    camera = CameraSimulator()
    
    print("测试摄像头数据采集模块...")
    print("\n单摄像头数据:")
    data = camera.get_camera_data("cam_001")
    for key, value in data.items():
        print(f"  {key}: {value}")
    
    print("\n所有摄像头汇总数据:")
    all_data = camera.get_all_cameras_data()
    print(f"  时间戳: {all_data['timestamp']}")
    print(f"  摄像头数量: {all_data['summary']['camera_count']}")
    print(f"  总人数: {all_data['summary']['total_persons']}")
    print(f"  总车辆数: {all_data['summary']['total_cars']}")
    print(f"  总树木数: {all_data['summary']['total_trees']}")
    print(f"  总草坪面积: {all_data['summary']['total_grass_area_sqm']} m²")
    print(f"  平均植被覆盖率: {all_data['summary']['avg_vegetation_ratio'] * 100:.1f}%")
