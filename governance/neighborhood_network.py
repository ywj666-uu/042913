from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
import uuid
import random
import math

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import NEIGHBORHOOD_NETWORK_CONFIG


class AlertLevel(Enum):
    NORMAL = 0
    WARNING = 1
    ALERT = 2
    EMERGENCY = 3


class OperatingMode(Enum):
    NORMAL = "normal"
    DUST_SHELTER = "dust_shelter"
    COLD_SNAP = "cold_snap"
    HIGH_WIND = "high_wind"


class RequestStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESTRICTED = "restricted"


@dataclass
class EnvironmentalData:
    timestamp: str
    wind_speed: float = 0.0
    wind_direction: str = "N"
    wind_level: int = 0
    aqi: float = 50.0
    pm25: float = 0.0
    pm10: float = 0.0
    temperature: float = 20.0
    humidity: float = 50.0
    source: str = "sensor"
    confidence: float = 1.0


@dataclass
class Resident:
    id: str
    name: str
    block: str
    unit: str
    skills: List[str] = field(default_factory=list)
    roles: List[str] = field(default_factory=list)
    is_available: bool = True
    contact_info: Dict = field(default_factory=dict)
    join_date: str = field(default_factory=lambda: datetime.now().isoformat())
    response_count: int = 0
    help_received_count: int = 0
    location: Tuple[float, float] = field(default_factory=lambda: (0.0, 0.0))
    is_elderly_living_alone: bool = False
    special_needs: List[str] = field(default_factory=list)
    supplies_owned: Dict[str, int] = field(default_factory=dict)
    skill_categories: List[str] = field(default_factory=list)


@dataclass
class AidRequest:
    id: str
    requester_id: str
    requester_name: str
    aid_type: str
    description: str
    priority: str = "medium"
    status: RequestStatus = RequestStatus.PENDING
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    accepted_by: Optional[str] = None
    accepted_at: Optional[str] = None
    completed_at: Optional[str] = None
    block: str = ""
    unit: str = ""
    metadata: Dict = field(default_factory=dict)


