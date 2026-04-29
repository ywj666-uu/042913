import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CAMERA_CONFIG = {
    "locations": [
        {"id": "cam_001", "name": "中心花园", "lat": 39.9042, "lon": 116.4074},
        {"id": "cam_002", "name": "社区入口", "lat": 39.9045, "lon": 116.4078},
        {"id": "cam_003", "name": "停车场", "lat": 39.9039, "lon": 116.4071},
        {"id": "cam_004", "name": "健身区", "lat": 39.9047, "lon": 116.4072},
        {"id": "cam_005", "name": "儿童游乐区", "lat": 39.9041, "lon": 116.4076},
        {"id": "cam_006", "name": "商业街", "lat": 39.9038, "lon": 116.4079},
    ],
    "update_interval": 5,
}

CARBON_CONFIG = {
    "tree_co2_absorption_per_day": 21.77,
    "grass_co2_absorption_per_sqm": 0.015,
    "car_co2_emission_per_km": 0.12,
    "person_co2_emission_per_day": 2.5,
    "average_car_speed": 30,
}

WEATHER_CONFIG = {
    "city": "Beijing",
    "api_key": "",
    "use_mock": True,
}

VISUALIZATION_CONFIG = {
    "title": "城市绿肺 - 社区碳汇实时监测系统",
    "update_interval": 5000,
}
