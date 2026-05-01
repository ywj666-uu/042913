from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from datetime import datetime
import random
import sys

from data_collection import CameraSimulator
from detection import YOLODetector
from weather import WeatherModule
from carbon import CarbonCalculator
from recommendation import RecommendationEngine

from ecology import WindWhisperer, VerticalForestMonitor
from governance import SandboxGame, CarbonBank, NeighborhoodNetwork

app = Flask(__name__)
CORS(app)

camera_simulator = CameraSimulator()
yolo_detector = YOLODetector(use_mock=True)
weather_module = WeatherModule(use_mock=True)
carbon_calculator = CarbonCalculator()
recommendation_engine = RecommendationEngine()

wind_whisperer = WindWhisperer()
vertical_forest = VerticalForestMonitor()
sandbox_game = SandboxGame()
carbon_bank = CarbonBank()
neighborhood_network = NeighborhoodNetwork()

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

@app.route('/api/ecology/wind-whisperer/status')
def get_wind_whisperer_status():
    try:
        weather_data = weather_module.get_current_weather()
        wind_info = {
            "speed": weather_data.get("wind_speed", 0),
            "level": weather_data.get("wind_level", 0),
            "direction": weather_data.get("wind_level_name", "未知"),
            "is_high_wind": weather_data.get("is_high_wind", False),
        }
        
        analysis = wind_whisperer.analyze_current_state(
            wind_data={"speed": wind_info["speed"], "direction": "NW", "level": wind_info["level"]}
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "module_name": "风语者 - 社区防风林动态补植算法",
            "current_wind_conditions": wind_info,
            "community_analysis": analysis,
            "summary": wind_whisperer.get_summary(),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ecology/wind-whisperer/simulate', methods=['POST'])
def simulate_planting():
    try:
        data = request.json or {}
        planting_plan = data.get("planting_plan", [])
        
        if not planting_plan:
            analysis = wind_whisperer.analyze_current_state()
            planting_plan = analysis.get("priority_actions", [])[:3]
        
        simulation = wind_whisperer.simulate_planting_scenario(planting_plan=planting_plan)
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "planting_plan": planting_plan,
            "simulation_result": simulation,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ecology/vertical-forest/current')
def get_vertical_forest_current():
    try:
        current = vertical_forest.get_current_readings()
        display = vertical_forest.get_real_time_efficiency_display()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "module_name": "呼吸之间 - 垂直森林监测屏",
            "monitoring_points": current.get("monitoring_points", {}),
            "overall_statistics": current.get("overall_statistics", {}),
            "alerts": current.get("alerts", []),
            "efficiency_display": display,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ecology/vertical-forest/zone/<zone_id>')
def get_zone_dust_retention(zone_id):
    try:
        species = request.args.get('species', 'poplar')
        efficiency = vertical_forest.calculate_zone_dust_retention(
            zone_id=zone_id,
            tree_species=species
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "zone_id": zone_id,
            "dust_retention_analysis": efficiency,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/sandbox/levels')
def get_game_levels():
    try:
        levels = sandbox_game.get_available_levels()
        summary = sandbox_game.get_summary()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "module_name": "沙盘推演 - 扬尘溯源治理游戏",
            "available_levels": levels,
            "game_info": summary.get("game_info", {}),
            "educational_objectives": summary.get("educational_objectives", []),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/sandbox/start', methods=['POST'])
def start_game():
    try:
        data = request.json or {}
        level_id = data.get('level_id')
        player_id = data.get('player_id', 'community_player')
        
        session = sandbox_game.start_game(level_id=level_id, player_id=player_id)
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "session_info": session,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/carbon-bank/status')
def get_bank_status():
    try:
        summary = carbon_bank.get_summary()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "module_name": "碳汇银行 - 跨期置换协议",
            "bank_info": summary.get("bank_info", {}),
            "statistics": summary.get("statistics", {}),
            "emergency_inventory": summary.get("emergency_inventory", {}),
            "community_pool": summary.get("community_pool", {}),
            "cross_period_exchange_protocol": summary.get("cross_period_exchange_protocol", {}),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/carbon-bank/account/<user_id>')
def get_account(user_id):
    try:
        balance = carbon_bank.get_balance(user_id=user_id)
        history = carbon_bank.get_transaction_history(user_id=user_id, limit=10)
        loans = carbon_bank.get_loans(user_id=user_id)
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "balance": balance,
            "recent_transactions": history,
            "loans": loans,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/carbon-bank/earn', methods=['POST'])
def earn_points():
    try:
        data = request.json or {}
        user_id = data.get('user_id', 'resident_001')
        amount = data.get('amount_ccp', 10.0)
        activity_type = data.get('activity_type', 'eco_action')
        description = data.get('description')
        
        result = carbon_bank.earn_points(
            amount_ccp=amount,
            user_id=user_id,
            activity_type=activity_type,
            activity_description=description
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "result": result,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/carbon-bank/purchase', methods=['POST'])
def purchase_item():
    try:
        data = request.json or {}
        user_id = data.get('user_id', 'resident_001')
        item_id = data.get('item_id')
        quantity = data.get('quantity', 1)
        
        result = carbon_bank.purchase_emergency_item(
            item_id=item_id,
            quantity=quantity,
            user_id=user_id
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "result": result,
            "available_items": carbon_bank.get_emergency_items(),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/neighborhood-network/status')
def get_network_status():
    try:
        summary = neighborhood_network.get_summary()
        alert_level = neighborhood_network.get_current_alert_level()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "module_name": "邻里共生网 - 互助响应机制",
            "current_alert_level": alert_level,
            "network_summary": summary,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/neighborhood-network/residents')
def get_residents():
    try:
        block = request.args.get('block')
        skill = request.args.get('skill')
        role = request.args.get('role')
        available_only = request.args.get('available_only', 'false').lower() == 'true'
        
        residents = neighborhood_network.get_residents(
            block=block,
            skill=skill,
            role=role,
            available_only=available_only
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "count": len(residents),
            "residents": residents,
            "roles_definition": neighborhood_network.get_roles_definition(),
            "aid_types": neighborhood_network.get_aid_types(),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/neighborhood-network/requests')
def get_aid_requests():
    try:
        status = request.args.get('status')
        block = request.args.get('block')
        requester_id = request.args.get('requester_id')
        
        requests = neighborhood_network.get_aid_requests(
            status=status,
            block=block,
            requester_id=requester_id
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "count": len(requests),
            "requests": requests,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/neighborhood-network/request/create', methods=['POST'])
def create_request():
    try:
        data = request.json or {}
        requester_id = data.get('requester_id')
        aid_type = data.get('aid_type')
        description = data.get('description')
        priority = data.get('priority', 'medium')
        
        result = neighborhood_network.create_aid_request(
            requester_id=requester_id,
            aid_type=aid_type,
            description=description,
            priority=priority
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "result": result,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/governance/neighborhood-network/alert/set', methods=['POST'])
def set_alert_level():
    try:
        data = request.json or {}
        level = data.get('level', 0)
        reason = data.get('reason', '系统触发')
        triggered_by = data.get('triggered_by', 'system')
        
        result = neighborhood_network.set_alert_level(
            level=level,
            reason=reason,
            triggered_by=triggered_by
        )
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "result": result,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/smart-governance/dashboard')
def get_smart_governance_dashboard():
    try:
        weather_data = weather_module.get_current_weather()
        is_high_risk = weather_data.get("is_high_wind", False) or weather_data.get("is_dust_storm", False)
        
        wind_status = wind_whisperer.get_summary()
        forest_display = vertical_forest.get_real_time_efficiency_display()
        bank_status = carbon_bank.get_summary()
        network_status = neighborhood_network.get_summary()
        alert_level = neighborhood_network.get_current_alert_level()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "system_name": "城市绿肺 - 智慧治理系统",
            "core_concepts": {
                "climate_adaptive_design": "气候适应性设计",
                "behavioral_economics": "行为生态经济学",
            },
            "current_status": {
                "weather_risk_level": "high" if is_high_risk else "normal",
                "is_high_wind": weather_data.get("is_high_wind", False),
                "is_dust_storm": weather_data.get("is_dust_storm", False),
                "is_cold_snap": weather_data.get("is_cold_snap", False),
                "neighborhood_alert_level": alert_level.get("level_name", "正常"),
            },
            "modules": {
                "wind_whisperer": {
                    "name": "风语者 - 防风林动态补植算法",
                    "status": wind_status,
                },
                "vertical_forest": {
                    "name": "呼吸之间 - 垂直森林监测屏",
                    "efficiency_display": forest_display,
                },
                "sandbox_game": {
                    "name": "沙盘推演 - 扬尘溯源治理游戏",
                    "info": sandbox_game.get_summary().get("game_info", {}),
                },
                "carbon_bank": {
                    "name": "碳汇银行 - 跨期置换协议",
                    "status": bank_status.get("statistics", {}),
                },
                "neighborhood_network": {
                    "name": "邻里共生网 - 互助响应机制",
                    "status": network_status.get("community_overview", {}),
                },
            },
            "system_architecture": {
                "description": "集生态修复、社区互助与生存韧性于一体的智慧治理方案",
                "pillars": [
                    {
                        "name": "生态修复",
                        "modules": ["风语者 (防风林动态补植)", "呼吸之间 (垂直森林监测)"]
                    },
                    {
                        "name": "社区治理",
                        "modules": ["沙盘推演 (扬尘溯源游戏)", "碳汇银行 (跨期置换)", "邻里共生网 (互助响应)"]
                    },
                    {
                        "name": "生存韧性",
                        "modules": ["警报分级响应", "应急物资储备", "社区互助机制"]
                    },
                ],
            },
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    
    print("=" * 80)
    print("城市绿肺 - 基于气候适应性设计与行为生态经济学的智慧治理系统")
    print("=" * 80)
    print("\n系统组件:")
    print("  [OK] 摄像头数据采集模块")
    print("  [OK] YOLO目标检测模块")
    print("  [OK] 气象数据获取模块")
    print("  [OK] 碳汇计算模块")
    print("  [OK] 环保建议推荐模块")
    print("  [OK] 数字孪生可视化前端")
    print("\n  [OK] 风语者 - 社区防风林动态补植算法 (生态修复)")
    print("  [OK] 呼吸之间 - 垂直森林监测屏 (生态修复)")
    print("  [OK] 沙盘推演 - 扬尘溯源治理游戏 (社区治理)")
    print("  [OK] 碳汇银行 - 跨期置换协议 (社区治理)")
    print("  [OK] 邻里共生网 - 互助响应机制 (社区治理)")
    
    print("\n核心设计理念:")
    print("  ★ 气候适应性设计 (Climate-Adaptive Design)")
    print("    - 风语者算法: 基于流体力学的动态防风林补植")
    print("    - 呼吸之间: 实时滞尘效率监测与反馈")
    print("    - 地域性优先: 长春4月特定气候权重最高")
    print("  ★ 行为生态经济学 (Behavioral Economics)")
    print("    - 沙盘推演: 游戏化环保教育")
    print("    - 碳汇银行: 积分与应急物资跨期置换")
    print("    - 邻里共生: 社会声誉与互助激励机制")
    
    print("\n基础API接口:")
    print("  GET /api/status        - 系统状态")
    print("  GET /api/cameras       - 所有摄像头数据")
    print("  GET /api/detection     - 目标检测数据")
    print("  GET /api/weather       - 实时气象数据")
    print("  GET /api/carbon        - 碳汇计算结果")
    print("  GET /api/recommendations - 环保行为建议")
    print("  GET /api/dashboard     - 仪表盘聚合数据")
    
    print("\n生态修复模块 API:")
    print("  GET  /api/ecology/wind-whisperer/status    - 风语者状态")
    print("  POST /api/ecology/wind-whisperer/simulate  - 种植方案模拟")
    print("  GET  /api/ecology/vertical-forest/current   - 垂直森林实时数据")
    print("  GET  /api/ecology/vertical-forest/zone/<id> - 区域滞尘效率分析")
    
    print("\n社区治理模块 API:")
    print("  GET  /api/governance/sandbox/levels         - 游戏关卡列表")
    print("  POST /api/governance/sandbox/start          - 开始游戏")
    print("  GET  /api/governance/carbon-bank/status     - 碳汇银行状态")
    print("  GET  /api/governance/carbon-bank/account/<id> - 账户信息")
    print("  POST /api/governance/carbon-bank/earn       - 获得积分")
    print("  POST /api/governance/carbon-bank/purchase   - 购置应急物资")
    print("  GET  /api/governance/neighborhood-network/status - 邻里网状态")
    print("  GET  /api/governance/neighborhood-network/residents - 居民列表")
    print("  GET  /api/governance/neighborhood-network/requests  - 互助请求列表")
    print("  POST /api/governance/neighborhood-network/request/create - 创建求助")
    print("  POST /api/governance/neighborhood-network/alert/set   - 设置警报级别")
    
    print("\n智慧治理总览:")
    print("  GET  /api/smart-governance/dashboard        - 系统总览")
    
    print("\n增强功能:")
    print("  ✓ 长春4月特定气候模拟")
    print("  ✓ 大风天气智能识别 (风速 >= 8.0 m/s 或 风力 >= 5级)")
    print("  ✓ 空气质量智能判断 (AQI > 100)")
    print("  ✓ 地域性气候风险优先于通用逻辑")
    print("  ✓ 必选项强制推荐 (veg_005, veg_006 大风天必选)")
    print("  ✓ 流体力学防风林动态补植算法")
    print("  ✓ 实时滞尘效率监测与垂直森林屏")
    print("  ✓ AR扬尘溯源治理游戏")
    print("  ✓ 碳汇积分与应急物资跨期置换")
    print("  ✓ 极端天气邻里互助响应机制")
    
    print("\n系统定位转变:")
    print("  【从】通用的环保计算器")
    print("  【到】懂长春的环保管家")
    print("  【升维】集生态修复、社区互助与生存韧性于一体的智慧治理方案")
    
    print("\n启动服务...")
    print("访问地址: http://localhost:5000")
    print("=" * 80)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
