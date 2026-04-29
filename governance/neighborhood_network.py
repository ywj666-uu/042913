from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
import uuid
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import NEIGHBORHOOD_NETWORK_CONFIG


class AlertLevel(Enum):
    NORMAL = 0
    WARNING = 1
    ALERT = 2
    EMERGENCY = 3


class RequestStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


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
    def __init__(self):
        self.config = NEIGHBORHOOD_NETWORK_CONFIG
        
        self.roles_config = self.config.get("roles", [])
        self.alert_levels_config = self.config.get("alert_levels", [])
        self.aid_types_config = self.config.get("mutual_aid_types", [])
        
        self._residents: Dict[str, Resident] = {}
        self._requests: Dict[str, AidRequest] = {}
        self._response_teams: Dict[str, ResponseTeam] = {}
        
        self._current_alert_level: AlertLevel = AlertLevel.NORMAL
        self._alert_history: List[Dict] = []
        
        self._initialize_mock_data()
    
    def _initialize_mock_data(self):
        mock_residents = [
            {"id": "res_001", "name": "张三", "block": "A", "unit": "101", "skills": ["组织协调", "急救证书"], "roles": ["区块长", "医疗志愿者"]},
            {"id": "res_002", "name": "李四", "block": "A", "unit": "201", "skills": ["物资管理"], "roles": ["物资管理员"]},
            {"id": "res_003", "name": "王五", "block": "B", "unit": "102", "skills": ["通讯设备操作"], "roles": ["通讯联络员"]},
            {"id": "res_004", "name": "赵六", "block": "B", "unit": "203", "skills": ["电子设备维护"], "roles": ["技术支持"]},
            {"id": "res_005", "name": "钱七", "block": "A", "unit": "302", "skills": [], "roles": []},
            {"id": "res_006", "name": "孙八", "block": "C", "unit": "101", "skills": ["急救证书"], "roles": ["医疗志愿者"]},
        ]
        
        for data in mock_residents:
            self._residents[data["id"]] = Resident(
                id=data["id"],
                name=data["name"],
                block=data["block"],
                unit=data["unit"],
                skills=data["skills"],
                roles=data["roles"],
            )
        
        teams = [
            {"id": "team_001", "name": "A区块响应队", "type": "block_response", "leader": "res_001", "members": ["res_001", "res_002", "res_005"]},
            {"id": "team_002", "name": "医疗支援队", "type": "medical", "leader": "res_001", "members": ["res_001", "res_006"]},
            {"id": "team_003", "name": "技术支援队", "type": "technical", "leader": "res_004", "members": ["res_003", "res_004"]},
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
        
        for aid_type_config in self.aid_types_config:
            if aid_type_config["id"] == request.aid_type or aid_type_config["name"] == request.aid_type:
                break
        else:
            aid_type_config = None
        
        same_block_residents = [
            r for r in self._residents.values()
            if r.id != request.requester_id and r.block == request.block and r.is_available
        ]
        
        if aid_type_config:
            type_name = aid_type_config.get("name", "")
            skill_mapping = {
                "物资共享": ["物资管理"],
                "技能支援": ["急救证书", "电子设备维护"],
                "信息传递": ["通讯设备操作", "组织协调"],
                "陪伴照顾": ["组织协调"],
                "交通协助": ["组织协调"],
            }
            
            required_skills = skill_mapping.get(type_name, [])
            
            if required_skills:
                same_block_residents = [
                    r for r in same_block_residents
                    if any(s in r.skills for s in required_skills)
                ] or same_block_residents
        
        for resident in same_block_residents[:5]:
            helpers.append({
                "resident_id": resident.id,
                "name": resident.name,
                "block": resident.block,
                "unit": resident.unit,
                "skills": resident.skills,
                "roles": resident.roles,
                "match_score": self._calculate_match_score(resident, request),
            })
        
        return sorted(helpers, key=lambda x: x["match_score"], reverse=True)
    
    def _calculate_match_score(self, helper: Resident, request: AidRequest) -> float:
        score = 0.0
        
        if helper.block == request.block:
            score += 50
        
        score += helper.response_count * 2
        
        if helper.roles:
            score += len(helper.roles) * 10
        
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
        
        available_residents = len([r for r in self._residents.values() if r.is_available])
        total_response_count = sum(r.response_count for r in self._residents.values())
        total_help_received = sum(r.help_received_count for r in self._residents.values())
        
        level_config = next(
            (l for l in self.alert_levels_config if l["level"] == self._current_alert_level.value),
            self.alert_levels_config[0]
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "network_name": "邻里共生网",
            "current_status": {
                "alert_level": self._current_alert_level.value,
                "level_name": level_config.get("name"),
                "level_color": level_config.get("color"),
                "required_actions": level_config.get("actions", []),
            },
            "community_overview": {
                "total_residents": len(self._residents),
                "available_residents": available_residents,
                "total_response_teams": len(self._response_teams),
                "active_teams": len([t for t in self._response_teams.values() if t.is_active]),
            },
            "aid_requests_stats": {
                "total_requests": len(self._requests),
                "pending": pending_count,
                "in_progress": in_progress_count,
                "completed": completed_count,
            },
            "community_metrics": {
                "total_responses_given": total_response_count,
                "total_help_received": total_help_received,
                "mutual_aid_ratio": round(total_response_count / max(1, len(self._residents)), 2),
            },
            "system_design": {
                "description": "邻里共生网 - 极端天气下的社区互助响应机制",
                "core_mechanisms": [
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
                ],
                "behavioral_economics_design": [
                    "社会声誉系统",
                    "积分奖励机制",
                    "社区互助文化培育",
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
