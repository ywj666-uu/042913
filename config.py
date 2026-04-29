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
    "city": "Changchun",
    "city_name_cn": "长春",
    "latitude": 43.88,
    "longitude": 125.35,
    "api_key": "",
    "use_mock": True,
    "wind_level_threshold": 5,
    "wind_speed_threshold_mps": 8.0,
    "aqi_threshold": 100,
}

SEASON_CONFIG = {
    "spring_months": [3, 4, 5],
    "summer_months": [6, 7, 8],
    "autumn_months": [9, 10, 11],
    "winter_months": [12, 1, 2],
    "changchun_april": {
        "base_temperature": 8.0,
        "base_humidity": 45.0,
        "base_wind_speed": 5.0,
        "high_wind_chance": 0.4,
        "dust_storm_chance": 0.2,
        "cold_snap_chance": 0.15,
    }
}

ENVIRONMENT_RULES = {
    "high_wind": {
        "wind_speed_threshold": 8.0,
        "wind_level_threshold": 5,
        "reduce_outdoor_activities": True,
        "alternative_recommendations": ["public_transport", "indoor_activities"],
    },
    "poor_air_quality": {
        "aqi_threshold": 100,
        "reduce_outdoor_activities": True,
        "alternative_recommendations": ["public_transport", "indoor_activities"],
    },
    "cold_snap": {
        "temperature_drop_threshold": 10,
        "low_temp_threshold": 0,
        "reduce_outdoor_activities": True,
        "alternative_recommendations": ["public_transport", "indoor_activities"],
    },
}

VISUALIZATION_CONFIG = {
    "title": "城市绿肺 - 社区碳汇实时监测系统",
    "update_interval": 5000,
}

COMMUNITY_LAYOUT = {
    "boundaries": {
        "north": {"lat": 43.881, "lon": 125.348},
        "south": {"lat": 43.879, "lon": 125.348},
        "east": {"lat": 43.880, "lon": 125.352},
        "west": {"lat": 43.880, "lon": 125.348},
    },
    "zones": [
        {
            "id": "zone_a",
            "name": "中心花园",
            "type": "park",
            "vegetation_density": 0.75,
            "current_trees": 45,
            "optimal_trees": 80,
            "wind_protection_rating": "medium",
            "dust_retention_rating": "medium",
        },
        {
            "id": "zone_b",
            "name": "社区入口",
            "type": "entrance",
            "vegetation_density": 0.35,
            "current_trees": 12,
            "optimal_trees": 35,
            "wind_protection_rating": "low",
            "dust_retention_rating": "low",
        },
        {
            "id": "zone_c",
            "name": "停车场",
            "type": "parking",
            "vegetation_density": 0.15,
            "current_trees": 8,
            "optimal_trees": 25,
            "wind_protection_rating": "very_low",
            "dust_retention_rating": "very_low",
        },
        {
            "id": "zone_d",
            "name": "健身区",
            "type": "recreation",
            "vegetation_density": 0.45,
            "current_trees": 20,
            "optimal_trees": 40,
            "wind_protection_rating": "medium",
            "dust_retention_rating": "medium",
        },
        {
            "id": "zone_e",
            "name": "儿童游乐区",
            "type": "recreation",
            "vegetation_density": 0.55,
            "current_trees": 25,
            "optimal_trees": 45,
            "wind_protection_rating": "medium",
            "dust_retention_rating": "medium",
        },
        {
            "id": "zone_f",
            "name": "商业街",
            "type": "commercial",
            "vegetation_density": 0.20,
            "current_trees": 10,
            "optimal_trees": 30,
            "wind_protection_rating": "low",
            "dust_retention_rating": "low",
        },
    ],
    "dominant_wind_direction": "NW",
    "wind_corridors": [
        {"from": "NW", "to": "SE", "strength": "high"},
        {"from": "N", "to": "S", "strength": "medium"},
    ],
}