@dataclass
class ResponseTeam:
    id: str
    name: str
    type: str
    members: List[str] = field(default_factory=list)
    leader: Optional[str] = None
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class NeighborhoodNetwork:
    WIND_LEVEL_THRESHOLD = 5
    AQI_THRESHOLD = 150
    
    PRIORITY_AID_TYPES = {
        "物资共享",
        "陪伴照顾",
    }
    
    RESTRICTED_AID_TYPES = {
        "交通协助",
    }
    
    LOCATION_WEIGHTS = {
        "normal": 50,
        "emergency": 80,
    }
    
    SUPPLY_MATCH_WEIGHTS = {
        "wind_protection": 25,
        "dust_protection": 25,
        "general_emergency": 10,
    }
    
    SKILL_CATEGORY_WEIGHTS = {
        "wind_related": 20,
        "dust_related": 20,
        "medical": 15,
        "technical": 10,
        "logistics": 12,
    }
    
    def __init__(self):
        self.config = NEIGHBORHOOD_NETWORK_CONFIG
        
        self.roles_config = self.config.get("roles", [])
        self.alert_levels_config = self.config.get("alert_levels", [])
        self.aid_types_config = self.config.get("mutual_aid_types", [])
        
        self.supply_categories = self.config.get("supply_categories", {})
        self.skill_categories = self.config.get("skill_categories", {})
        self.response_strategies = self.config.get("response_strategies", {})
        
        self._residents: Dict[str, Resident] = {}
        self._requests: Dict[str, AidRequest] = {}
        self._response_teams: Dict[str, ResponseTeam] = {}
        
        self._current_alert_level: AlertLevel = AlertLevel.NORMAL
        self._alert_history: List[Dict] = []
        
        self._current_mode: OperatingMode = OperatingMode.NORMAL
        self._mode_history: List[Dict] = []
        
        self._environmental_data: Optional[EnvironmentalData] = None
        self._environmental_history: List[EnvironmentalData] = []
        
        self._block_coordinates: Dict[str, Tuple[float, float]] = {
            "A": (43.8800, 125.3500),
            "B": (43.8805, 125.3510),
            "C": (43.8795, 125.3490),
            "D": (43.8790, 125.3515),
        }
        
        self._initialize_mock_data()
    
    def _initialize_mock_data(self):
        mock_residents = [
            {
                "id": "res_001", 
                "name": "张三", 
                "block": "A", 
                "unit": "101", 
                "skills": ["组织协调", "急救证书", "高空作业安全"], 
                "roles": ["区块长", "医疗志愿者", "防风巡查员"],
                "location": (43.8800, 125.3500), 
                "is_elderly_living_alone": False,
                "skill_categories": ["logistics", "medical", "wind_related"],
                "supplies_owned": {
                    "supply_wind_001": 5,
                    "supply_wind_002": 3,
                    "supply_wind_005": 2,
                    "supply_dust_001": 10,
                    "supply_gen_003": 1,
                },
            },
            {
                "id": "res_002", 
                "name": "李四", 
                "block": "A", 
                "unit": "201", 
                "skills": ["物资管理", "设施检查"], 
                "roles": ["物资管理员", "防风巡查员"],
                "location": (43.8801, 125.3502), 
                "is_elderly_living_alone": False,
                "skill_categories": ["logistics", "wind_related"],
                "supplies_owned": {
                    "supply_wind_001": 10,
                    "supply_wind_003": 2,
                    "supply_wind_004": 1,
                    "supply_dust_001": 20,
                    "supply_dust_003": 5,
                    "supply_gen_001": 2,
                    "supply_gen_002": 24,
                },
            },
            {
                "id": "res_003", 
                "name": "王五", 
                "block": "B", 
                "unit": "102", 
                "skills": ["通讯设备操作"], 
                "roles": ["通讯联络员"],
                "location": (43.8805, 125.3510), 
                "is_elderly_living_alone": False,
                "skill_categories": ["technical"],
                "supplies_owned": {
                    "supply_wind_001": 3,
                    "supply_dust_002": 15,
                    "supply_gen_004": 2,
                },
            },
            {
                "id": "res_004", 
                "name": "赵六", 
                "block": "B", 
                "unit": "203", 
                "skills": ["电子设备维护", "防风加固"], 
                "roles": ["技术支持"],
                "location": (43.8806, 125.3511), 
                "is_elderly_living_alone": False,
                "skill_categories": ["technical", "wind_related"],
                "supplies_owned": {
                    "supply_wind_004": 2,
                    "supply_wind_005": 1,
                    "supply_dust_004": 3,
                    "supply_dust_005": 1,
                    "supply_gen_003": 1,
                },
            },
            {
                "id": "res_005", 
                "name": "钱七", 
                "block": "A", 
                "unit": "302", 
                "skills": ["空气净化"], 
                "roles": [],
                "location": (43.8802, 125.3503), 
                "is_elderly_living_alone": False,
                "skill_categories": ["dust_related"],
                "supplies_owned": {
                    "supply_wind_001": 2,
                    "supply_dust_001": 8,
                    "supply_dust_002": 10,
                    "supply_dust_005": 1,
                },
            },
            {
                "id": "res_006", 
                "name": "孙八", 
                "block": "C", 
                "unit": "101", 
                "skills": ["急救证书", "呼吸道防护"], 
                "roles": ["医疗志愿者"],
                "location": (43.8795, 125.3490), 
                "is_elderly_living_alone": False,
                "skill_categories": ["medical", "dust_related"],
                "supplies_owned": {
                    "supply_wind_002": 4,
                    "supply_wind_003": 1,
                    "supply_dust_001": 15,
                    "supply_dust_003": 3,
                    "supply_gen_003": 2,
                },
            },
            {
                "id": "res_007", 
                "name": "周大爷", 
                "block": "A", 
                "unit": "401", 
                "skills": [], 
                "roles": [],
                "location": (43.8803, 125.3505), 
                "is_elderly_living_alone": True, 
                "special_needs": ["mobility", "medication"],
                "skill_categories": [],
                "supplies_owned": {
                    "supply_dust_002": 5,
                    "supply_gen_002": 6,
                },
            },
            {
                "id": "res_008", 
                "name": "吴奶奶", 
                "block": "B", 
                "unit": "301", 
                "skills": [], 
                "roles": [],
                "location": (43.8804, 125.3508), 
                "is_elderly_living_alone": True, 
                "special_needs": ["vision"],
                "skill_categories": [],
                "supplies_owned": {
                    "supply_wind_001": 3,
                    "supply_dust_001": 4,
                },
            },
        ]
        
        for data in mock_residents:
            self._residents[data["id"]] = Resident(
                id=data["id"],
                name=data["name"],
                block=data["block"],
                unit=data["unit"],
                skills=data["skills"],
                roles=data["roles"],
                location=data.get("location", (0.0, 0.0)),
                is_elderly_living_alone=data.get("is_elderly_living_alone", False),
                special_needs=data.get("special_needs", []),
                supplies_owned=data.get("supplies_owned", {}),
                skill_categories=data.get("skill_categories", []),
            )
        
        teams = [
            {"id": "team_001", "name": "A区块响应队", "type": "block_response", "leader": "res_001", "members": ["res_001", "res_002", "res_005"]},
            {"id": "team_002", "name": "医疗支援队", "type": "medical", "leader": "res_001", "members": ["res_001", "res_006"]},
            {"id": "team_003", "name": "技术支援队", "type": "technical", "leader": "res_004", "members": ["res_003", "res_004"]},
            {"id": "team_004", "name": "独居老人探访队", "type": "elderly_care", "leader": "res_002", "members": ["res_002", "res_005", "res_006"]},
            {"id": "team_005", "name": "防风巡查队", "type": "wind_inspection", "leader": "res_002", "members": ["res_001", "res_002", "res_004"]},
        ]
        
        for team_data in teams:
            self._response_teams[team_data["id"]] = ResponseTeam(
                id=team_data["id"],
                name=team_data["name"],
                type=team_data["type"],
                leader=team_data["leader"],
                members=team_data["members"],
            )
    
    def get_current_alert_level(self) -> Dict[str, Any]:
        level_config = next(
            (l for l in self.alert_levels_config if l["level"] == self._current_alert_level.value),
            self.alert_levels_config[0]
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "alert_level": self._current_alert_level.value,
            "level_name": level_config.get("name", "正常"),
            "color": level_config.get("color", "green"),
            "required_actions": level_config.get("actions", []),
            "history_count": len(self._alert_history),
        }
    
    def set_alert_level(
        self,
        level: int,
        reason: str,
        triggered_by: str = "system"
    ) -> Dict[str, Any]:
        try:
            new_level = AlertLevel(level)
        except ValueError:
            return {"success": False, "error": f"Invalid alert level: {level}"}
        
        old_level = self._current_alert_level
        self._current_alert_level = new_level
        
        alert_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "old_level": old_level.value,
            "new_level": new_level.value,
            "reason": reason,
            "triggered_by": triggered_by,
        }
        self._alert_history.append(alert_record)
        
        level_config = next(
            (l for l in self.alert_levels_config if l["level"] == new_level.value),
            self.alert_levels_config[0]
        )
        
        actions = level_config.get("actions", [])
        
        if new_level.value >= 2:
            self._notify_residents_for_emergency(new_level, reason)
        
        return {
            "success": True,
            "message": f"警报级别已从 {old_level.value} 提升至 {new_level.value}",
            "alert_record": alert_record,
            "level_info": {
                "level": new_level.value,
                "name": level_config.get("name"),
                "color": level_config.get("color"),
                "required_actions": actions,
            },
            "notifications_sent": self._calculate_notifications_needed(new_level),
        }
    
    def _notify_residents_for_emergency(self, level: AlertLevel, reason: str):
        for resident in self._residents.values():
            if resident.is_available:
                pass
    
    def _calculate_notifications_needed(self, level: AlertLevel) -> Dict:
        if level == AlertLevel.NORMAL:
            return {"method": "none", "count": 0}
        elif level == AlertLevel.WARNING:
            return {"method": "app_notification", "count": len(self._residents)}
        elif level == AlertLevel.ALERT:
            return {"method": "app + sms", "count": len(self._residents)}
        else:
            return {"method": "all_channels", "count": len(self._residents) + len(self._response_teams) * 2}
    
    def update_environmental_data(
        self,
        wind_speed: float = None,
        wind_level: int = None,
        wind_direction: str = None,
        aqi: float = None,
        pm25: float = None,
        pm10: float = None,
        temperature: float = None,
        humidity: float = None,
        source: str = "sensor",
    ) -> Dict[str, Any]:
        env_data = EnvironmentalData(
            timestamp=datetime.now().isoformat(),
            wind_speed=wind_speed if wind_speed is not None else (self._environmental_data.wind_speed if self._environmental_data else 0),
            wind_level=wind_level if wind_level is not None else (self._environmental_data.wind_level if self._environmental_data else 0),
            wind_direction=wind_direction or (self._environmental_data.wind_direction if self._environmental_data else "N"),
            aqi=aqi if aqi is not None else (self._environmental_data.aqi if self._environmental_data else 50),
            pm25=pm25 if pm25 is not None else (self._environmental_data.pm25 if self._environmental_data else 0),
            pm10=pm10 if pm10 is not None else (self._environmental_data.pm10 if self._environmental_data else 0),
            temperature=temperature if temperature is not None else (self._environmental_data.temperature if self._environmental_data else 20),
            humidity=humidity if humidity is not None else (self._environmental_data.humidity if self._environmental_data else 50),
            source=source,
        )
        
        old_data = self._environmental_data
        self._environmental_data = env_data
        self._environmental_history.append(env_data)
        
        if len(self._environmental_history) > 100:
            self._environmental_history = self._environmental_history[-100:]
        
        is_high_wind = env_data.wind_level >= self.WIND_LEVEL_THRESHOLD
        is_high_aqi = env_data.aqi >= self.AQI_THRESHOLD
        should_activate = is_high_wind or is_high_aqi
        
        was_in_emergency = (
            self._current_mode == OperatingMode.DUST_SHELTER
            or self._current_mode == OperatingMode.HIGH_WIND
        )
        
        mode_change_result = None
        vertical_response = {
            "is_high_wind": is_high_wind,
            "is_high_aqi": is_high_aqi,
            "strategy_applied": None,
        }
        
        if should_activate and not was_in_emergency:
            if is_high_wind and is_high_aqi:
                strategy_key = "combined"
                vertical_response["strategy_applied"] = "大风沙尘复合策略"
                mode_change_result = self._activate_combined_strategy(
                    reason=f"环境物联网检测：风力{env_data.wind_level}级，AQI={env_data.aqi}",
                    wind_level=env_data.wind_level,
                    aqi=env_data.aqi
                )
            elif is_high_wind:
                strategy_key = "high_wind_only"
                vertical_response["strategy_applied"] = "大风应急策略"
                mode_change_result = self._activate_high_wind_strategy(
                    reason=f"环境物联网检测：瞬时风力{env_data.wind_level}级超过阈值",
                    wind_level=env_data.wind_level
                )
            else:
                strategy_key = "dust_only"
                vertical_response["strategy_applied"] = "沙尘庇护策略"
                mode_change_result = self._activate_dust_strategy(
                    reason=f"环境物联网检测：AQI={env_data.aqi}超过阈值",
                    aqi=env_data.aqi
                )
        
        elif not should_activate and was_in_emergency:
            mode_change_result = self._deactivate_all_strategies(
                reason=f"环境恢复正常：风力{env_data.wind_level}级，AQI={env_data.aqi}"
            )
            vertical_response["strategy_applied"] = "恢复正常模式"
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "environmental_data": {
                "wind_speed": env_data.wind_speed,
                "wind_level": env_data.wind_level,
                "wind_direction": env_data.wind_direction,
                "aqi": env_data.aqi,
                "pm25": env_data.pm25,
                "pm10": env_data.pm10,
                "temperature": env_data.temperature,
                "humidity": env_data.humidity,
                "source": env_data.source,
            },
            "threshold_check": {
                "wind_level_threshold": self.WIND_LEVEL_THRESHOLD,
                "aqi_threshold": self.AQI_THRESHOLD,
                "is_high_wind": is_high_wind,
                "is_high_aqi": is_high_aqi,
                "should_activate": should_activate,
            },
            "vertical_response_matrix": vertical_response,
            "mode_change": mode_change_result,
            "previous_data": {
                "wind_level": old_data.wind_level if old_data else None,
                "aqi": old_data.aqi if old_data else None,
            } if old_data else None,
        }
    
    def _activate_high_wind_strategy(
        self,
        reason: str,
        wind_level: int
    ) -> Dict[str, Any]:
        strategy_config = self.response_strategies.get("high_wind_only", {})
        
        old_mode = self._current_mode
        old_alert_level = self._current_alert_level
        
        self._current_mode = OperatingMode.HIGH_WIND
        mode_name = "大风应急模式"
        
        mode_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "old_mode": old_mode.value,
            "new_mode": self._current_mode.value,
            "reason": reason,
            "strategy_type": "high_wind_only",
            "wind_level": wind_level,
        }
        self._mode_history.append(mode_record)
        
        alert_level = strategy_config.get("alert_level", 2)
        self.set_alert_level(
            level=alert_level,
            reason=reason,
            triggered_by="aiot_wind_sensor"
        )
        
        restricted_types = strategy_config.get("restricted_types", [])
        priority_types = strategy_config.get("priority_types", [])
        priority_supplies = strategy_config.get("priority_supplies", [])
        priority_skills = strategy_config.get("priority_skills", [])
        special_tasks = strategy_config.get("special_tasks", [])
        
        self._restrict_requests_by_types(restricted_types, "大风天气限制高空作业类活动")
        
        priority_residents = self._identify_priority_residents()
        
        eligible_helpers = self._find_helpers_by_skills_and_supplies(
            priority_skills, priority_supplies
        )
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "strategy": "high_wind_only",
            "strategy_name": "大风应急策略",
            "mode_info": {
                "old_mode": old_mode.value,
                "new_mode": self._current_mode.value,
                "mode_name": mode_name,
                "reason": reason,
                "wind_level": wind_level,
            },
            "alert_level": {
                "old_level": old_alert_level.value,
                "new_level": self._current_alert_level.value,
            },
            "priority_config": {
                "priority_types": priority_types,
                "restricted_types": restricted_types,
                "priority_supplies": priority_supplies,
                "priority_skills": priority_skills,
            },
            "special_tasks": special_tasks,
            "priority_residents": priority_residents,
            "eligible_helpers": eligible_helpers,
            "strategy_description": [
                "【大风模式】重点限制高空作业类互助",
                "【大风模式】增加'防坠物巡查'任务",
                "【大风模式】优先匹配持有抗风物资（防风口罩、护目镜、安全绳、头盔）的居民",
                "【大风模式】优先匹配具备防风技能（高空作业安全、设施检查、防坠物处理）的居民",
            ],
        }
    
    def _activate_dust_strategy(
        self,
        reason: str,
        aqi: float
    ) -> Dict[str, Any]:
        strategy_config = self.response_strategies.get("dust_only", {})
        
        old_mode = self._current_mode
        old_alert_level = self._current_alert_level
        
        self._current_mode = OperatingMode.DUST_SHELTER
        mode_name = "沙尘庇护模式"
        
        mode_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "old_mode": old_mode.value,
            "new_mode": self._current_mode.value,
            "reason": reason,
            "strategy_type": "dust_only",
            "aqi": aqi,
        }
        self._mode_history.append(mode_record)
        
        alert_level = strategy_config.get("alert_level", 2)
        self.set_alert_level(
            level=alert_level,
            reason=reason,
            triggered_by="aiot_aqi_sensor"
        )
        
        restricted_types = strategy_config.get("restricted_types", [])
        priority_types = strategy_config.get("priority_types", [])
        priority_supplies = strategy_config.get("priority_supplies", [])
        priority_skills = strategy_config.get("priority_skills", [])
        special_tasks = strategy_config.get("special_tasks", [])
        
        self._restrict_requests_by_types(restricted_types, "沙尘天气限制非必要户外活动")
        
        priority_residents = self._identify_priority_residents()
        
        eligible_helpers = self._find_helpers_by_skills_and_supplies(
            priority_skills, priority_supplies
        )
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "strategy": "dust_only",
            "strategy_name": "沙尘庇护策略",
            "mode_info": {
                "old_mode": old_mode.value,
                "new_mode": self._current_mode.value,
                "mode_name": mode_name,
                "reason": reason,
                "aqi": aqi,
            },
            "alert_level": {
                "old_level": old_alert_level.value,
                "new_level": self._current_alert_level.value,
            },
            "priority_config": {
                "priority_types": priority_types,
                "restricted_types": restricted_types,
                "priority_supplies": priority_supplies,
                "priority_skills": priority_skills,
            },
            "special_tasks": special_tasks,
            "priority_residents": priority_residents,
            "eligible_helpers": eligible_helpers,
            "strategy_description": [
                "【沙尘模式】重点推送'紧闭门窗'提示与物资配送",
                "【沙尘模式】优先匹配持有防尘物资（N95口罩、医用外科口罩、防尘面罩、净化器滤芯）的居民",
                "【沙尘模式】优先匹配具备防尘技能（空气净化、呼吸道防护、密闭空间防护）的居民",
            ],
        }
    
    def _activate_combined_strategy(
        self,
        reason: str,
        wind_level: int,
        aqi: float
    ) -> Dict[str, Any]:
        strategy_config = self.response_strategies.get("combined", {})
        
        old_mode = self._current_mode
        old_alert_level = self._current_alert_level
        
        self._current_mode = OperatingMode.DUST_SHELTER
        mode_name = "大风沙尘复合模式"
        
        mode_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "old_mode": old_mode.value,
            "new_mode": self._current_mode.value,
            "reason": reason,
            "strategy_type": "combined",
            "wind_level": wind_level,
            "aqi": aqi,
        }
        self._mode_history.append(mode_record)
        
        alert_level = strategy_config.get("alert_level", 3)
        self.set_alert_level(
            level=alert_level,
            reason=reason,
            triggered_by="aiot_combined_sensor"
        )
        
        restricted_types = strategy_config.get("restricted_types", [])
        priority_types = strategy_config.get("priority_types", [])
        priority_supplies = strategy_config.get("priority_supplies", [])
        priority_skills = strategy_config.get("priority_skills", [])
        special_tasks = strategy_config.get("special_tasks", [])
        
        self._restrict_requests_by_types(restricted_types, "大风沙尘复合天气限制户外活动")
        
        priority_residents = self._identify_priority_residents()
        
        eligible_helpers = self._find_helpers_by_skills_and_supplies(
            priority_skills, priority_supplies
        )
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "strategy": "combined",
            "strategy_name": "大风沙尘复合策略",
            "mode_info": {
                "old_mode": old_mode.value,
                "new_mode": self._current_mode.value,
                "mode_name": mode_name,
                "reason": reason,
                "wind_level": wind_level,
                "aqi": aqi,
            },
            "alert_level": {
                "old_level": old_alert_level.value,
                "new_level": self._current_alert_level.value,
            },
            "priority_config": {
                "priority_types": priority_types,
                "restricted_types": restricted_types,
                "priority_supplies": priority_supplies,
                "priority_skills": priority_skills,
            },
            "special_tasks": special_tasks,
            "priority_residents": priority_residents,
            "eligible_helpers": eligible_helpers,
            "strategy_description": [
                "【复合模式】同时激活大风+沙尘双重防护",
                "【复合模式】限制高空作业、交通协助、户外作业",
                "【复合模式】优先防坠物巡查+紧闭门窗提示",
                "【复合模式】警报级别提升至最高（紧急）",
                "【复合模式】匹配兼具防风+防尘物资和技能的居民",
            ],
        }
    
    def _deactivate_all_strategies(self, reason: str) -> Dict[str, Any]:
        old_mode = self._current_mode
        self._current_mode = OperatingMode.NORMAL
        
        mode_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "old_mode": old_mode.value,
            "new_mode": self._current_mode.value,
            "reason": reason,
            "trigger_type": "automatic_recovery",
        }
        self._mode_history.append(mode_record)
        
        self.set_alert_level(
            level=AlertLevel.NORMAL.value,
            reason=reason,
            triggered_by="aiot_recovery"
        )
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "mode_info": {
                "old_mode": old_mode.value,
                "new_mode": self._current_mode.value,
                "reason": reason,
            },
            "recovery_actions": [
                "恢复正常互助请求处理",
                "解除户外活动限制",
                "记录本次应急响应数据",
                "生成响应总结报告",
                "评估物资消耗情况",
            ],
        }
    
    def _restrict_requests_by_types(self, restricted_types: List[str], reason: str):
        for request in self._requests.values():
            if request.status == RequestStatus.PENDING:
                aid_type_name = self._get_aid_type_name(request.aid_type)
                if aid_type_name in restricted_types:
                    request.status = RequestStatus.RESTRICTED
                    request.metadata["restriction_reason"] = reason
                    request.metadata["restricted_at"] = datetime.now().isoformat()
    
    def _find_helpers_by_skills_and_supplies(
        self,
        priority_skills: List[str],
        priority_supplies: List[str]
    ) -> List[Dict]:
        helpers = []
        
        supply_id_to_name = {}
        for cat_name, cat_data in self.supply_categories.items():
            for item in cat_data.get("items", []):
                supply_id_to_name[item["id"]] = item["name"]
        
        for resident in self._residents.values():
            if not resident.is_available:
                continue
            
            matched_skills = []
            for skill in resident.skills:
                if skill in priority_skills:
                    matched_skills.append(skill)
            
            matched_supplies = []
            matched_supply_ids = []
            for supply_id, count in resident.supplies_owned.items():
                supply_name = supply_id_to_name.get(supply_id, supply_id)
                if supply_name in priority_supplies and count > 0:
                    matched_supplies.append({"name": supply_name, "count": count, "id": supply_id})
                    matched_supply_ids.append(supply_id)
            
            if matched_skills or matched_supplies:
                helpers.append({
                    "resident_id": resident.id,
                    "name": resident.name,
                    "block": resident.block,
                    "unit": resident.unit,
                    "location": resident.location,
                    "matched_skills": matched_skills,
                    "matched_supplies": matched_supplies,
                    "skill_count": len(matched_skills),
                    "supply_count": len(matched_supplies),
                    "response_count": resident.response_count,
                })
        
        return sorted(helpers, key=lambda x: (x["skill_count"] + x["supply_count"]), reverse=True)
    
    def get_current_strategy(self) -> Dict[str, Any]:
        if self._current_mode == OperatingMode.HIGH_WIND:
            strategy_config = self.response_strategies.get("high_wind_only", {})
            return {
                "timestamp": datetime.now().isoformat(),
                "active_strategy": "high_wind_only",
                "strategy_name": "大风应急策略",
                "mode": self._current_mode.value,
                "config": strategy_config,
                "description": [
                    "【大风模式】重点限制高空作业类互助",
                    "【大风模式】增加'防坠物巡查'任务",
                    "【大风模式】优先匹配抗风物资和防风技能",
                ],
            }
        elif self._current_mode == OperatingMode.DUST_SHELTER:
            if self._environmental_data:
                is_high_wind = self._environmental_data.wind_level >= self.WIND_LEVEL_THRESHOLD
                is_high_aqi = self._environmental_data.aqi >= self.AQI_THRESHOLD
                if is_high_wind and is_high_aqi:
                    strategy_config = self.response_strategies.get("combined", {})
                    return {
                        "timestamp": datetime.now().isoformat(),
                        "active_strategy": "combined",
                        "strategy_name": "大风沙尘复合策略",
                        "mode": self._current_mode.value,
                        "config": strategy_config,
                        "description": [
                            "【复合模式】同时激活大风+沙尘双重防护",
                            "【复合模式】警报级别最高",
                        ],
                    }
            
            strategy_config = self.response_strategies.get("dust_only", {})
            return {
                "timestamp": datetime.now().isoformat(),
                "active_strategy": "dust_only",
                "strategy_name": "沙尘庇护策略",
                "mode": self._current_mode.value,
                "config": strategy_config,
                "description": [
                    "【沙尘模式】重点推送'紧闭门窗'提示与物资配送",
                    "【沙尘模式】优先匹配防尘物资和技能",
                ],
            }
        else:
            return {
                "timestamp": datetime.now().isoformat(),
                "active_strategy": "normal",
                "strategy_name": "正常模式",
                "mode": self._current_mode.value,
                "config": {},
                "description": [
                    "系统处于正常运行状态",
                    "所有互助类型均可用",
                ],
            }
    
    def get_current_mode(self) -> Dict[str, Any]:
        mode_names = {
            OperatingMode.NORMAL: "正常模式",
            OperatingMode.DUST_SHELTER: "沙尘庇护模式",
            OperatingMode.COLD_SNAP: "倒春寒模式",
            OperatingMode.HIGH_WIND: "大风应急模式",
        }
        
        return {
            "timestamp": datetime.now().isoformat(),
            "current_mode": self._current_mode.value,
            "mode_name": mode_names.get(self._current_mode, "未知模式"),
            "is_emergency_mode": self._current_mode != OperatingMode.NORMAL,
            "mode_history_count": len(self._mode_history),
        }
    
    def get_current_environmental_data(self) -> Dict[str, Any]:
        if not self._environmental_data:
            return {
                "timestamp": datetime.now().isoformat(),
                "data_available": False,
                "message": "暂无环境传感器数据",
            }
        
        env = self._environmental_data
        
        return {
            "timestamp": datetime.now().isoformat(),
            "data_available": True,
            "source": env.source,
            "readings": {
                "wind_speed": env.wind_speed,
                "wind_level": env.wind_level,
                "wind_direction": env.wind_direction,
                "aqi": env.aqi,
                "pm25": env.pm25,
                "pm10": env.pm10,
                "temperature": env.temperature,
                "humidity": env.humidity,
            },
            "threshold_status": {
                "wind_level_threshold": self.WIND_LEVEL_THRESHOLD,
                "is_high_wind": env.wind_level >= self.WIND_LEVEL_THRESHOLD,
                "aqi_threshold": self.AQI_THRESHOLD,
                "is_high_aqi": env.aqi >= self.AQI_THRESHOLD,
            },
        }
    
    def _identify_priority_residents(self) -> List[Dict]:
        priority = []
        
        for resident in self._residents.values():
            if resident.is_elderly_living_alone:
                priority.append({
                    "id": resident.id,
                    "name": resident.name,
                    "block": resident.block,
                    "unit": resident.unit,
                    "location": resident.location,
                    "special_needs": resident.special_needs,
                    "priority_type": "elderly_living_alone",
                })
        
        return sorted(priority, key=lambda x: x["block"])
    
    def _restrict_pending_requests(self):
        for request in self._requests.values():
            if request.status == RequestStatus.PENDING:
                aid_type_name = self._get_aid_type_name(request.aid_type)
                if aid_type_name in self.RESTRICTED_AID_TYPES:
                    request.status = RequestStatus.RESTRICTED
                    request.metadata["restriction_reason"] = "恶劣天气限制非紧急户外活动"
                    request.metadata["restricted_at"] = datetime.now().isoformat()
    
    def _get_aid_type_name(self, aid_type: str) -> str:
        for at in self.aid_types_config:
            if at["id"] == aid_type or at["name"] == aid_type:
                return at["name"]
        return aid_type
    
    def calculate_distance(
        self,
        loc1: Tuple[float, float],
        loc2: Tuple[float, float]
    ) -> float:
        lat1, lon1 = loc1
        lat2, lon2 = loc2
        
        R = 6371.0
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) *
             math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c * 1000
        
        return distance
    
    def get_residents(
        self,
        block: str = None,
        skill: str = None,
        role: str = None,
        available_only: bool = False
    ) -> List[Dict]:
        residents = list(self._residents.values())
        
        if block:
            residents = [r for r in residents if r.block == block]
        
        if skill:
            residents = [r for r in residents if skill in r.skills]
        
        if role:
            residents = [r for r in residents if role in r.roles]
        
        if available_only:
            residents = [r for r in residents if r.is_available]
        
        return [self._resident_to_dict(r) for r in residents]
    
    def _resident_to_dict(self, resident: Resident) -> Dict:
        return {
            "id": resident.id,
            "name": resident.name,
            "block": resident.block,
            "unit": resident.unit,
            "skills": resident.skills,
            "roles": resident.roles,
            "is_available": resident.is_available,
            "join_date": resident.join_date,
            "response_count": resident.response_count,
            "help_received_count": resident.help_received_count,
            "location": resident.location,
            "is_elderly_living_alone": resident.is_elderly_living_alone,
            "special_needs": resident.special_needs,
        }
    
    def create_aid_request(
        self,
        requester_id: str,
        aid_type: str,
        description: str,
        priority: str = "medium",
        metadata: Dict = None
    ) -> Dict[str, Any]:
        if requester_id not in self._residents:
            return {"success": False, "error": "Requester not found"}
        
        requester = self._residents[requester_id]
        
        valid_types = [t["id"] for t in self.aid_types_config]
        if aid_type not in valid_types and aid_type not in [t["name"] for t in self.aid_types_config]:
            return {"success": False, "error": f"Invalid aid type: {aid_type}"}
        
        request_id = str(uuid.uuid4())
        
        request = AidRequest(
            id=request_id,
            requester_id=requester_id,
            requester_name=requester.name,
            aid_type=aid_type,
            description=description,
            priority=priority,
            block=requester.block,
            unit=requester.unit,
            metadata=metadata or {},
        )
        
        self._requests[request_id] = request
        
        matched_helpers = self._find_matching_helpers(request)
        
        return {
            "success": True,
            "request": self._request_to_dict(request),
            "matched_helpers": matched_helpers,
            "alert_level_context": {
                "current_level": self._current_alert_level.value,
                "requires_escalation": self._current_alert_level.value >= 2,
            },
        }
    
    def _find_matching_helpers(self, request: AidRequest) -> List[Dict]:
        helpers = []
        
        is_emergency_mode = self._current_mode != OperatingMode.NORMAL
        
        for aid_type_config in self.aid_types_config:
            if aid_type_config["id"] == request.aid_type or aid_type_config["name"] == request.aid_type:
                break
        else:
            aid_type_config = None
        
        aid_type_name = aid_type_config.get("name", "") if aid_type_config else request.aid_type
        
        if is_emergency_mode:
            if aid_type_name in self.RESTRICTED_AID_TYPES:
                return [{
                    "resident_id": None,
                    "name": "系统限制",
                    "block": request.block,
                    "unit": request.unit,
                    "skills": [],
                    "roles": [],
                    "match_score": 0,
                    "restriction": "恶劣天气下限制非紧急户外活动",
                }]
            
            if aid_type_name in self.PRIORITY_AID_TYPES:
                request.priority = "high"
        
        all_available_residents = [
            r for r in self._residents.values()
            if r.id != request.requester_id and r.is_available
        ]
        
        if is_emergency_mode:
            same_block_residents = [
                r for r in all_available_residents
                if r.block == request.block
            ]
            
            if same_block_residents:
                candidates = same_block_residents
            else:
                candidates = sorted(
                    all_available_residents,
                    key=lambda x: self.calculate_distance(x.location, self._block_coordinates.get(request.block, (0.0, 0.0)))
                )[:5]
        else:
            same_block_residents = [
                r for r in all_available_residents
                if r.block == request.block
            ]
            candidates = same_block_residents if same_block_residents else all_available_residents[:5]
        
        if aid_type_config:
            skill_mapping = {
                "物资共享": ["物资管理"],
                "技能支援": ["急救证书", "电子设备维护"],
                "信息传递": ["通讯设备操作", "组织协调"],
                "陪伴照顾": ["组织协调"],
                "交通协助": ["组织协调"],
            }
            
            required_skills = skill_mapping.get(aid_type_name, [])
            
            if required_skills:
                skilled_residents = [
                    r for r in candidates
                    if any(s in r.skills for s in required_skills)
                ]
                if skilled_residents:
                    candidates = skilled_residents
        
        requester = self._residents.get(request.requester_id)
        requester_location = requester.location if requester else self._block_coordinates.get(request.block, (0.0, 0.0))
        
        for resident in candidates[:10]:
            score = self._calculate_match_score(resident, request, requester_location)
            helpers.append({
                "resident_id": resident.id,
                "name": resident.name,
                "block": resident.block,
                "unit": resident.unit,
                "skills": resident.skills,
                "roles": resident.roles,
                "match_score": score,
                "distance_meters": round(self.calculate_distance(resident.location, requester_location), 2),
            })
        
        return sorted(helpers, key=lambda x: x["match_score"], reverse=True)
    
    def _calculate_match_score(
        self,
        helper: Resident,
        request: AidRequest,
        requester_location: Tuple[float, float] = None
    ) -> float:
        score = 0.0
        is_emergency_mode = self._current_mode != OperatingMode.NORMAL
        
        supply_id_to_name = {}
        supply_id_to_category = {}
        for cat_name, cat_data in self.supply_categories.items():
            for item in cat_data.get("items", []):
                supply_id_to_name[item["id"]] = item["name"]
                supply_id_to_category[item["id"]] = cat_name
        
        if is_emergency_mode:
            if self._current_mode == OperatingMode.HIGH_WIND:
                priority_supply_categories = ["wind_protection"]
                priority_skill_categories = ["wind_related"]
                mode_name = "大风模式"
            elif self._current_mode == OperatingMode.DUST_SHELTER:
                if self._environmental_data:
                    is_high_wind = self._environmental_data.wind_level >= self.WIND_LEVEL_THRESHOLD
                    is_high_aqi = self._environmental_data.aqi >= self.AQI_THRESHOLD
                    if is_high_wind and is_high_aqi:
                        priority_supply_categories = ["wind_protection", "dust_protection"]
                        priority_skill_categories = ["wind_related", "dust_related"]
                        mode_name = "复合模式"
                    else:
                        priority_supply_categories = ["dust_protection"]
                        priority_skill_categories = ["dust_related"]
                        mode_name = "沙尘模式"
                else:
                    priority_supply_categories = ["dust_protection"]
                    priority_skill_categories = ["dust_related"]
                    mode_name = "沙尘模式"
            else:
                priority_supply_categories = ["general_emergency"]
                priority_skill_categories = []
                mode_name = "其他应急模式"
        else:
            priority_supply_categories = ["general_emergency"]
            priority_skill_categories = []
            mode_name = "正常模式"
        
        if requester_location and any(requester_location):
            distance = self.calculate_distance(helper.location, requester_location)
            
            location_weight = self.LOCATION_WEIGHTS["emergency"] if is_emergency_mode else self.LOCATION_WEIGHTS["normal"]
            
            if distance < 50:
                score += location_weight
            elif distance < 100:
                score += location_weight * 0.8
            elif distance < 200:
                score += location_weight * 0.6
            elif distance < 500:
                score += location_weight * 0.4
            else:
                score += location_weight * 0.2
        else:
            if helper.block == request.block:
                location_weight = self.LOCATION_WEIGHTS["emergency"] if is_emergency_mode else self.LOCATION_WEIGHTS["normal"]
                score += location_weight
        
        if is_emergency_mode:
            if helper.roles:
                if "区块长" in helper.roles or "医疗志愿者" in helper.roles or "物资管理员" in helper.roles:
                    score += 30
                else:
                    score += len(helper.roles) * 10
        else:
            if helper.roles:
                score += len(helper.roles) * 10
        
        for skill_cat in priority_skill_categories:
            cat_skills = self.skill_categories.get(skill_cat, [])
            matched_skills = [s for s in helper.skills if s in cat_skills]
            if matched_skills:
                weight = self.SKILL_CATEGORY_WEIGHTS.get(skill_cat, 10)
                score += weight
                for skill in matched_skills:
                    score += 5
        
        for supply_cat in priority_supply_categories:
            cat_supply_ids = [
                item["id"] 
                for item in self.supply_categories.get(supply_cat, {}).get("items", [])
            ]
            matched_supplies = [
                (sid, count) 
                for sid, count in helper.supplies_owned.items() 
                if sid in cat_supply_ids and count > 0
            ]
            if matched_supplies:
                weight = self.SUPPLY_MATCH_WEIGHTS.get(supply_cat, 10)
                score += weight
                total_count = sum(count for _, count in matched_supplies)
                score += min(total_count * 2, 15)
        
        score += helper.response_count * (3 if is_emergency_mode else 2)
        
        if helper.is_elderly_living_alone:
            score -= 10
        
        return min(100.0, score)
    
    def accept_aid_request(
        self,
        request_id: str,
        helper_id: str
    ) -> Dict[str, Any]:
        if request_id not in self._requests:
            return {"success": False, "error": "Request not found"}
        
        if helper_id not in self._residents:
            return {"success": False, "error": "Helper not found"}
        
        request = self._requests[request_id]
        
        if request.status != RequestStatus.PENDING:
            return {
                "success": False,
                "error": f"Request is not pending: current status is {request.status.value}"
            }
        
        helper = self._residents[helper_id]
        
        request.status = RequestStatus.IN_PROGRESS
        request.accepted_by = helper_id
        request.accepted_at = datetime.now().isoformat()
        
        helper.response_count += 1
        
        return {
            "success": True,
            "message": f"{helper.name} 已接受求助请求",
            "request": self._request_to_dict(request),
            "helper_info": self._resident_to_dict(helper),
            "next_steps": [
                "联系求助者确认具体需求",
                "准备所需物资或技能",
                "提供帮助后标记完成",
            ],
        }
    
    def complete_aid_request(
        self,
        request_id: str,
        completion_notes: str = None
    ) -> Dict[str, Any]:
        if request_id not in self._requests:
            return {"success": False, "error": "Request not found"}
        
        request = self._requests[request_id]
        
        if request.status != RequestStatus.IN_PROGRESS:
            return {
                "success": False,
                "error": f"Request is not in progress: current status is {request.status.value}"
            }
        
        request.status = RequestStatus.COMPLETED
        request.completed_at = datetime.now().isoformat()
        
        if request.accepted_by and request.accepted_by in self._residents:
            self._residents[request.accepted_by].response_count += 1
        
        self._residents[request.requester_id].help_received_count += 1
        
        if completion_notes:
            request.metadata["completion_notes"] = completion_notes
        
        reward_ccp = self._calculate_reward(request)
        
        return {
            "success": True,
            "message": "互助请求已完成",
            "request": self._request_to_dict(request),
            "reward": {
                "type": "carbon_credits",
                "amount_ccp": reward_ccp,
                "description": f"完成互助获得 {reward_ccp} 碳汇积分奖励",
            },
        }
    
    def _calculate_reward(self, request: AidRequest) -> int:
        base_reward = 10
        
        priority_multiplier = {
            "low": 0.5,
            "medium": 1.0,
            "high": 1.5,
            "critical": 2.0,
        }.get(request.priority, 1.0)
        
        alert_multiplier = 1.0 + self._current_alert_level.value * 0.5
        
        return int(base_reward * priority_multiplier * alert_multiplier)
    
    def get_aid_requests(
        self,
        status: str = None,
        block: str = None,
        requester_id: str = None
    ) -> List[Dict]:
        requests = list(self._requests.values())
        
        if status:
            try:
                status_enum = RequestStatus(status)
                requests = [r for r in requests if r.status == status_enum]
            except ValueError:
                pass
        
        if block:
            requests = [r for r in requests if r.block == block]
        
        if requester_id:
            requests = [r for r in requests if r.requester_id == requester_id]
        
        return [self._request_to_dict(r) for r in requests]
    
    def _request_to_dict(self, request: AidRequest) -> Dict:
        return {
            "id": request.id,
            "requester_id": request.requester_id,
            "requester_name": request.requester_name,
            "aid_type": request.aid_type,
            "description": request.description,
            "priority": request.priority,
            "status": request.status.value,
            "block": request.block,
            "unit": request.unit,
            "created_at": request.created_at,
            "accepted_by": request.accepted_by,
            "accepted_at": request.accepted_at,
            "completed_at": request.completed_at,
            "metadata": request.metadata,
        }
    
    def get_response_teams(self, team_type: str = None) -> List[Dict]:
        teams = list(self._response_teams.values())
        
        if team_type:
            teams = [t for t in teams if t.type == team_type]
        
        return [self._team_to_dict(t) for t in teams]
    
    def _team_to_dict(self, team: ResponseTeam) -> Dict:
        members = [self._resident_to_dict(self._residents[m]) for m in team.members if m in self._residents]
        
        leader = None
        if team.leader and team.leader in self._residents:
            leader = self._resident_to_dict(self._residents[team.leader])
        
        return {
            "id": team.id,
            "name": team.name,
            "type": team.type,
            "leader": leader,
            "members": members,
            "member_count": len(team.members),
            "is_active": team.is_active,
            "created_at": team.created_at,
        }
    
    def activate_emergency_drill(self, drill_type: str = "dust_storm") -> Dict[str, Any]:
        drill_configs = {
            "dust_storm": {
                "name": "沙尘天气应急演练",
                "description": "模拟沙尘天气下的应急响应流程",
                "steps": [
                    "1. 触发警报提升",
                    "2. 通知所有响应队集结",
                    "3. 检查应急物资",
                    "4. 模拟互助流程",
                    "5. 总结评估",
                ],
            },
            "cold_snap": {
                "name": "倒春寒应急演练",
                "description": "模拟低温天气下的应急响应流程",
                "steps": [
                    "1. 触发警报提升",
                    "2. 检查保暖物资",
                    "3. 确认取暖设备检查",
                    "4. 邻里互助响应",
                    "5. 总结评估",
                ],
            },
        }
        
        drill = drill_configs.get(drill_type, drill_configs["dust_storm"])
        
        old_level = self._current_alert_level
        
        self.set_alert_level(
            level=2,
            reason=f"应急演练: {drill['name']}",
            triggered_by="drill"
        )
        
        active_teams = self.get_response_teams()
        
        pending_requests = self.get_aid_requests(status="pending")
        
        self.set_alert_level(
            level=old_level.value,
            reason="演练结束",
            triggered_by="drill_completion"
        )
        
        return {
            "success": True,
            "drill_info": {
                "type": drill_type,
                "name": drill["name"],
                "description": drill["description"],
                "steps": drill["steps"],
            },
            "drill_results": {
                "teams_activated": len(active_teams),
                "pending_requests_count": len(pending_requests),
                "alert_level_before": old_level.value,
                "alert_level_after": self._current_alert_level.value,
            },
            "recommendations": [
                "定期组织应急演练",
                "更新响应流程",
                "补充应急物资",
                "加强居民应急培训",
            ],
        }
    
    def get_roles_definition(self) -> List[Dict]:
        return self.roles_config
    
    def get_aid_types(self) -> List[Dict]:
        return self.aid_types_config
    
    def get_alert_levels_definition(self) -> List[Dict]:
        return self.alert_levels_config
    
    def get_summary(self) -> Dict[str, Any]:
        pending_count = len([r for r in self._requests.values() if r.status == RequestStatus.PENDING])
        in_progress_count = len([r for r in self._requests.values() if r.status == RequestStatus.IN_PROGRESS])
        completed_count = len([r for r in self._requests.values() if r.status == RequestStatus.COMPLETED])
        restricted_count = len([r for r in self._requests.values() if r.status == RequestStatus.RESTRICTED])
        
        available_residents = len([r for r in self._residents.values() if r.is_available])
        total_response_count = sum(r.response_count for r in self._residents.values())
        total_help_received = sum(r.help_received_count for r in self._residents.values())
        
        elderly_count = len([r for r in self._residents.values() if r.is_elderly_living_alone])
        
        level_config = next(
            (l for l in self.alert_levels_config if l["level"] == self._current_alert_level.value),
            self.alert_levels_config[0]
        )
        
        mode_info = self.get_current_mode()
        
        env_info = self.get_current_environmental_data()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "network_name": "邻里共生网",
            "current_status": {
                "alert_level": self._current_alert_level.value,
                "level_name": level_config.get("name"),
                "level_color": level_config.get("color"),
                "required_actions": level_config.get("actions", []),
                "operating_mode": mode_info.get("current_mode"),
                "mode_name": mode_info.get("mode_name"),
                "is_emergency_mode": mode_info.get("is_emergency_mode"),
            },
            "environmental_sensing": {
                "data_available": env_info.get("data_available", False),
                "readings": env_info.get("readings", {}),
                "threshold_status": env_info.get("threshold_status", {}),
            },
            "community_overview": {
                "total_residents": len(self._residents),
                "available_residents": available_residents,
                "elderly_living_alone": elderly_count,
                "total_response_teams": len(self._response_teams),
                "active_teams": len([t for t in self._response_teams.values() if t.is_active]),
            },
            "aid_requests_stats": {
                "total_requests": len(self._requests),
                "pending": pending_count,
                "in_progress": in_progress_count,
                "completed": completed_count,
                "restricted": restricted_count,
            },
            "community_metrics": {
                "total_responses_given": total_response_count,
                "total_help_received": total_help_received,
                "mutual_aid_ratio": round(total_response_count / max(1, len(self._residents)), 2),
            },
            "aiot_driven_features": {
                "description": "环境物联网驱动的动态阈值机制",
                "thresholds": {
                    "wind_level_threshold": self.WIND_LEVEL_THRESHOLD,
                    "aqi_threshold": self.AQI_THRESHOLD,
                },
                "priority_aid_types": list(self.PRIORITY_AID_TYPES),
                "restricted_aid_types": list(self.RESTRICTED_AID_TYPES),
                "location_weights": self.LOCATION_WEIGHTS,
            },
            "system_design": {
                "description": "邻里共生网 - 环境感知的动态生存网络",
                "upgrade": {
                    "from": "人工触发的静态预案",
                    "to": "环境感知的动态生存网络",
                },
                "core_mechanisms": [
                    "AIoT环境物联网驱动",
                    "动态阈值自动触发",
                    "沙尘庇护模式",
                    "地理位置邻近度权重匹配",
                    "警报分级响应系统",
                    "技能匹配的互助请求系统",
                    "响应队组织架构",
                    "碳汇积分奖励机制",
                    "应急演练系统",
                ],
                "climate_adaptive_features": [
                    "沙尘天气响应",
                    "倒春寒天气响应",
                    "极端大风响应",
                    "动态阈值自动切换",
                ],
                "behavioral_economics_design": [
                    "社会声誉系统",
                    "积分奖励机制",
                    "社区互助文化培育",
                    "地理位置优先匹配",
                ],
            },
        }


