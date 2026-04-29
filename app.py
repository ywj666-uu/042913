from flask import Flask, render_template, jsonify
from flask_cors import CORS
from datetime import datetime
import random

from data_collection import CameraSimulator
from detection import YOLODetector
from weather import WeatherModule
from carbon import CarbonCalculator
from recommendation import RecommendationEngine

app = Flask(__name__)
CORS(app)

camera_simulator = CameraSimulator()
yolo_detector = YOLODetector(use_mock=True)
weather_module = WeatherModule(use_mock=True)
carbon_calculator = CarbonCalculator()
recommendation_engine = RecommendationEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "system": "城市绿肺 - 社区碳汇实时监测系统"
    })

@app.route('/api/cameras')
def get_all_cameras():
    try:
        camera_data = camera_simulator.get_all_cameras_data()
        return jsonify(camera_data)
    except Exception as e:
        return jsonify({
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/cameras/<camera_id>')
def get_camera(camera_id):
    try:
        camera_data = camera_simulator.get_camera_data(camera_id)
        return jsonify(camera_data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/detection')
def get_detection():
    try:
        locations = {
            '中心花园': {'location_type': 'park'},
            '停车场': {'location_type': 'parking'},
            '商业街': {'location_type': 'commercial'},
            '社区入口': {'location_type': 'entrance'},
            '健身区': {'location_type': 'recreation'},
            '儿童游乐区': {'location_type': 'recreation'},
        }
        
        all_detections = []
        total_summary = {
            "person_count": 0,
            "vehicle_count": 0,
            "car_count": 0,
            "bicycle_count": 0,
            "motorcycle_count": 0,
            "bus_count": 0,
            "truck_count": 0,
        }
        
        total_vegetation = {
            "vegetation_ratio": 0.0,
            "tree_count": 0,
            "grass_area_sqm": 0.0,
            "tree_health": 0.0,
        }
        
        for location_name, location_info in locations.items():
            detection = yolo_detector.detect(camera_info=location_info)
            detection["location"] = location_name
            all_detections.append(detection)
            
            summary = detection.get("summary", {})
            for key in total_summary:
                total_summary[key] += summary.get(key, 0)
            
            vegetation = detection.get("vegetation", {})
            total_vegetation["tree_count"] += vegetation.get("tree_count", 0)
            total_vegetation["grass_area_sqm"] += vegetation.get("grass_area_sqm", 0)
            total_vegetation["tree_health"] += vegetation.get("tree_health", 0)
        
        total_vegetation["vegetation_ratio"] = total_vegetation["tree_count"] / (len(locations) * 15) if len(locations) > 0 else 0.5
        total_vegetation["tree_health"] = total_vegetation["tree_health"] / len(locations) if len(locations) > 0 else 0.8
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "locations": all_detections,
            "summary": total_summary,
            "vegetation_total": total_vegetation,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/weather')
def get_weather():
    try:
        current_weather = weather_module.get_current_weather()
        weather_factors = weather_module.get_weather_impact_factors()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "current": current_weather,
            "impact_factors": weather_factors,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/weather/historical')
def get_historical_weather():
    try:
        historical = weather_module.get_historical_weather(hours=24)
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "hours": 24,
            "data": historical,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/carbon')
def get_carbon():
    try:
        camera_data = camera_simulator.get_all_cameras_data()
        summary = camera_data.get("summary", {})
        
        weather_data = weather_module.get_current_weather()
        weather_factors = weather_module.get_weather_impact_factors()
        
        detection_data = {
            "summary": {
                "car_count": summary.get("total_cars", 0),
                "person_count": summary.get("total_persons", 0),
                "bicycle_count": random.randint(5, 20),
                "motorcycle_count": random.randint(3, 15),
                "bus_count": random.randint(0, 5),
                "truck_count": random.randint(0, 3),
            },
            "vegetation": {
                "tree_count": summary.get("total_trees", 50),
                "grass_area_sqm": summary.get("total_grass_area_sqm", 500),
            }
        }
        
        carbon_result = carbon_calculator.calculate_from_detection_data(
            detection_data,
            weather_factors
        )
        
        carbon_calculator.add_real_time_data(carbon_result["net_carbon"])
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "carbon": carbon_result,
            "weather": weather_data,
            "detection": detection_data,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/carbon/historical')
def get_historical_carbon():
    try:
        historical = carbon_calculator.get_historical_data(hours=24)
        daily_summary = carbon_calculator.get_daily_summary()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "hours": 24,
            "historical_data": historical,
            "daily_summary": daily_summary,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/recommendations')
def get_recommendations():
    try:
        camera_data = camera_simulator.get_all_cameras_data()
        summary = camera_data.get("summary", {})
        weather_data = weather_module.get_current_weather()
        weather_factors = weather_module.get_weather_impact_factors()
        
        detection_data = {
            "summary": {
                "car_count": summary.get("total_cars", 0),
                "person_count": summary.get("total_persons", 0),
            }
        }
        
        carbon_result = carbon_calculator.calculate_from_detection_data(
            detection_data,
            weather_factors
        )
        
        recommendations = recommendation_engine.get_recommendations(
            carbon_data=carbon_result["net_carbon"],
            weather_data=weather_data,
            detection_data=detection_data,
            max_recommendations=6
        )
        
        daily_challenge = recommendation_engine.get_daily_challenge()
        carbon_tips = recommendation_engine.get_carbon_footprint_tips()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "recommendations": recommendations,
            "daily_challenge": daily_challenge,
            "carbon_tips": carbon_tips,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/dashboard')
def get_dashboard_data():
    try:
        camera_data = camera_simulator.get_all_cameras_data()
        weather_data = weather_module.get_current_weather()
        weather_factors = weather_module.get_weather_impact_factors()
        
        summary = camera_data.get("summary", {})
        
        detection_data = {
            "summary": {
                "car_count": summary.get("total_cars", 0),
                "person_count": summary.get("total_persons", 0),
                "bicycle_count": random.randint(5, 20),
                "motorcycle_count": random.randint(3, 15),
                "bus_count": random.randint(0, 5),
                "truck_count": random.randint(0, 3),
            },
            "vegetation": {
                "tree_count": summary.get("total_trees", 50),
                "grass_area_sqm": summary.get("total_grass_area_sqm", 500),
            }
        }
        
        carbon_result = carbon_calculator.calculate_from_detection_data(
            detection_data,
            weather_factors
        )
        
        recommendations = recommendation_engine.get_recommendations(
            carbon_data=carbon_result["net_carbon"],
            weather_data=weather_data,
            detection_data=detection_data,
            max_recommendations=5
        )
        
        daily_challenge = recommendation_engine.get_daily_challenge()
        historical_carbon = carbon_calculator.get_historical_data(hours=24)
        daily_summary = carbon_calculator.get_daily_summary()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            
            "status": {
                "net_carbon_kg": carbon_result["net_carbon"]["net_carbon_kg"],
                "absorption_kg": carbon_result["net_carbon"]["carbon_absorption_kg"],
                "emission_kg": carbon_result["net_carbon"]["carbon_emission_kg"],
                "is_positive": carbon_result["net_carbon"]["is_positive"],
                "status": carbon_result["net_carbon"]["status"],
                "level": carbon_result["net_carbon"]["level"],
            },
            
            "detection": {
                "person_count": detection_data["summary"]["person_count"],
                "car_count": detection_data["summary"]["car_count"],
                "bicycle_count": detection_data["summary"]["bicycle_count"],
                "motorcycle_count": detection_data["summary"]["motorcycle_count"],
                "tree_count": detection_data["vegetation"]["tree_count"],
                "grass_area_sqm": detection_data["vegetation"]["grass_area_sqm"],
            },
            
            "weather": {
                "temperature": weather_data["temperature"],
                "humidity": weather_data["humidity"],
                "wind_speed": weather_data["wind_speed"],
                "condition": weather_data["condition"],
                "icon": weather_data["icon"],
                "sunlight_intensity": weather_data["sunlight_intensity"],
                "aqi": weather_data["air_quality_index"],
            },
            
            "cameras": camera_data.get("cameras", []),
            
            "recommendations": recommendations["recommendations"],
            "recommendations_summary": recommendations["summary"],
            
            "daily_challenge": daily_challenge,
            
            "historical": {
                "hours": 24,
                "data": historical_carbon,
                "daily_summary": daily_summary,
            },
            
            "stats": {
                "equivalent_trees": carbon_result["net_carbon"].get("equivalent_trees", 0),
                "equivalent_cars": carbon_result["net_carbon"].get("equivalent_cars", 0),
                "camera_count": summary.get("camera_count", 0),
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/weather/changchun_april')
def get_changchun_april_info():
    try:
        weather_data = weather_module.get_current_weather()
        changchun_tips = recommendation_engine.get_changchun_april_specific_tips()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "weather_data": weather_data,
            "changchun_specific": changchun_tips,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/weather/alerts')
def get_weather_alerts():
    try:
        weather_data = weather_module.get_current_weather()
        environment_alerts = weather_data.get("environment_alerts", {})
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "weather": {
                "temperature": weather_data.get("temperature"),
                "wind_speed": weather_data.get("wind_speed"),
                "wind_level": weather_data.get("wind_level"),
                "wind_level_name": weather_data.get("wind_level_name"),
                "aqi": weather_data.get("air_quality_index"),
                "aqi_level": weather_data.get("air_quality_level"),
                "is_high_wind": weather_data.get("is_high_wind"),
                "is_dust_storm": weather_data.get("is_dust_storm"),
                "is_cold_snap": weather_data.get("is_cold_snap"),
            },
            "alerts": environment_alerts,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Not found",
        "message": "The requested resource was not found",
        "timestamp": datetime.now().isoformat()
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "Internal server error",
        "message": str(error),
        "timestamp": datetime.now().isoformat()
    }), 500

if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    
    print("=" * 60)
    print("城市绿肺 - 社区碳汇实时监测系统")
    print("=" * 60)
    print("\n系统组件:")
    print("  [OK] 摄像头数据采集模块")
    print("  [OK] YOLO目标检测模块")
    print("  [OK] 气象数据获取模块")
    print("  [OK] 碳汇计算模块")
    print("  [OK] 环保建议推荐模块")
    print("  [OK] 数字孪生可视化前端")
    print("\nAPI接口:")
    print("  GET /api/status        - 系统状态")
    print("  GET /api/cameras       - 所有摄像头数据")
    print("  GET /api/detection     - 目标检测数据")
    print("  GET /api/weather       - 实时气象数据")
    print("  GET /api/weather/historical - 历史气象数据")
    print("  GET /api/weather/changchun_april - 长春4月特定信息")
    print("  GET /api/weather/alerts - 天气警报")
    print("  GET /api/carbon        - 碳汇计算结果")
    print("  GET /api/recommendations - 环保行为建议")
    print("  GET /api/dashboard     - 仪表盘聚合数据")
    print("\n增强功能:")
    print("  ✓ 长春4月特定气候模拟")
    print("  ✓ 大风天气智能识别 (风速 >= 8.0 m/s 或 风力 >= 5级)")
    print("  ✓ 空气质量智能判断 (AQI > 100)")
    print("  ✓ 沙尘天气特殊处理")
    print("  ✓ 倒春寒天气提醒")
    print("  ✓ 防风固沙植物科普建议")
    print("  ✓ 减少扬尘环保建议")
    print("\n启动服务...")
    print("访问地址: http://localhost:5000")
    print("=" * 60)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