WIND_WHISPERER_CONFIG = {
    "wind_protection_threshold": {
        "very_low": 0.2,
        "low": 0.4,
        "medium": 0.6,
        "high": 0.8,
    },
    "tree_species": [
        {
            "id": "poplar",
            "name": "杨树",
            "wind_resistance": "high",
            "dust_retention": "medium",
            "growth_rate": "fast",
            "planting_cost_per_tree": 150,
            "carbon_absorption_kg_per_year": 21.77,
            "maturity_years": 5,
        },
        {
            "id": "seabuckthorn",
            "name": "沙棘",
            "wind_resistance": "high",
            "dust_retention": "high",
            "growth_rate": "medium",
            "planting_cost_per_tree": 80,
            "carbon_absorption_kg_per_year": 12.5,
            "maturity_years": 3,
        },
        {
            "id": "caragana",
            "name": "柠条",
            "wind_resistance": "high",
            "dust_retention": "high",
            "growth_rate": "medium",
            "planting_cost_per_tree": 60,
            "carbon_absorption_kg_per_year": 8.3,
            "maturity_years": 2,
        },
        {
            "id": "elm",
            "name": "榆树",
            "wind_resistance": "high",
            "dust_retention": "high",
            "growth_rate": "slow",
            "planting_cost_per_tree": 200,
            "carbon_absorption_kg_per_year": 25.2,
            "maturity_years": 8,
        },
        {
            "id": "pine",
            "name": "松树",
            "wind_resistance": "medium",
            "dust_retention": "high",
            "growth_rate": "slow",
            "planting_cost_per_tree": 250,
            "carbon_absorption_kg_per_year": 18.6,
            "maturity_years": 10,
        },
    ],
    "wind_reduction_factor_per_tree": 0.02,
    "dust_reduction_factor_per_tree": 0.015,
    "simulation_grid_size": 50,
}

SANDBOX_GAME_CONFIG = {
    "levels": [
        {
            "id": "level_1",
            "name": "初识扬尘",
            "description": "识别社区内主要扬尘源",
            "difficulty": "easy",
            "reward_points": 50,
            "target_areas": ["parking_lot", "construction_site", "bare_ground"],
        },
        {
            "id": "level_2",
            "name": "防风布阵",
            "description": "在关键位置种植防风林",
            "difficulty": "medium",
            "reward_points": 100,
            "optimal_positions": ["wind_corridor_1", "wind_corridor_2", "community_entrance"],
        },
        {
            "id": "level_3",
            "name": "社区联防",
            "description": "协调各区域形成完整防护体系",
            "difficulty": "hard",
            "reward_points": 200,
        },
    ],
    "dust_sources": [
        {
            "id": "ds_001",
            "name": "停车场裸地",
            "type": "parking",
            "dust_emission_rate": 3.5,
            "location": {"zone": "zone_c", "description": "停车场西侧"},
        },
        {
            "id": "ds_002",
            "name": "商业街施工区",
            "type": "construction",
            "dust_emission_rate": 5.2,
            "location": {"zone": "zone_f", "description": "商业街北段"},
        },
        {
            "id": "ds_003",
            "name": "社区入口裸地",
            "type": "bare_ground",
            "dust_emission_rate": 2.8,
            "location": {"zone": "zone_b", "description": "入口广场东侧"},
        },
    ],
    "ar_effects": {
        "dust_cloud": {"intensity_low": 0.3, "intensity_medium": 0.6, "intensity_high": 0.9},
        "tree_placement": {"visual_indicator": "green_pulse"},
        "wind_visualization": {"particle_count": 500},
    },
}

CARBON_BANK_CONFIG = {
    "currency": "碳汇积分 (CCP)",
    "conversion_rate": {
        "carbon_kg_to_ccp": 1,
        "ccp_to_emergency_kit": 100,
        "ccp_to_water_bottle": 5,
        "ccp_to_blanket": 50,
        "ccp_to_first_aid": 75,
    },
    "emergency_items": [
        {"id": "item_001", "name": "应急生存包", "cost_ccp": 100, "description": "包含压缩饼干、饮用水、急救用品", "stock": 50},
        {"id": "item_002", "name": "瓶装水 (500ml)", "cost_ccp": 5, "description": "应急饮用水", "stock": 200},
        {"id": "item_003", "name": "保暖毛毯", "cost_ccp": 50, "description": "保暖应急毛毯", "stock": 80},
        {"id": "item_004", "name": "急救包", "cost_ccp": 75, "description": "标准家庭急救包", "stock": 60},
        {"id": "item_005", "name": "口罩 (N95)", "cost_ccp": 10, "description": "防沙尘口罩", "stock": 150},
        {"id": "item_006", "name": "便携式手电筒", "cost_ccp": 30, "description": "应急照明", "stock": 40},
    ],
    "interest_rates": {
        "savings": 0.05,
        "loan": 0.15,
    },
    "max_loan_ccp": 500,
    "loan_term_days": 30,
}