if __name__ == "__main__":
    print("测试邻里共生网互助响应机制...")
    
    network = NeighborhoodNetwork()
    
    print("\n1. 系统信息:")
    summary = network.get_summary()
    print(f"   名称: {summary['network_name']}")
    print(f"   当前警报级别: {summary['current_status']['level_name']} ({summary['current_status']['alert_level']})")
    print(f"   警报颜色: {summary['current_status']['level_color']}")
    
    print("\n2. 社区概况:")
    overview = summary['community_overview']
    print(f"   居民总数: {overview['total_residents']}人")
    print(f"   可响应居民: {overview['available_residents']}人")
    print(f"   响应队数量: {overview['total_response_teams']}支")
    print(f"   活跃响应队: {overview['active_teams']}支")
    
    print("\n3. 居民列表:")
    residents = network.get_residents()
    for r in residents:
        roles_str = ", ".join(r["roles"]) if r["roles"] else "无"
        skills_str = ", ".join(r["skills"]) if r["skills"] else "无"
        print(f"   [{r['block']}区] {r['name']} (ID: {r['id']})")
        print(f"     角色: {roles_str}")
        print(f"     技能: {skills_str}")
        print(f"     响应次数: {r['response_count']}, 受助次数: {r['help_received_count']}")
    
    print("\n4. 响应队列表:")
    teams = network.get_response_teams()
    for team in teams:
        leader_name = team['leader']['name'] if team['leader'] else "无"
        print(f"   [{team['type']}] {team['name']} (ID: {team['id']})")
        print(f"     队长: {leader_name}")
        print(f"     成员数: {team['member_count']}人")
        print(f"     成员: {', '.join([m['name'] for m in team['members']])}")
    
    print("\n5. 可提供的互助类型:")
    aid_types = network.get_aid_types()
    for at in aid_types:
        print(f"   {at['id']}: {at['name']}")
        print(f"     描述: {at['description']}")
    
    print("\n6. 警报级别定义:")
    alert_levels = network.get_alert_levels_definition()
    for level in alert_levels:
        actions_str = ", ".join(level['actions']) if level['actions'] else "无"
        print(f"   级别 {level['level']}: {level['name']} ({level['color']})")
        print(f"     行动: {actions_str}")
    
    print("\n7. 创建互助请求:")
    request = network.create_aid_request(
        requester_id="res_005",
        aid_type="aid_001",
        description="需要口罩和饮用水，家中老人需要照顾",
        priority="high",
        metadata={"elderly_care": True, "items_needed": ["mask", "water"]}
    )
    
    if request["success"]:
        print(f"   请求ID: {request['request']['id']}")
        print(f"   求助者: {request['request']['requester_name']}")
        print(f"   类型: {request['request']['aid_type']}")
        print(f"   描述: {request['request']['description']}")
        print(f"   优先级: {request['request']['priority']}")
        print(f"   状态: {request['request']['status']}")
        
        print(f"\n   匹配的帮助者:")
        for helper in request['matched_helpers']:
            print(f"     {helper['name']} ({helper['block']}区), 匹配分数: {helper['match_score']}")
            if helper['skills']:
                print(f"       技能: {', '.join(helper['skills'])}")
    
    print("\n8. 接受互助请求:")
    if request["success"]:
        request_id = request['request']['id']
        accept = network.accept_aid_request(
            request_id=request_id,
            helper_id="res_001"
        )
        
        if accept["success"]:
            print(f"   成功: {accept['message']}")
            print(f"   帮助者: {accept['helper_info']['name']}")
            print(f"   请求状态: {accept['request']['status']}")
            print(f"   接受时间: {accept['request']['accepted_at']}")
            
            print(f"\n   下一步:")
            for step in accept['next_steps']:
                print(f"     - {step}")
    
    print("\n9. 完成互助请求:")
    if request["success"]:
        complete = network.complete_aid_request(
            request_id=request_id,
            completion_notes="已提供口罩和饮用水，老人已照顾老人2小时"
        )
        
        if complete["success"]:
            print(f"   成功: {complete['message']}")
            print(f"   请求状态: {complete['request']['status']}")
            print(f"   完成时间: {complete['request']['completed_at']}")
            print(f"   奖励: {complete['reward']['amount_ccp']} CCP")
            print(f"   说明: {complete['reward']['description']}")
    
    print("\n10. 查看所有请求:")
    all_requests = network.get_aid_requests()
    for req in all_requests:
        print(f"   [{req['status']}] {req['requester_name']} - {req['aid_type']}")
        print(f"     ID: {req['id']}, 优先级: {req['priority']}")
    
    print("\n11. 提升警报级别 (模拟沙尘天气):")
    alert_up = network.set_alert_level(
        level=2,
        reason="气象预警：预计未来2小时将有沙尘天气",
        triggered_by="weather_forecast"
    )
    
    if alert_up["success"]:
        print(f"   成功: {alert_up['message']}")
        print(f"   新级别: {alert_up['level_info']['name']} ({alert_up['level_info']['level']})")
        print(f"   颜色: {alert_up['level_info']['color']}")
        print(f"   需要行动: {', '.join(alert_up['level_info']['required_actions'])}")
        print(f"   通知方式: {alert_up['notifications_sent']['method']}")
        print(f"   通知人数: {alert_up['notifications_sent']['count']}")
    
    print("\n12. 应急演练:")
    drill = network.activate_emergency_drill(drill_type="dust_storm")
    
    if drill["success"]:
        print(f"   演练类型: {drill['drill_info']['name']}")
        print(f"   描述: {drill['drill_info']['description']}")
        print(f"   激活响应队: {drill['drill_results']['teams_activated']}支")
        print(f"   待处理请求: {drill['drill_results']['pending_requests_count']}个")
        
        print(f"\n   建议:")
        for rec in drill['recommendations']:
            print(f"     - {rec}")
    
    print("\n13. 系统统计摘要:")
    final_summary = network.get_summary()
    
    print(f"   互助请求统计:")
    stats = final_summary['aid_requests_stats']
    print(f"     总请求数: {stats['total_requests']}")
    print(f"     待处理: {stats['pending']}, 进行中: {stats['in_progress']}, 已完成: {stats['completed']}")
    
    print(f"\n   社区指标:")
    metrics = final_summary['community_metrics']
    print(f"     总响应次数: {metrics['total_responses_given']}")
    print(f"     总受助次数: {metrics['total_help_received']}")
    print(f"     互助率: {metrics['mutual_aid_ratio']:.2f}")
    
    print("\n14. 系统设计说明:")
    design = final_summary['system_design']
    print(f"   描述: {design['description']}")
    
    print(f"\n   核心机制:")
    for mechanism in design['core_mechanisms']:
        print(f"     - {mechanism}")
    
    print(f"\n   气候适应性特性:")
    for feature in design['climate_adaptive_features']:
        print(f"     - {feature}")
    
    print(f"\n   行为经济学设计:")
    for feature in design['behavioral_economics_design']:
        print(f"     - {feature}")
