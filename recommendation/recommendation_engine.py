from datetime import datetime
from typing import Dict, Any, List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class RecommendationEngine:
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
                    "condition": {"car_count_threshold": 5, "time_rush": [7, 9, 17, 19]}
                },
                {
                    "id": "transit_002",
                    "title": "骑行或步行",
                    "description": "短距离出行选择骑行或步行，零碳排放还能锻炼身体。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_trip": 0.8,
                    "tags": ["环保", "健康", "低碳"],
                    "condition": {"distance_km_threshold": 3, "weather_favorable": True}
                },
                {
                    "id": "transit_003",
                    "title": "拼车出行",
                    "description": "与邻居或同事拼车，共享出行减少车辆数量。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_trip": 1.5,
                    "tags": ["社交", "经济", "减排"],
                    "condition": {"peak_hours": True}
                },
                {
                    "id": "transit_004",
                    "title": "使用新能源汽车",
                    "description": "考虑购买或租赁新能源汽车，减少尾气排放。",
                    "impact": "high",
                    "carbon_reduction_kg_per_year": 2000,
                    "tags": ["科技", "投资", "长期"],
                    "condition": {"long_term": True}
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
                    "condition": {}
                },
                {
                    "id": "veg_002",
                    "title": "参与社区植树活动",
                    "description": "加入社区植树计划，每种植一棵树每年可吸收约21kg CO₂。",
                    "impact": "high",
                    "carbon_reduction_kg_per_tree": 21.77,
                    "tags": ["社区", "公益", "长期"],
                    "condition": {"spring_or_autumn": True}
                },
                {
                    "id": "veg_003",
                    "title": "保护现有绿化",
                    "description": "爱护社区内的树木和草坪，不随意践踏或破坏植被。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 15,
                    "tags": ["文明", "责任", "日常"],
                    "condition": {}
                },
                {
                    "id": "veg_004",
                    "title": "垂直绿化",
                    "description": "支持社区进行垂直绿化建设，增加绿化面积。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 30,
                    "tags": ["创新", "社区", "美观"],
                    "condition": {"high_density": True}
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
                    "condition": {}
                },
                {
                    "id": "energy_002",
                    "title": "使用太阳能",
                    "description": "考虑安装太阳能热水器或光伏发电系统。",
                    "impact": "high",
                    "carbon_reduction_kg_per_year": 500,
                    "tags": ["科技", "投资", "长期"],
                    "condition": {"long_term": True, "good_sunlight": True}
                },
                {
                    "id": "energy_003",
                    "title": "合理设置空调温度",
                    "description": "夏季空调温度不低于26°C，冬季不高于20°C。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 10,
                    "tags": ["舒适", "经济", "日常"],
                    "condition": {"extreme_temperature": True}
                },
                {
                    "id": "energy_004",
                    "title": "使用节能家电",
                    "description": "选购一级能效家电，减少能源消耗。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 100,
                    "tags": ["家庭", "投资", "长期"],
                    "condition": {"shopping": True}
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
                    "condition": {}
                },
                {
                    "id": "waste_002",
                    "title": "减少一次性用品",
                    "description": "使用可重复使用的购物袋、水杯和餐具。",
                    "impact": "low",
                    "carbon_reduction_kg_per_month": 3,
                    "tags": ["环保", "经济", "日常"],
                    "condition": {}
                },
                {
                    "id": "waste_003",
                    "title": "厨余堆肥",
                    "description": "将厨余垃圾进行堆肥处理，用于社区绿化。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 5,
                    "tags": ["有机", "循环", "社区"],
                    "condition": {"has_garden": True}
                },
                {
                    "id": "waste_004",
                    "title": "电子废弃物回收",
                    "description": "将废旧电子产品送至指定回收点，避免污染。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_year": 20,
                    "tags": ["环保", "责任", "定期"],
                    "condition": {"has_electronic_waste": True}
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
                    "condition": {}
                },
                {
                    "id": "life_002",
                    "title": "节约用水",
                    "description": "随手关闭水龙头，缩短淋浴时间，收集雨水浇花。",
                    "impact": "low",
                    "carbon_reduction_kg_per_month": 4,
                    "tags": ["经济", "日常", "责任"],
                    "condition": {}
                },
                {
                    "id": "life_003",
                    "title": "线上办公/学习",
                    "description": "适合远程的工作或学习选择线上，减少通勤碳排放。",
                    "impact": "high",
                    "carbon_reduction_kg_per_week": 15,
                    "tags": ["科技", "效率", "灵活"],
                    "condition": {"work_from_home_possible": True}
                },
                {
                    "id": "life_004",
                    "title": "共享经济",
                    "description": "使用共享汽车、共享单车、共享充电宝等服务。",
                    "impact": "medium",
                    "carbon_reduction_kg_per_month": 8,
                    "tags": ["经济", "便利", "现代"],
                    "condition": {}
                },
            ],
        }

    def get_recommendations(
        self,
        carbon_data: Dict[str, Any],
        weather_data: Dict[str, Any] = None,
        detection_data: Dict[str, Any] = None,
        max_recommendations: int = 6
    ) -> Dict[str, Any]:
        context = self._analyze_context(carbon_data, weather_data, detection_data)
        
        selected_recommendations = self._select_recommendations(context, max_recommendations)
        
        personalized = self._personalize_recommendations(selected_recommendations, context)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "context": context,
            "recommendations": personalized,
            "summary": {
                "total_recommendations": len(personalized),
                "high_impact_count": sum(1 for r in personalized if r["impact"] == "high"),
                "medium_impact_count": sum(1 for r in personalized if r["impact"] == "medium"),
                "low_impact_count": sum(1 for r in personalized if r["impact"] == "low"),
                "estimated_daily_reduction_kg": round(sum(r.get("estimated_reduction_kg", 0) for r in personalized), 2),
            }
        }

    def _analyze_context(
        self,
        carbon_data: Dict[str, Any],
        weather_data: Dict[str, Any],
        detection_data: Dict[str, Any]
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
        is_extreme_temp = temperature < 5 or temperature > 32
        is_good_weather = precipitation == 0 and wind_speed < 8
        
        context = {
            "hour": hour,
            "month": month,
            "is_weekday": now.weekday() < 5,
            "is_rush_hour": is_rush_hour,
            "is_spring_or_autumn": is_spring or is_autumn,
            "is_extreme_temp": is_extreme_temp,
            "is_good_weather": is_good_weather,
            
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
                "good_for_outdoor": is_good_weather and 15 <= temperature <= 28,
            },
        }
        
        return context

    def _select_recommendations(
        self,
        context: Dict[str, Any],
        max_count: int
    ) -> List[Dict[str, Any]]:
        all_recommendations = []
        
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
        
        priorities = []
        
        if is_carbon_source:
            if severity == "high":
                priorities.extend(["transportation", "energy", "lifestyle"])
            else:
                priorities.extend(["transportation", "lifestyle", "vegetation"])
        else:
            priorities.extend(["vegetation", "lifestyle", "waste"])
        
        if high_traffic or is_rush_hour:
            if "transportation" not in priorities[:2]:
                priorities.insert(0, "transportation")
        
        if is_extreme_temp:
            if "energy" not in priorities[:3]:
                priorities.append("energy")
        
        if is_spring_or_autumn and good_for_outdoor:
            if "vegetation" not in priorities[:2]:
                priorities.insert(1, "vegetation")
        
        used_ids = set()
        for category in priorities:
            if len(all_recommendations) >= max_count:
                break
            
            recommendations = self._base_recommendations.get(category, [])
            for rec in recommendations:
                if rec["id"] not in used_ids:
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
                    all_recommendations.append({
                        **rec,
                        "category": category
                    })
                    used_ids.add(rec["id"])
                    if len(all_recommendations) >= max_count:
                        break
        
        return all_recommendations[:max_count]

    def _personalize_recommendations(
        self,
        recommendations: List[Dict[str, Any]],
        context: Dict[str, Any]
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
        
        for i, rec in enumerate(recommendations):
            score = 100
            
            if rec["impact"] == "high":
                score += 20
            elif rec["impact"] == "medium":
                score += 10
            
            if is_carbon_source:
                if rec["category"] == "transportation" and high_traffic:
                    score += 15
                if rec["category"] == "energy":
                    score += 10
            
            if rec["category"] == "vegetation" and good_for_outdoor:
                score += 15
            
            if car_count > 15 and rec["category"] == "transportation":
                score += 20
            
            personalized.append({
                **rec,
                "score": score,
                "priority": "urgent" if score >= 130 else "important" if score >= 110 else "recommended",
                "estimated_reduction_kg": self._estimate_reduction(rec, context),
                "urgency_message": self._generate_urgency_message(rec, context),
            })
        
        personalized.sort(key=lambda x: x["score"], reverse=True)
        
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
        context: Dict[str, Any]
    ) -> str:
        carbon_status = context.get("carbon_status", {})
        is_carbon_source = carbon_status.get("is_carbon_source", False)
        net_carbon = carbon_status.get("net_carbon_kg", 0)
        
        messages = []
        
        if is_carbon_source:
            messages.append("当前社区处于碳源状态，需要更多环保行动！")
        
        if recommendation["category"] == "transportation":
            traffic = context.get("traffic", {})
            if traffic.get("high_traffic", False):
                messages.append(f"当前车辆较多（{traffic.get('car_count', 0)}辆），绿色出行建议优先采用。")
        
        if recommendation["category"] == "energy":
            weather = context.get("weather", {})
            temp = weather.get("temperature", 20)
            if temp > 30:
                messages.append(f"当前气温较高（{temp}°C），注意节约空调用电。")
            elif temp < 5:
                messages.append(f"当前气温较低（{temp}°C），合理设置采暖温度。")
        
        if recommendation["category"] == "vegetation":
            weather = context.get("weather", {})
            if weather.get("good_for_outdoor", False):
                messages.append("当前天气适宜户外活动，正是参与绿化活动的好时机！")
        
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
        
        challenges = [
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
            {
                "id": "challenge_004",
                "title": "零塑生活",
                "description": "今天不使用任何一次性塑料制品，包括塑料袋、塑料餐具等。",
                "difficulty": "medium",
                "estimated_reduction_kg": 1.5,
                "reward_points": 40,
            },
            {
                "id": "challenge_005",
                "title": "种植小能手",
                "description": "在阳台或社区种植一棵绿色植物或花卉。",
                "difficulty": "easy",
                "estimated_reduction_kg": 0.5,
                "reward_points": 35,
            },
            {
                "id": "challenge_006",
                "title": "环保宣传员",
                "description": "向身边至少3位朋友分享一个环保小知识或技巧。",
                "difficulty": "easy",
                "estimated_reduction_kg": 0,
                "reward_points": 25,
            },
        ]
        
        selected = random.choice(challenges)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "challenge": selected,
            "tips": [
                "完成挑战后可以分享到社区平台",
                "连续完成挑战可获得额外积分",
                "邀请朋友一起参与效果更好"
            ]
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
    
    print("测试环保行为激励建议模块...")
    
    print("\n1. 模拟碳源状态下的推荐:")
    carbon_data_source = {"net_carbon_kg": -8.5}
    weather_data = {
        "temperature": 25,
        "precipitation": 0,
        "sunlight_intensity": 85,
        "wind_speed": 2.5
    }
    detection_data = {
        "summary": {
            "car_count": 18,
            "person_count": 65,
        }
    }
    
    recommendations = engine.get_recommendations(
        carbon_data=carbon_data_source,
        weather_data=weather_data,
        detection_data=detection_data,
        max_recommendations=5
    )
    
    print(f"  上下文分析:")
    print(f"    净碳汇: {recommendations['context']['carbon_status']['net_carbon_kg']} kg")
    print(f"    是否碳源: {recommendations['context']['carbon_status']['is_carbon_source']}")
    print(f"    车辆数: {recommendations['context']['traffic']['car_count']}")
    print(f"    天气适宜: {recommendations['context']['weather']['good_for_outdoor']}")
    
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
    
    print("\n2. 今日环保挑战:")
    challenge = engine.get_daily_challenge()
    print(f"  日期: {challenge['date']}")
    print(f"  挑战: {challenge['challenge']['title']}")
    print(f"  描述: {challenge['challenge']['description']}")
    print(f"  难度: {challenge['challenge']['difficulty']}")
    print(f"  预估减排: {challenge['challenge']['estimated_reduction_kg']} kg")
    print(f"  奖励积分: {challenge['challenge']['reward_points']}")
    
    print("\n3. 碳足迹小知识:")
    tips = engine.get_carbon_footprint_tips()
    for category, items in tips["categories"].items():
        print(f"\n  {category}:")
        for item in items:
            print(f"    - {item}")
    
    print("\n4. 模拟碳汇状态下的推荐:")
    carbon_data_sink = {"net_carbon_kg": 5.2}
    recommendations_sink = engine.get_recommendations(
        carbon_data=carbon_data_sink,
        weather_data=weather_data,
        detection_data={"summary": {"car_count": 5, "person_count": 20}},
        max_recommendations=3
    )
    
    print(f"  净碳汇: {recommendations_sink['context']['carbon_status']['net_carbon_kg']} kg")
    print(f"  是否碳源: {recommendations_sink['context']['carbon_status']['is_carbon_source']}")
    
    for i, rec in enumerate(recommendations_sink["recommendations"], 1):
        print(f"\n    推荐 #{i}: {rec['title']}")
        print(f"      影响级别: {rec['impact']}, 优先级: {rec['priority']}")