NEIGHBORHOOD_NETWORK_CONFIG = {
    "roles": [
        {"id": "role_001", "name": "区块长", "responsibilities": ["协调本区块", "上传状态", "接收指令"], "required_skills": ["组织协调"]},
        {"id": "role_002", "name": "医疗志愿者", "responsibilities": ["急救响应", "医疗物资分发"], "required_skills": ["急救证书"]},
        {"id": "role_003", "name": "物资管理员", "responsibilities": ["库存管理", "物资分发"], "required_skills": ["物资管理"]},
        {"id": "role_004", "name": "通讯联络员", "responsibilities": ["信息传递", "状态更新"], "required_skills": ["通讯设备操作"]},
        {"id": "role_005", "name": "技术支持", "responsibilities": ["设备维护", "系统保障"], "required_skills": ["电子设备维护"]},
        {"id": "role_006", "name": "防风巡查员", "responsibilities": ["防坠物巡查", "高空设施检查"], "required_skills": ["高空作业安全", "设施检查"]},
    ],
    "alert_levels": [
        {"level": 0, "name": "正常", "color": "green", "actions": ["日常监控"]},
        {"level": 1, "name": "预警", "color": "yellow", "actions": ["关注天气预报", "检查应急物资"]},
        {"level": 2, "name": "警戒", "color": "orange", "actions": ["启动响应机制", "通知居民", "准备物资"]},
        {"level": 3, "name": "紧急", "color": "red", "actions": ["全员响应", "物资分发", "互助行动", "上报状态"]},
    ],
    "mutual_aid_types": [
        {"id": "aid_001", "name": "物资共享", "description": "共享应急物资", "category": "general"},
        {"id": "aid_002", "name": "技能支援", "description": "提供专业技能帮助", "category": "general"},
        {"id": "aid_003", "name": "信息传递", "description": "传递紧急信息", "category": "general"},
        {"id": "aid_004", "name": "陪伴照顾", "description": "照顾老人、儿童", "category": "general"},
        {"id": "aid_005", "name": "交通协助", "description": "协助出行或撤离", "category": "outdoor"},
        {"id": "aid_006", "name": "防坠物巡查", "description": "检查高空设施、防止坠物", "category": "wind_specific", "priority_in_high_wind": True},
        {"id": "aid_007", "name": "高空作业", "description": "高处维修、安装等", "category": "high_risk", "restricted_in_high_wind": True},
        {"id": "aid_008", "name": "紧闭门窗提示", "description": "提醒并协助居民关闭门窗", "category": "dust_specific", "priority_in_dust": True},
        {"id": "aid_009", "name": "物资配送", "description": "配送应急物资到户", "category": "dust_specific", "priority_in_dust": True},
        {"id": "aid_010", "name": "户外作业", "description": "各类户外工作", "category": "outdoor", "restricted_in_high_wind": True},
    ],
    "supply_categories": {
        "wind_protection": {
            "name": "抗风物资",
            "items": [
                {"id": "supply_wind_001", "name": "防风口罩", "description": "防止大风中的颗粒物吸入", "effectiveness": 0.7},
                {"id": "supply_wind_002", "name": "护目镜", "description": "防止风沙入眼", "effectiveness": 0.9},
                {"id": "supply_wind_003", "name": "防风镜", "description": "专业眼部防护", "effectiveness": 0.95},
                {"id": "supply_wind_004", "name": "安全绳", "description": "高空作业安全防护", "effectiveness": 0.9},
                {"id": "supply_wind_005", "name": "头盔", "description": "防坠物头部防护", "effectiveness": 0.85},
            ],
        },
        "dust_protection": {
            "name": "防尘物资",
            "items": [
                {"id": "supply_dust_001", "name": "N95口罩", "description": "高效防颗粒物口罩", "effectiveness": 0.95},
                {"id": "supply_dust_002", "name": "医用外科口罩", "description": "基础防尘口罩", "effectiveness": 0.7},
                {"id": "supply_dust_003", "name": "防尘面罩", "description": "专业面部防护", "effectiveness": 0.9},
                {"id": "supply_dust_004", "name": "空气净化器滤芯", "description": "室内空气净化", "effectiveness": 0.85},
                {"id": "supply_dust_005", "name": "加湿器", "description": "增加空气湿度减少扬尘", "effectiveness": 0.5},
            ],
        },
        "general_emergency": {
            "name": "通用应急物资",
            "items": [
                {"id": "supply_gen_001", "name": "应急生存包", "description": "综合应急物资包", "effectiveness": 0.8},
                {"id": "supply_gen_002", "name": "瓶装水", "description": "应急饮用水", "effectiveness": 1.0},
                {"id": "supply_gen_003", "name": "急救包", "description": "医疗急救用品", "effectiveness": 0.9},
                {"id": "supply_gen_004", "name": "手电筒", "description": "应急照明", "effectiveness": 0.9},
            ],
        },
    },
    "skill_categories": {
        "wind_related": ["高空作业安全", "设施检查", "防风加固", "防坠物处理"],
        "dust_related": ["空气净化", "呼吸道防护", "密闭空间防护"],
        "medical": ["急救证书", "护理技能", "医疗知识"],
        "technical": ["电子设备维护", "通讯设备操作"],
        "logistics": ["物资管理", "组织协调"],
    },
    "response_strategies": {
        "high_wind_only": {
            "name": "大风应急策略",
            "trigger": "wind_level >= 5 and aqi < 150",
            "mode": "high_wind",
            "alert_level": 2,
            "priority_types": ["防坠物巡查", "陪伴照顾"],
            "restricted_types": ["高空作业", "交通协助", "户外作业"],
            "priority_supplies": ["防风口罩", "护目镜", "安全绳", "头盔"],
            "priority_skills": ["高空作业安全", "设施检查", "防坠物处理"],
            "special_tasks": [
                "检查高空广告牌、空调外机",
                "加固阳台物品",
                "提醒居民远离高楼",
                "巡查易坠物区域",
            ],
        },
        "dust_only": {
            "name": "沙尘庇护策略",
            "trigger": "wind_level < 5 and aqi >= 150",
            "mode": "dust_shelter",
            "alert_level": 2,
            "priority_types": ["紧闭门窗提示", "物资配送", "陪伴照顾"],
            "restricted_types": ["交通协助", "户外作业"],
            "priority_supplies": ["N95口罩", "医用外科口罩", "防尘面罩", "空气净化器滤芯"],
            "priority_skills": ["空气净化", "呼吸道防护"],
            "special_tasks": [
                "协助居民紧闭门窗",
                "配送防尘物资",
                "检查室内空气净化设备",
                "提醒老人儿童减少外出",
            ],
        },
        "combined": {
            "name": "大风沙尘复合策略",
            "trigger": "wind_level >= 5 and aqi >= 150",
            "mode": "dust_shelter",
            "alert_level": 3,
            "priority_types": ["防坠物巡查", "紧闭门窗提示", "物资配送", "陪伴照顾"],
            "restricted_types": ["高空作业", "交通协助", "户外作业"],
            "priority_supplies": ["N95口罩", "防风口罩", "护目镜", "防尘面罩", "安全绳"],
            "priority_skills": ["高空作业安全", "设施检查", "空气净化", "呼吸道防护"],
            "special_tasks": [
                "检查高空设施并防坠物",
                "协助紧闭门窗",
                "配送防护物资",
                "全方位安全巡查",
            ],
        },
    },
}

