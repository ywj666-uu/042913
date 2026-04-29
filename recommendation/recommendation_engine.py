from datetime import datetime
from typing import Dict, Any, List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ENVIRONMENT_RULES


class RecommendationEngine:
    MANDATORY_RECOMMENDATIONS = [
        "veg_005",  # 认识防风固沙植物
        "veg_006",  # 减少扬尘，保持清洁
    ]
    
    def __init__(self):
        self._base_recommendations = {
            "transportation": [
                {
                    "id": "transit_001",
                    "title": "选择公共交通出行",
                    "description": "乘坐公交车、地铁等公共交通工具可以显著减少碳排放。",
                    "impact": "high",
                    "carbon_reduction_kg_per_trip": 2.5,
                    "tags": ["交通", "出行", "减排"],
                    "condition": {"car_count_threshold": 5, "time_rush": [7, 9, 17, 19]},
                    "weather_sensitive": False,
                },
                {
                    "id": "transit_002",
                    "title": "骑行或步行",
                    "description": "短距离出行选择骑行或步行，零碳排放还能锻炼身体。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_trip": 0.8,
                    "tags": ["环保", "健康", "低碳"],
                    "condition": {"distance_km_threshold": 3, "weather_favorable": True},
                    "weather_sensitive": True,
                    "wind_sensitive": True,
                    "aqi_sensitive": True,
                    "temperature_sensitive": True,
                },
                {
                    "id": "transit_003",
                    "title": "拼车出行",
                    "description": "与邻居或同事拼车，共享出行减少车辆数量。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_trip": 1.5,
                    "tags": ["社交", "经济", "减排"],
                    "condition": {"peak_hours": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "transit_004",
                    "title": "使用新能源汽车",
                    "description": "考虑购买或租赁新能源汽车，减少尾气排放。",
                    "impact": "high",
                    "carbon_reduction_kg_per_year": 2000,
                    "tags": ["科技", "投资", "长期"],
                    "condition": {"long_term": True},
                    "weather_sensitive": False,
                },
            ],
            "vegetation": [
                {
                    "id": "veg_001",
                    "title": "种植绿色植物",
                    "description": "在阳台或窗台种植绿植，增加社区植被覆盖率。",
                    "impact": "low",
                    "carbon_reduction_kg_per_year": 5,
                    "tags": ["家庭", "绿化", "美观"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "veg_002",
                    "title": "参与社区植树活动",
                    "description": "加入社区植树计划，每种植一棵树每年可吸收约21kg CO₂。",
                    "impact": "high",
                    "carbon_reduction_kg_per_tree": 21.77,
                    "tags": ["社区", "公益", "长期"],
                    "condition": {"spring_or_autumn": True},
                    "weather_sensitive": True,
                },
                {
                    "id": "veg_003",
                    "title": "保护现有绿化",
                    "description": "爱护社区内的树木和草坪，不随意践踏或破坏植被。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 15,
                    "tags": ["文明", "责任", "日常"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "veg_004",
                    "title": "垂直绿化",
                    "description": "支持社区进行垂直绿化建设，增加绿化面积。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 30,
                    "tags": ["创新", "社区", "美观"],
                    "condition": {"high_density": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "veg_005",
                    "title": "认识防风固沙植物",
                    "description": "了解杨树、沙棘、柠条等防风固沙植物，它们能有效减少沙尘天气影响。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 25,
                    "tags": ["科普", "绿化", "防风"],
                    "condition": {"changchun_april": True},
                    "weather_sensitive": False,
                    "category_priority": "high",
                },
                {
                    "id": "veg_006",
                    "title": "减少扬尘，保持清洁",
                    "description": "大风天气及时关闭门窗，保持地面湿润减少扬尘，保护呼吸健康。",
                    "impact": "low",
                    "carbon_reduction_kg_per_year": 3,
                    "tags": ["健康", "清洁", "防尘"],
                    "condition": {"high_wind_or_dust": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "veg_007",
                    "title": "支持农田防护林建设",
                    "description": "农田防护林可以有效降低风速，减少土壤风蚀，改善田间小气候。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 20,
                    "tags": ["农业", "生态", "长期"],
                    "condition": {"changchun_april": True},
                    "weather_sensitive": False,
                },
            ],
            "energy": [
                {
                    "id": "energy_001",
                    "title": "节约用电",
                    "description": "离开房间时关闭灯光和电器，使用节能灯具。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 15,
                    "tags": ["家庭", "经济", "日常"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "energy_002",
                    "title": "使用太阳能",
                    "description": "考虑安装太阳能热水器或光伏发电系统。",
                    "impact": "high",
                    "carbon_reduction_kg_per_year": 500,
                    "tags": ["科技", "投资", "长期"],
                    "condition": {"long_term": True, "good_sunlight": True},
                    "weather_sensitive": True,
                },
                {
                    "id": "energy_003",
                    "title": "合理设置空调温度",
                    "description": "夏季空调温度不低于26°C，冬季不高于20°C。倒春寒季节注意保暖但避免过度采暖。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 10,
                    "tags": ["舒适", "经济", "日常"],
                    "condition": {"extreme_temperature": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "energy_004",
                    "title": "使用节能家电",
                    "description": "选购一级能效家电，减少能源消耗。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 100,
                    "tags": ["家庭", "投资", "长期"],
                    "condition": {"shopping": True},
                    "weather_sensitive": False,
                },
            ],
            "waste": [
                {
                    "id": "waste_001",
                    "title": "垃圾分类",
                    "description": "正确进行垃圾分类，可回收物再利用减少碳排放。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 8,
                    "tags": ["文明", "责任", "日常"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "waste_002",
                    "title": "减少一次性用品",
                    "description": "使用可重复使用的购物袋、水杯和餐具。",
                    "impact": "low",
                    "carbon_reduction_kg_per_month": 3,
                    "tags": ["环保", "经济", "日常"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "waste_003",
                    "title": "厨余堆肥",
                    "description": "将厨余垃圾进行堆肥处理，用于社区绿化。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 5,
                    "tags": ["有机", "循环", "社区"],
                    "condition": {"has_garden": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "waste_004",
                    "title": "电子废弃物回收",
                    "description": "将废旧电子产品送至指定回收点，避免污染。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 20,
                    "tags": ["环保", "责任", "定期"],
                    "condition": {"has_electronic_waste": True},
                    "weather_sensitive": False,
                },
            ],
            "lifestyle": [
                {
                    "id": "life_001",
                    "title": "减少肉类消费",
                    "description": "每周尝试1-2天素食日，肉类生产碳排放较高。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 12,
                    "tags": ["健康", "饮食", "个人"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "life_002",
                    "title": "节约用水",
                    "description": "随手关闭水龙头，缩短淋浴时间，收集雨水浇花。",
                    "impact": "low",
                    "carbon_reduction_kg_per_month": 4,
                    "tags": ["经济", "日常", "责任"],
                    "condition": {},
                    "weather_sensitive": False,
                },
                {
                    "id": "life_003",
                    "title": "线上办公/学习",
                    "description": "适合远程的工作或学习选择线上，减少通勤碳排放。",
                    "impact": "high",
                    "carbon_reduction_kg_per_week": 15,
                    "tags": ["科技", "效率", "灵活"],
                    "condition": {"work_from_home_possible": True},
                    "weather_sensitive": True,
                    "alternative_for_bad_weather": True,
                },
                {
                    "id": "life_004",
                    "title": "共享经济",
                    "description": "使用共享汽车、共享单车、共享充电宝等服务。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 8,
                    "tags": ["经济", "便利", "现代"],
                    "condition": {},
                    "weather_sensitive": False,
                },
            ],
            "indoor_activities": [
                {
                    "id": "indoor_001",
                    "title": "室内绿植养护",
                    "description": "大风或沙尘天气适合在家养护绿植，学习植物养护知识。",
                    "impact": "low",
                    "carbon_reduction_kg_per_year": 5,
                    "tags": ["室内", "绿化", "休闲"],
                    "condition": {"bad_weather": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "indoor_002",
                    "title": "环保知识学习",
                    "description": "利用室内时间学习环保知识，了解碳达峰碳中和理念。",
                    "impact": "low",
                    "carbon_reduction_kg_per_year": 2,
                    "tags": ["学习", "科普", "环保"],
                    "condition": {"bad_weather": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "indoor_003",
                    "title": "家庭环保改造规划",
                    "description": "规划家庭节能改造，如更换节能灯泡、检查门窗密封性等。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 20,
                    "tags": ["家庭", "节能", "规划"],
                    "condition": {"bad_weather": True},
                    "weather_sensitive": False,
                },
                {
                    "id": "indoor_004",
                    "title": "阅读环保书籍",
                    "description": "阅读《寂静的春天》《瓦尔登湖》等环保经典著作。",
                    "impact": "low",
                    "carbon_reduction_kg_per_year": 1,
                    "tags": ["阅读", "文化", "环保"],
                    "condition": {"bad_weather": True},
                    "weather_sensitive": False,
                },
            ],
        }

    def _analyze_weather_conditions(self, weather_data: Dict[str, Any]) -> Dict[str, Any]:
        if not weather_data:
            return {
                "reduce_outdoor_activities": False,
                "alternative_recommendations": [],
                "alerts": [],
                "is_changchun_april": False,
                "is_high_wind": False,
                "is_poor_aqi": False,
                "is_low_temp": False,
                "is_dust_storm": False,
                "is_cold_snap": False,
            }
        
        environment_alerts = weather_data.get("environment_alerts", {})
        
        wind_speed = weather_data.get("wind_speed", 0)
        wind_level = weather_data.get("wind_level", 0)
        aqi = weather_data.get("air_quality_index", 50)
        temperature = weather_data.get("temperature", 20)
        
        is_high_wind = wind_speed >= 8.0 or wind_level >= 5
        is_poor_aqi = aqi > 100
        is_low_temp = temperature < 0
        is_dust_storm = weather_data.get("is_dust_storm", False)
        is_cold_snap = weather_data.get("is_cold_snap", False)
        is_changchun_april = weather_data.get("is_changchun_april", False)
        
        reduce_outdoor = environment_alerts.get("reduce_outdoor_activities", False) or \
                         is_high_wind or is_poor_aqi or is_dust_storm
        
        alternative_recs = environment_alerts.get("alternative_recommendations", [])
        if reduce_outdoor and not alternative_recs:
            alternative_recs = ["public_transport", "indoor_activities"]
        
        alerts = []
        
        if is_high_wind:
            wind_level_name = weather_data.get("wind_level_name", "大风")
            alerts.append({
                "type": "high_wind",
                "message": f"当前风速较大（{wind_speed} m/s，{wind_level_name}），建议减少户外活动。",
                "severity": "warning" if wind_level < 7 else "high",
            })
        
        if is_poor_aqi:
            aqi_level = weather_data.get("air_quality_level", "轻度污染")
            alerts.append({
                "type": "poor_air_quality",
                "message": f"当前空气质量不佳（AQI: {aqi}，{aqi_level}），建议减少户外活动。",
                "severity": "warning" if aqi <= 150 else "high" if aqi <= 200 else "critical",
            })
        
        if is_dust_storm:
            alerts.append({
                "type": "dust_storm",
                "message": "当前为沙尘天气，建议避免户外活动，关闭门窗。",
                "severity": "high",
            })
        
        if is_low_temp:
            alerts.append({
                "type": "low_temperature",
                "message": f"当前气温较低（{temperature}°C），请注意保暖，减少户外骑行。",
                "severity": "warning",
            })
        
        if is_cold_snap:
            alerts.append({
                "type": "cold_snap",
                "message": "近期有倒春寒天气，气温波动较大，请注意保暖。",
                "severity": "warning",
            })
        
        return {
            "reduce_outdoor_activities": reduce_outdoor,
            "alternative_recommendations": alternative_recs,
            "alerts": alerts,
            "is_changchun_april": is_changchun_april,
            "is_high_wind": is_high_wind,
            "is_poor_aqi": is_poor_aqi,
            "is_low_temp": is_low_temp,
            "is_dust_storm": is_dust_storm,
            "is_cold_snap": is_cold_snap,
            "wind_speed": wind_speed,
            "wind_level": wind_level,
            "aqi": aqi,
            "temperature": temperature,
        }

    def get_recommendations(
        self,
        carbon_data: Dict[str, Any],
        weather_data: Dict[str, Any] = None,
        detection_data: Dict[str, Any] = None,
        max_recommendations: int = 6
    ) -> Dict[str, Any]:
        weather_analysis = self._analyze_weather_conditions(weather_data)
        
        context = self._analyze_context(carbon_data, weather_data, detection_data, weather_analysis)
        
        selected_recommendations = self._select_recommendations(context, weather_analysis, max_recommendations)
        
        personalized = self._personalize_recommendations(selected_recommendations, context, weather_analysis)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "context": context,
            "weather_analysis": weather_analysis,
            "recommendations": personalized,
            "summary": {
                "total_recommendations": len(personalized),
                "high_impact_count": sum(1 for r in personalized if r["impact"] == "high"),
                "medium_impact_count": sum(1 for r in personalized if r["impact"] == "medium"),
                "low_impact_count": sum(1 for r in personalized if r["impact"] == "low"),
                "estimated_daily_reduction_kg": round(sum(r.get("estimated_reduction_kg", 0) for r in personalized), 2),
                "reduce_outdoor_activities": weather_analysis.get("reduce_outdoor_activities", False),
            }
        }

    def _analyze_context(
        self,
        carbon_data: Dict[str, Any],
        weather_data: Dict[str, Any],
        detection_data: Dict[str, Any],
        weather_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        now = datetime.now()
        hour = now.hour
        month = now.month
        
        net_carbon = carbon_data.get("net_carbon_kg", 0) if carbon_data else 0
        is_carbon_source = net_carbon < 0
        
        detection_summary = detection_data.get("summary", {}) if detection_data else {}
        car_count = detection_summary.get("car_count", 0)
        person_count = detection_summary.get("person_count", 0)
        
        weather = weather_data or {}
        temperature = weather.get("temperature", 20)
        precipitation = weather.get("precipitation", 0)
        sunlight = weather.get("sunlight_intensity", 50)
        wind_speed = weather.get("wind_speed", 3)
        
        is_rush_hour = (7 <= hour <= 9) or (17 <= hour <= 19)
        is_spring = 3 <= month <= 5
        is_autumn = 9 <= month <= 11
        is_extreme_temp = temperature < 0 or temperature > 32
        is_good_weather = precipitation == 0 and wind_speed < 8 and not weather_analysis.get("is_poor_aqi", False)
        
        is_changchun_april = weather_analysis.get("is_changchun_april", False)
        is_high_wind_or_dust = weather_analysis.get("is_high_wind", False) or weather_analysis.get("is_dust_storm", False)
        
        context = {
            "hour": hour,
            "month": month,
            "is_weekday": now.weekday() < 5,
            "is_rush_hour": is_rush_hour,
            "is_spring_or_autumn": is_spring or is_autumn,
            "is_extreme_temp": is_extreme_temp,
            "is_good_weather": is_good_weather,
            "is_changchun_april": is_changchun_april,
            "is_high_wind_or_dust": is_high_wind_or_dust,
            
            "carbon_status": {
                "net_carbon_kg": net_carbon,
                "is_carbon_source": is_carbon_source,
                "severity": "high" if abs(net_carbon) > 10 else "medium" if abs(net_carbon) > 5 else "low",
            },
            
            "traffic": {
                "car_count": car_count,
                "person_count": person_count,
                "high_traffic": car_count > 10,
            },
            
            "weather": {
                "temperature": temperature,
                "precipitation": precipitation,
                "sunlight": sunlight,
                "wind_speed": wind_speed,
                "good_for_outdoor": is_good_weather and 10 <= temperature <= 25,
            },
        }
        
        return context

    def _select_recommendations(
        self,
        context: Dict[str, Any],
        weather_analysis: Dict[str, Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        all_recommendations = []
        used_ids = set()
        
        is_changchun_april = context.get("is_changchun_april", False)
        is_high_wind = weather_analysis.get("is_high_wind", False)
        is_dust_storm = weather_analysis.get("is_dust_storm", False)
        is_high_risk = is_changchun_april and (is_high_wind or is_dust_storm)
        
        reduce_outdoor = weather_analysis.get("reduce_outdoor_activities", False)
        carbon_status = context.get("carbon_status", {})
        is_carbon_source = carbon_status.get("is_carbon_source", False)
        severity = carbon_status.get("severity", "low")
        
        traffic = context.get("traffic", {})
        high_traffic = traffic.get("high_traffic", False)
        is_rush_hour = context.get("is_rush_hour", False)
        
        weather = context.get("weather", {})
        good_for_outdoor = weather.get("good_for_outdoor", False)
        is_extreme_temp = context.get("is_extreme_temp", False)
        is_spring_or_autumn = context.get("is_spring_or_autumn", False)
        
        if is_high_risk:
            for rec_id in self.MANDATORY_RECOMMENDATIONS:
                if len(all_recommendations) >= max_count:
                    break
                rec = self._find_recommendation_by_id(rec_id)
                if rec:
                    all_recommendations.append({
                        **rec,
                        "category": "vegetation",
                        "_is_mandatory": True,
                    })
                    used_ids.add(rec_id)
        
        priorities = []
        
        if is_high_risk:
            priorities.extend(["vegetation", "indoor_activities", "transportation", "energy"])
        elif reduce_outdoor:
            priorities.extend(["transportation", "indoor_activities", "energy"])
            if is_changchun_april:
                priorities.insert(2, "vegetation")
        elif is_carbon_source:
            if severity == "high":
                priorities.extend(["transportation", "energy", "lifestyle"])
            else:
                priorities.extend(["transportation", "lifestyle", "vegetation"])
        else:
            if is_changchun_april:
                priorities.extend(["vegetation", "lifestyle", "transportation"])
            else:
                priorities.extend(["vegetation", "lifestyle", "waste"])
        
        if not is_high_risk:
            if high_traffic or is_rush_hour:
                if "transportation" not in priorities[:2]:
                    priorities.insert(0, "transportation")
            
            if is_extreme_temp:
                if "energy" not in priorities[:3]:
                    priorities.append("energy")
            
            if is_spring_or_autumn and good_for_outdoor and not reduce_outdoor:
                if "vegetation" not in priorities[:2]:
                    priorities.insert(1, "vegetation")
        
        for category in priorities:
            if len(all_recommendations) >= max_count:
                break
            
            recommendations = self._base_recommendations.get(category, [])
            for rec in recommendations:
                if rec["id"] not in used_ids:
                    if self._should_include_recommendation(rec, context, weather_analysis, is_high_risk):
                        all_recommendations.append({
                            **rec,
                            "category": category
                        })
                        used_ids.add(rec["id"])
                        if len(all_recommendations) >= max_count:
                            break
        
        for category, recommendations in self._base_recommendations.items():
            if len(all_recommendations) >= max_count:
                break
            for rec in recommendations:
                if rec["id"] not in used_ids:
                    if self._should_include_recommendation(rec, context, weather_analysis, is_high_risk):
                        all_recommendations.append({
                            **rec,
                            "category": category
                        })
                        used_ids.add(rec["id"])
                        if len(all_recommendations) >= max_count:
                            break
        
        return all_recommendations[:max_count]
    
    def _find_recommendation_by_id(self, rec_id: str) -> Optional[Dict[str, Any]]:
        for category, recommendations in self._base_recommendations.items():
            for rec in recommendations:
                if rec["id"] == rec_id:
                    return rec
        return None

    def _should_include_recommendation(
        self,
        rec: Dict[str, Any],
        context: Dict[str, Any],
        weather_analysis: Dict[str, Any],
        is_high_risk: bool = False
    ) -> bool:
        condition = rec.get("condition", {})
        weather_sensitive = rec.get("weather_sensitive", False)
        category_priority = rec.get("category_priority", None)
        
        if rec["id"] in self.MANDATORY_RECOMMENDATIONS:
            if is_high_risk:
                return True
        
        if category_priority == "high" and is_high_risk:
            return True
        
        if "changchun_april" in condition:
            if condition["changchun_april"] and not context.get("is_changchun_april", False):
                if is_high_risk:
                    pass
                else:
                    return False
        
        if "high_wind_or_dust" in condition:
            if condition["high_wind_or_dust"] and not context.get("is_high_wind_or_dust", False):
                if is_high_risk:
                    pass
                else:
                    return False
        
        if "bad_weather" in condition:
            if condition["bad_weather"] and not weather_analysis.get("reduce_outdoor_activities", False):
                if is_high_risk:
                    pass
                else:
                    return False
        
        if "spring_or_autumn" in condition:
            if condition["spring_or_autumn"] and not context.get("is_spring_or_autumn", False):
                return False
        
        if weather_sensitive:
            if rec.get("wind_sensitive", False) and weather_analysis.get("is_high_wind", False):
                return False
            
            if rec.get("aqi_sensitive", False) and weather_analysis.get("is_poor_aqi", False):
                return False
            
            if rec.get("temperature_sensitive", False) and weather_analysis.get("is_low_temp", False):
                return False
        
        return True

    def _personalize_recommendations(
        self,
        recommendations: List[Dict[str, Any]],
        context: Dict[str, Any],
        weather_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        personalized = []
        
        carbon_status = context.get("carbon_status", {})
        is_carbon_source = carbon_status.get("is_carbon_source", False)
        severity = carbon_status.get("severity", "low")
        
        traffic = context.get("traffic", {})
        high_traffic = traffic.get("high_traffic", False)
        car_count = traffic.get("car_count", 0)
        
        weather = context.get("weather", {})
        good_for_outdoor = weather.get("good_for_outdoor", False)
        
        reduce_outdoor = weather_analysis.get("reduce_outdoor_activities", False)
        alerts = weather_analysis.get("alerts", [])
        
        is_changchun_april = context.get("is_changchun_april", False)
        is_high_wind = weather_analysis.get("is_high_wind", False)
        is_dust_storm = weather_analysis.get("is_dust_storm", False)
        is_high_risk = is_changchun_april and (is_high_wind or is_dust_storm)
        
        for i, rec in enumerate(recommendations):
            score = 100
            is_mandatory = rec.get("_is_mandatory", False)
            
            if is_mandatory and is_high_risk:
                score += 100
            
            if rec.get("category_priority") == "high":
                score += 30
            
            if rec["impact"] == "high":
                score += 20
            elif rec["impact"] == "medium":
                score += 10
            
            if is_high_risk:
                if rec["category"] == "vegetation":
                    score += 40
                if rec["category"] == "indoor_activities":
                    score += 35
            else:
                if is_carbon_source:
                    if rec["category"] == "transportation" and high_traffic:
                        score += 15
                    if rec["category"] == "energy":
                        score += 10
            
            if not is_high_risk:
                if reduce_outdoor:
                    if rec["category"] == "indoor_activities":
                        score += 25
                    if rec["category"] == "transportation" and "公共交通" in rec["title"]:
                        score += 20
                else:
                    if rec["category"] == "vegetation" and good_for_outdoor:
                        score += 15
            
            if car_count > 15 and rec["category"] == "transportation" and not is_high_risk:
                score += 20
            
            urgency_message = self._generate_urgency_message(rec, context, weather_analysis)
            
            personalized.append({
                **rec,
                "score": score,
                "priority": "urgent" if score >= 150 else "important" if score >= 110 else "recommended",
                "is_mandatory": is_mandatory,
                "is_high_risk_mode": is_high_risk,
                "estimated_reduction_kg": self._estimate_reduction(rec, context),
                "urgency_message": urgency_message,
            })
        
        personalized.sort(key=lambda x: (x.get("_is_mandatory", False), x["score"]), reverse=True)
        
        return personalized

    def _estimate_reduction(
        self,
        recommendation: Dict[str, Any],
        context: Dict[str, Any]
    ) -> float:
        base_reduction = 0
        
        if "carbon_reduction_kg_per_trip" in recommendation:
            base_reduction = recommendation["carbon_reduction_kg_per_trip"] * 2
        elif "carbon_reduction_kg_per_month" in recommendation:
            base_reduction = recommendation["carbon_reduction_kg_per_month"] / 30
        elif "carbon_reduction_kg_per_year" in recommendation:
            base_reduction = recommendation["carbon_reduction_kg_per_year"] / 365
        elif "carbon_reduction_kg_per_week" in recommendation:
            base_reduction = recommendation["carbon_reduction_kg_per_week"] / 7
        elif "carbon_reduction_kg_per_tree" in recommendation:
            base_reduction = recommendation["carbon_reduction_kg_per_tree"] / 365
        else:
            impact = recommendation.get("impact", "low")
            if impact == "high":
                base_reduction = 2.0
            elif impact == "medium":
                base_reduction = 0.8
            else:
                base_reduction = 0.3
        
        carbon_status = context.get("carbon_status", {})
        if carbon_status.get("is_carbon_source", False):
            base_reduction *= 1.3
        
        return round(base_reduction, 3)

    def _generate_urgency_message(
        self,
        recommendation: Dict[str, Any],
        context: Dict[str, Any],
        weather_analysis: Dict[str, Any]
    ) -> str:
        carbon_status = context.get("carbon_status", {})
        is_carbon_source = carbon_status.get("is_carbon_source", False)
        net_carbon = carbon_status.get("net_carbon_kg", 0)
        
        reduce_outdoor = weather_analysis.get("reduce_outdoor_activities", False)
        alerts = weather_analysis.get("alerts", [])
        
        is_changchun_april = context.get("is_changchun_april", False)
        is_high_wind = weather_analysis.get("is_high_wind", False)
        is_dust_storm = weather_analysis.get("is_dust_storm", False)
        is_high_risk = is_changchun_april and (is_high_wind or is_dust_storm)
        
        is_mandatory = recommendation.get("_is_mandatory", False)
        
        messages = []
        
        if is_high_risk:
            if is_mandatory:
                if "veg_005" in recommendation.get("id", "") or "防风" in recommendation.get("title", ""):
                    messages.append("【长春4月高风险提醒】当前多大风天气，认识防风固沙植物是减少沙尘影响的关键！")
                elif "veg_006" in recommendation.get("id", "") or "扬尘" in recommendation.get("title", ""):
                    messages.append("【长春4月高风险提醒】大风天气扬尘严重，减少扬尘措施刻不容缓！")
            else:
                if recommendation["category"] == "vegetation":
                    messages.append("【长春4月高风险模式】植被措施是应对大风和沙尘的有效手段。")
                elif recommendation["category"] == "indoor_activities":
                    messages.append("【长春4月高风险模式】当前天气条件不宜户外，建议选择室内环保活动。")
        else:
            if is_carbon_source:
                messages.append("当前社区处于碳源状态，需要更多环保行动！")
        
        if reduce_outdoor and alerts and not is_high_risk:
            alert_messages = [a["message"] for a in alerts]
            messages.extend(alert_messages)
        
        if recommendation["category"] == "transportation":
            traffic = context.get("traffic", {})
            if traffic.get("high_traffic", False) and not is_high_risk:
                messages.append(f"当前车辆较多（{traffic.get('car_count', 0)}辆），绿色出行建议优先采用。")
            
            if reduce_outdoor and "骑行" in recommendation["title"]:
                messages.append("当前天气条件不适合户外活动，建议选择公共交通。")
        
        if recommendation["category"] == "energy":
            weather = context.get("weather", {})
            temp = weather.get("temperature", 20)
            if temp > 28:
                messages.append(f"当前气温较高（{temp}°C），注意节约空调用电。")
            elif temp < 5:
                messages.append(f"当前气温较低（{temp}°C），合理设置采暖温度。")
        
        if recommendation["category"] == "vegetation" and not is_high_risk:
            if context.get("is_changchun_april", False):
                if "防风" in recommendation["title"] or "固沙" in recommendation["title"]:
                    messages.append("长春4月多风，防风固沙植物能有效改善环境。")
                if "扬尘" in recommendation["title"]:
                    messages.append("大风天气注意保持环境湿润，减少扬尘。")
        
        if recommendation["category"] == "indoor_activities":
            if reduce_outdoor and not is_high_risk:
                messages.append("当前天气条件不宜户外活动，适合进行室内环保活动。")
        
        if not messages:
            impact = recommendation.get("impact", "low")
            if impact == "high":
                messages.append("这是一个高影响力的环保建议，值得优先采纳。")
            elif impact == "medium":
                messages.append("这是一个中等影响力的建议，持续执行将产生积极效果。")
            else:
                messages.append("从小事做起，积累起来就是巨大的环保贡献。")
        
        return " ".join(messages)

    def get_daily_challenge(self) -> Dict[str, Any]:
        import random
        
        now = datetime.now()
        month = now.month
        is_changchun_april = (month == 4)
        
        base_challenges = [
            {
                "id": "challenge_001",
                "title": "无车日挑战",
                "description": "今天选择公共交通、骑行或步行出行，完全不使用私家车。",
                "difficulty": "medium",
                "estimated_reduction_kg": 5.0,
                "reward_points": 50,
            },
            {
                "id": "challenge_002",
                "title": "素食一日",
                "description": "今天尝试完全素食，减少肉类消费带来的碳排放。",
                "difficulty": "easy",
                "estimated_reduction_kg": 3.5,
                "reward_points": 30,
            },
            {
                "id": "challenge_003",
                "title": "节电达人",
                "description": "今天比平时多节约20%的用电量，注意关闭不使用的电器。",
                "difficulty": "easy",
                "estimated_reduction_kg": 2.0,
                "reward_points": 20,
            },
        ]
        
        changchun_april_challenges = [
            {
                "id": "challenge_cc_001",
                "title": "防风固沙知识学习",
                "description": "今天学习一种防风固沙植物的知识，了解它们如何保护我们的环境。",
                "difficulty": "easy",
                "estimated_reduction_kg": 0.5,
                "reward_points": 25,
            },
            {
                "id": "challenge_cc_002",
                "title": "减少扬尘行动",
                "description": "今天保持室内地面湿润，及时关闭门窗，减少沙尘影响。",
                "difficulty": "easy",
                "estimated_reduction_kg": 0.3,
                "reward_points": 20,
            },
            {
                "id": "challenge_cc_003",
                "title": "倒春寒保暖节能",
                "description": "今天注意保暖但不过度采暖，合理设置空调温度不超过20°C。",
                "difficulty": "medium",
                "estimated_reduction_kg": 1.5,
                "reward_points": 35,
            },
        ]
        
        if is_changchun_april:
            all_challenges = base_challenges + changchun_april_challenges
        else:
            all_challenges = base_challenges
        
        selected = random.choice(all_challenges)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "is_changchun_april": is_changchun_april,
            "challenge": selected,
            "tips": [
                "完成挑战后可以分享到社区平台",
                "连续完成挑战可获得额外积分",
                "邀请朋友一起参与效果更好"
            ]
        }

    def get_changchun_april_specific_tips(self) -> Dict[str, Any]:
        return {
            "timestamp": datetime.now().isoformat(),
            "city": "长春",
            "month": "4月",
            
            "seasonal_characteristics": {
                "description": "长春4月正值春季，气温波动大，多风，可能有倒春寒和沙尘天气。",
                "typical_temperature_range": "0°C - 15°C",
                "common_weather_risks": ["大风", "沙尘", "倒春寒", "晴冷"],
                "agricultural_activities": ["春耕", "播种", "植树"],
            },
            
            "wind_protection_plants": [
                {
                    "name": "杨树",
                    "description": "速生树种，根系发达，是优良的防风固沙树种。",
                    "wind_resistance": "高",
                    "carbon_absorption": "高",
                },
                {
                    "name": "沙棘",
                    "description": "耐旱耐寒，根系发达，能有效固沙，果实可食用。",
                    "wind_resistance": "高",
                    "carbon_absorption": "中",
                },
                {
                    "name": "柠条",
                    "description": "耐旱灌木，根系发达，是西北和华北地区重要的固沙植物。",
                    "wind_resistance": "高",
                    "carbon_absorption": "中",
                },
                {
                    "name": "榆树",
                    "description": "耐寒耐旱，适应性强，是优良的行道树和防护林树种。",
                    "wind_resistance": "高",
                    "carbon_absorption": "高",
                },
            ],
            
            "dust_reduction_tips": [
                "大风天气及时关闭门窗",
                "保持室内地面湿润，减少扬尘",
                "使用空气净化器改善室内空气质量",
                "外出佩戴口罩，保护呼吸道",
                "避免在大风天气进行户外活动",
            ],
            
            "cold_snap_prevention": [
                "关注天气预报，提前做好保暖准备",
                "合理设置采暖温度，避免过度采暖",
                "注意添衣保暖，预防感冒",
                "农业生产注意防霜防冻",
            ],
            
            "recommended_activities": {
                "good_weather": [
                    "参与社区植树活动",
                    "户外骑行或步行锻炼",
                    "农田耕作和播种",
                    "园林绿化维护",
                ],
                "bad_weather": [
                    "室内绿植养护",
                    "环保知识学习",
                    "家庭节能改造规划",
                    "阅读环保书籍",
                ],
            },
        }

    def get_carbon_footprint_tips(self) -> Dict[str, Any]:
        return {
            "timestamp": datetime.now().isoformat(),
            "categories": {
                "出行": [
                    "每驾驶1公里产生约0.12kg CO₂",
                    "乘坐公交车人均碳排放仅为私家车的1/10",
                    "骑行或步行是零碳排放的出行方式",
                    "新能源汽车可减少约70%的碳排放",
                ],
                "家庭": [
                    "一台空调每小时耗电约1度，产生约0.785kg CO₂",
                    "使用节能灯泡可减少约80%的照明能耗",
                    "热水器是家庭第二大耗能电器",
                    "合理设置冰箱温度可节能约10%",
                ],
                "饮食": [
                    "生产1kg牛肉产生约60kg CO₂",
                    "生产1kg猪肉产生约12kg CO₂",
                    "生产1kg鸡肉产生约6.9kg CO₂",
                    "素食餐比肉食餐平均减少约3倍碳排放",
                ],
                "垃圾": [
                    "每回收1吨纸可节约17棵树",
                    "每回收1吨塑料可节约约2吨石油",
                    "厨余垃圾占生活垃圾的约60%",
                    "正确分类可让约30%的垃圾得到回收利用",
                ],
            },
            "calculator_note": "以上数据基于平均估算，实际数值可能因地区和具体情况有所差异。"
        }


if __name__ == "__main__":
    engine = RecommendationEngine()
    
    print("测试增强版环保行为激励建议模块...")
    
    print("\n" + "=" * 60)
    print("1. 理想天气下的推荐 (风速 2 m/s, AQI 50, 温度 15°C):")
    print("=" * 60)
    
    carbon_data_source = {"net_carbon_kg": -8.5}
    good_weather_data = {
        "temperature": 15,
        "humidity": 55,
        "wind_speed": 2.0,
        "wind_level": 2,
        "wind_level_name": "轻风",
        "precipitation": 0,
        "sunlight_intensity": 85,
        "air_quality_index": 50,
        "air_quality_level": "优",
        "is_changchun_april": True,
        "is_cold_snap": False,
        "is_dust_storm": False,
        "is_high_wind": False,
        "environment_alerts": {
            "has_alerts": False,
            "reduce_outdoor_activities": False,
            "alerts": [],
        }
    }
    detection_data = {
        "summary": {
            "car_count": 18,
            "person_count": 65,
        }
    }
    
    recommendations = engine.get_recommendations(
        carbon_data=carbon_data_source,
        weather_data=good_weather_data,
        detection_data=detection_data,
        max_recommendations=5
    )
    
    print(f"  减少户外活动: {recommendations['weather_analysis']['reduce_outdoor_activities']}")
    print(f"  长春4月: {recommendations['context']['is_changchun_april']}")
    
    print(f"\n  推荐摘要:")
    print(f"    总推荐数: {recommendations['summary']['total_recommendations']}")
    print(f"    高影响: {recommendations['summary']['high_impact_count']}")
    print(f"    中影响: {recommendations['summary']['medium_impact_count']}")
    print(f"    预估日减排: {recommendations['summary']['estimated_daily_reduction_kg']} kg")
    
    print(f"\n  详细推荐:")
    for i, rec in enumerate(recommendations["recommendations"], 1):
        print(f"\n    推荐 #{i}: {rec['title']} ({rec['category']})")
        print(f"      描述: {rec['description']}")
        print(f"      影响级别: {rec['impact']}")
        print(f"      优先级: {rec['priority']}")
        print(f"      预估日减排: {rec['estimated_reduction_kg']} kg")
        print(f"      提示: {rec['urgency_message']}")
    
    print("\n" + "=" * 60)
    print("2. 大风天气下的推荐 (风速 10 m/s, 6级风):")
    print("=" * 60)
    
    high_wind_data = {
        "temperature": 12,
        "humidity": 40,
        "wind_speed": 10.0,
        "wind_level": 6,
        "wind_level_name": "强风",
        "precipitation": 0,
        "sunlight_intensity": 70,
        "air_quality_index": 80,
        "air_quality_level": "良",
        "is_changchun_april": True,
        "is_cold_snap": False,
        "is_dust_storm": False,
        "is_high_wind": True,
        "environment_alerts": {
            "has_alerts": True,
            "reduce_outdoor_activities": True,
            "alerts": [
                {
                    "type": "high_wind",
                    "message": "当前风速较大（10.0 m/s，强风），建议减少户外活动。",
                    "severity": "high",
                }
            ],
        }
    }
    
    recommendations_wind = engine.get_recommendations(
        carbon_data=carbon_data_source,
        weather_data=high_wind_data,
        detection_data=detection_data,
        max_recommendations=5
    )
    
    print(f"  减少户外活动: {recommendations_wind['weather_analysis']['reduce_outdoor_activities']}")
    print(f"  风速: {recommendations_wind['weather_analysis']['wind_speed']} m/s")
    print(f"  风力等级: {recommendations_wind['weather_analysis']['wind_level']}级")
    
    print(f"\n  详细推荐:")
    for i, rec in enumerate(recommendations_wind["recommendations"], 1):
        print(f"\n    推荐 #{i}: {rec['title']} ({rec['category']})")
        print(f"      影响级别: {rec['impact']}, 优先级: {rec['priority']}")
        print(f"      提示: {rec['urgency_message'][:100]}...")
    
    print("\n" + "=" * 60)
    print("3. 沙尘天气下的推荐 (AQI 200, 中度污染):")
    print("=" * 60)
    
    dust_data = {
        "temperature": 14,
        "humidity": 35,
        "wind_speed": 8.5,
        "wind_level": 5,
        "wind_level_name": "清风",
        "precipitation": 0,
        "sunlight_intensity": 50,
        "air_quality_index": 200,
        "air_quality_level": "中度污染",
        "is_changchun_april": True,
        "is_cold_snap": False,
        "is_dust_storm": True,
        "is_high_wind": True,
        "environment_alerts": {
            "has_alerts": True,
            "reduce_outdoor_activities": True,
            "alerts": [
                {
                    "type": "poor_air_quality",
                    "message": "当前空气质量不佳（AQI: 200，中度污染），建议减少户外活动。",
                    "severity": "high",
                },
                {
                    "type": "dust_storm",
                    "message": "当前为沙尘天气，建议避免户外活动，关闭门窗。",
                    "severity": "high",
                }
            ],
        }
    }
    
    recommendations_dust = engine.get_recommendations(
        carbon_data=carbon_data_source,
        weather_data=dust_data,
        detection_data=detection_data,
        max_recommendations=5
    )
    
    print(f"  减少户外活动: {recommendations_dust['weather_analysis']['reduce_outdoor_activities']}")
    print(f"  AQI: {recommendations_dust['weather_analysis']['aqi']}")
    print(f"  沙尘天气: {recommendations_dust['weather_analysis']['is_dust_storm']}")
    
    print(f"\n  详细推荐:")
    for i, rec in enumerate(recommendations_dust["recommendations"], 1):
        print(f"\n    推荐 #{i}: {rec['title']} ({rec['category']})")
        print(f"      影响级别: {rec['impact']}, 优先级: {rec['priority']}")
    
    print("\n" + "=" * 60)
    print("4. 长春4月特定信息:")
    print("=" * 60)
    
    changchun_tips = engine.get_changchun_april_specific_tips()
    print(f"  季节特征: {changchun_tips['seasonal_characteristics']['description']}")
    print(f"  典型温度范围: {changchun_tips['seasonal_characteristics']['typical_temperature_range']}")
    print(f"  常见天气风险: {', '.join(changchun_tips['seasonal_characteristics']['common_weather_risks'])}")
    
    print(f"\n  防风固沙植物:")
    for plant in changchun_tips["wind_protection_plants"]:
        print(f"    - {plant['name']}: {plant['description']}")
        print(f"      抗风性: {plant['wind_resistance']}, 碳吸收: {plant['carbon_absorption']}")
    
    print(f"\n  减少扬尘建议:")
    for tip in changchun_tips["dust_reduction_tips"]:
        print(f"    - {tip}")
    
    print("\n" + "=" * 60)
    print("5. 今日环保挑战:")
    print("=" * 60)
    
    challenge = engine.get_daily_challenge()
    print(f"  日期: {challenge['date']}")
    print(f"  长春4月: {challenge['is_changchun_april']}")
    print(f"  挑战: {challenge['challenge']['title']}")
    print(f"  描述: {challenge['challenge']['description']}")
    print(f"  难度: {challenge['challenge']['difficulty']}")
    print(f"  预估减排: {challenge['challenge']['estimated_reduction_kg']} kg")
    print(f"  奖励积分: {challenge['challenge']['reward_points']}")