VERTICAL_FOREST_CONFIG = {
    "monitoring_points": [
        {
            "id": "mp_001",
            "name": "中心花园监测点",
            "zone": "zone_a",
            "location": {"lat": 43.8802, "lon": 125.3500, "height": 1.5},
            "sensors": ["PM2.5", "PM10", "temperature", "humidity", "wind_speed", "noise"],
        },
        {
            "id": "mp_002",
            "name": "社区入口监测点",
            "zone": "zone_b",
            "location": {"lat": 43.8808, "lon": 125.3495, "height": 1.5},
            "sensors": ["PM2.5", "PM10", "temperature", "humidity", "wind_speed"],
        },
        {
            "id": "mp_003",
            "name": "商业街监测点",
            "zone": "zone_f",
            "location": {"lat": 43.8798, "lon": 125.3510, "height": 1.5},
            "sensors": ["PM2.5", "PM10", "temperature", "humidity", "noise", "CO2"],
        },
        {
            "id": "mp_004",
            "name": "停车场监测点",
            "zone": "zone_c",
            "location": {"lat": 43.8795, "lon": 125.3490, "height": 1.5},
            "sensors": ["PM2.5", "PM10", "temperature", "humidity", "CO2", "NOx"],
        },
    ],
    "dust_retention_rates": {
        "poplar": 0.45,
        "seabuckthorn": 0.60,
        "caragana": 0.55,
        "elm": 0.50,
        "pine": 0.65,
        "grass": 0.25,
        "shrub": 0.40,
    },
    "efficiency_display": {
        "update_interval": 10,
        "historical_hours": 24,
    },
}

CLIMATE_ADAPTIVE_CONFIG = {
    "design_principles": [
        "气候适应性优先于美学设计",
        "生态效益优先于短期经济效益",
        "社区韧性优先于个人便利",
        "长期可持续优先于短期效果",
    ],
    "adaptation_strategies": {
        "high_wind": ["增加防风林密度", "优化树木布局", "设置风障"],
        "dust_storm": ["增加滞尘植物", "覆盖裸地", "增加喷雾系统"],
        "cold_snap": ["优化采暖效率", "社区互助保暖", "检查供暖设施"],
        "extreme_heat": ["增加遮阳设施", "优化通风", "设置降温点"],
    },
}

BEHAVIORAL_ECONOMICS_CONFIG = {
    "incentive_design": {
        "immediate_rewards": ["积分", "徽章", "排名"],
        "delayed_rewards": ["应急物资置换", "社区荣誉", "优先服务"],
        "social_nudges": ["邻里对比", "社区目标", "榜样展示"],
    },
    "loss_aversion_factors": {
        "emergency_risk": 1.5,
        "health_impact": 1.3,
        "community_reputation": 1.2,
    },
    "prospect_theory_weights": {
        "gains": 0.8,
        "losses": 1.2,
    },
}
