from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
import random
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rl_engine import (
    ChangchunSpringSimulator,
    ClimateResilienceGym,
    ResilienceAgent,
    ActionType,
)
from satellite import StarlinkCommLayer, NetworkStatus
from blockchain import PolygonTokenSystem


@dataclass
class UserProfile:
    user_id: str
    name: str
    wallet_address: str
    role: str
    skills: List[str] = field(default_factory=list)
    reputation_score: float = 0.0
    total_actions: int = 0
    carbon_contributions: float = 0.0
    nfts_owned: List[str] = field(default_factory=list)
    joined_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class MetaverseEvent:
    event_id: str
    event_type: str
    timestamp: str
    participants: List[str]
    rewards: Dict[str, Any]
    metadata: Dict[str, Any]


class MetaverseEcosystem:
    SYSTEM_VERSION = "1.0.0-META"
    
    def __init__(
        self,
        community_name: str = "Changchun Climate Resilience Metaverse",
        community_lat: float = 43.88,
        community_lon: float = 125.35,
    ):
        self.community_name = community_name
        self.community_lat = community_lat
        self.community_lon = community_lon
        
        self.weather_simulator = ChangchunSpringSimulator()
        self.climate_gym = ClimateResilienceGym()
        self.resilience_agent = ResilienceAgent(
            state_dim=ClimateResilienceGym.OBSERVATION_DIM,
            action_dim=ClimateResilienceGym.ACTION_DIM,
        )
        
        self.communication_layer = StarlinkCommLayer(
            community_lat=community_lat,
            community_lon=community_lon,
            community_name=community_name,
        )
        
        self.token_system = PolygonTokenSystem(
            chain_name=community_name,
            community_lat=community_lat,
            community_lon=community_lon,
        )
        
        self.users: Dict[str, UserProfile] = {}
        self.events: List[MetaverseEvent] = []
        
        self.treasury_wallet = self.token_system.contract_addresses.get("Treasury")
        
        self.system_metrics = {
            "total_transactions": 0,
            "total_messages_sent": 0,
            "total_agents_trained": 0,
            "total_events_created": 0,
            "total_carbon_minted": 0.0,
            "total_nfts_minted": 0,
        }
        
        self._initialize_system_users()
    
    def _initialize_system_users(self):
        users_data = [
            {"id": "user_001", "name": "张三", "role": "区块长", "skills": ["组织协调", "急救证书"], "initial_ccxp": 100.0},
            {"id": "user_002", "name": "李四", "role": "物资管理员", "skills": ["物资管理"], "initial_ccxp": 80.0},
            {"id": "user_003", "name": "王五", "role": "通讯联络员", "skills": ["通讯设备操作"], "initial_ccxp": 60.0},
            {"id": "user_004", "name": "赵六", "role": "技术支持", "skills": ["电子设备维护"], "initial_ccxp": 70.0},
            {"id": "user_005", "name": "钱七", "role": "居民", "skills": [], "initial_ccxp": 50.0},
            {"id": "user_006", "name": "孙八", "role": "医疗志愿者", "skills": ["急救证书"], "initial_ccxp": 90.0},
        ]
        
        for user_data in users_data:
            wallet_result = self.token_system.create_wallet(
                owner=user_data["name"],
                initial_ccxp=user_data["initial_ccxp"],
            )
            
            profile = UserProfile(
                user_id=user_data["id"],
                name=user_data["name"],
                wallet_address=wallet_result["address"],
                role=user_data["role"],
                skills=user_data["skills"],
                reputation_score=user_data["initial_ccxp"] / 10.0,
            )
            
            self.users[user_data["id"]] = profile
    
    def train_resilience_agent(
        self,
        num_episodes: int = 500,
        verbose: bool = True,
    ) -> Dict[str, Any]:
        if verbose:
            print(f"开始训练 ResilienceAgent 智能体，共 {num_episodes} 个回合...")
        
        training_result = self.resilience_agent.train_on_environment(
            env=self.climate_gym,
            num_episodes=num_episodes,
            verbose=verbose,
        )
        
        self.system_metrics["total_agents_trained"] += 1
        
        return {
            "success": True,
            "training_result": training_result,
            "agent_info": self.resilience_agent.get_statistics(),
        }
    
    def get_ai_prediction(
        self,
        weather_data: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        if weather_data is None:
            weather_data = self.weather_simulator.generate_hourly_weather()
        
        prediction = self.resilience_agent.predict_aid_demand(weather_data)
        
        return {
            "success": True,
            "ai_prediction": prediction,
            "source_weather": weather_data,
            "agent_info": {
                "total_training_steps": self.resilience_agent.total_steps,
                "episodes_completed": self.resilience_agent.episodes_completed,
            },
        }
    
    def process_environmental_event(
        self,
        weather_data: Dict[str, Any] = None,
        use_ai_prediction: bool = True,
    ) -> Dict[str, Any]:
        if weather_data is None:
            weather_data = self.weather_simulator.generate_hourly_weather()
        
        is_high_wind = weather_data.get("events", {}).get("high_wind", False)
        is_dust_storm = weather_data.get("events", {}).get("dust_storm", False)
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "weather_data": weather_data,
            "is_high_wind": is_high_wind,
            "is_dust_storm": is_dust_storm,
            "severity": weather_data.get("severity_score", 0.0),
        }
        
        if is_high_wind or is_dust_storm:
            alert_level = "critical" if (is_high_wind and is_dust_storm) else "warning"
            
            comm_result = self.communication_layer.broadcast_weather_alert(
                weather_data=weather_data,
                alert_level=alert_level,
            )
            results["communication"] = comm_result
            self.system_metrics["total_messages_sent"] += 1
            
            if use_ai_prediction:
                ai_result = self.get_ai_prediction(weather_data)
                results["ai_prediction"] = ai_result
                
                action_meaning = ai_result.get("ai_prediction", {}).get("action_meaning", "")
                if "部署" in action_meaning or "动员" in action_meaning:
                    event = self._create_emergency_event(weather_data, ai_result)
                    results["emergency_event"] = event
        
        return results
    
    def _create_emergency_event(
        self,
        weather_data: Dict[str, Any],
        ai_prediction: Dict[str, Any],
    ) -> MetaverseEvent:
        import uuid
        
        event = MetaverseEvent(
            event_id=f"EVT-{uuid.uuid4().hex[:8]}",
            event_type="emergency_response",
            timestamp=datetime.now().isoformat(),
            participants=[],
            rewards={"ccxp_base": 50.0, "nft_eligible": True},
            metadata={
                "weather_data": weather_data,
                "ai_prediction": ai_prediction,
            },
        )
        
        self.events.append(event)
        self.system_metrics["total_events_created"] += 1
        
        return event
    
    def record_eco_action(
        self,
        user_id: str,
        action_type: str,
        carbon_amount: float = 0.0,
        description: str = "",
    ) -> Dict[str, Any]:
        if user_id not in self.users:
            return {"success": False, "error": "User not found"}
        
        user = self.users[user_id]
        
        activity_mapping = {
            "wind_planting": "wind_planting",
            "tree_planting": "wind_planting",
            "dust_delivery": "dust_delivery",
            "elderly_check": "elderly_check",
            "extreme_weather": "extreme_weather",
            "any": "total_actions",
        }
        
        activity_type = activity_mapping.get(action_type, "total_actions")
        
        activity_result = self.token_system.record_activity(
            user_address=user.wallet_address,
            activity_type=activity_type,
            carbon_contribution=carbon_amount,
            metadata={"action_type": action_type, "description": description},
        )
        
        user.total_actions += 1
        user.carbon_contributions += carbon_amount
        
        achievements_earned = []
        if activity_result.get("achievements_earned"):
            for achievement in activity_result["achievements_earned"]:
                if achievement.get("token_id"):
                    user.nfts_owned.append(achievement["token_id"])
                    self.system_metrics["total_nfts_minted"] += 1
                achievements_earned.append(achievement)
        
        if carbon_amount > 0:
            credit_result = self.token_system.mint_carbon_credit(
                owner_address=user.wallet_address,
                amount=carbon_amount,
                source_type=action_type,
                metadata={"user_id": user_id, "description": description},
            )
            self.system_metrics["total_carbon_minted"] += carbon_amount
        else:
            credit_result = None
        
        user.reputation_score = min(100.0, user.reputation_score + (carbon_amount * 0.1))
        
        return {
            "success": True,
            "user_id": user_id,
            "user_name": user.name,
            "action_type": action_type,
            "description": description,
            "carbon_contribution": carbon_amount,
            "activity_result": activity_result,
            "carbon_credit": credit_result,
            "achievements_earned": achievements_earned,
            "user_stats": {
                "total_actions": user.total_actions,
                "total_carbon": user.carbon_contributions,
                "reputation": user.reputation_score,
                "nft_count": len(user.nfts_owned),
            },
        }
    
    def transfer_ccxp(
        self,
        from_user_id: str,
        to_user_id: str,
        amount: float,
        reason: str = "transfer",
    ) -> Dict[str, Any]:
        if from_user_id not in self.users:
            return {"success": False, "error": "Sender user not found"}
        if to_user_id not in self.users:
            return {"success": False, "error": "Receiver user not found"}
        
        from_user = self.users[from_user_id]
        to_user = self.users[to_user_id]
        
        transfer_result = self.token_system.transfer_ccxp(
            from_address=from_user.wallet_address,
            to_address=to_user.wallet_address,
            amount=amount,
            reason=reason,
        )
        
        if transfer_result.get("success"):
            self.system_metrics["total_transactions"] += 1
        
        return {
            "success": transfer_result.get("success", False),
            "from": {"user_id": from_user_id, "name": from_user.name},
            "to": {"user_id": to_user_id, "name": to_user.name},
            "amount": amount,
            "reason": reason,
            "transaction": transfer_result,
        }
    
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        if user_id not in self.users:
            return {"success": False, "error": "User not found"}
        
        user = self.users[user_id]
        wallet_info = self.token_system.get_wallet_info(user.wallet_address)
        
        nft_details = []
        for nft_id in user.nfts_owned:
            nft = self.token_system.nfts.get(nft_id)
            if nft:
                nft_details.append({
                    "token_id": nft.token_id,
                    "name": nft.name,
                    "rarity": nft.rarity,
                    "minted_at": nft.minted_at,
                })
        
        return {
            "success": True,
            "user_id": user_id,
            "name": user.name,
            "role": user.role,
            "skills": user.skills,
            "reputation_score": user.reputation_score,
            "wallet_address": user.wallet_address,
            "balance": wallet_info.get("balance", {}),
            "activity_stats": {
                "total_actions": user.total_actions,
                "carbon_contributions": user.carbon_contributions,
                "nft_count": len(user.nfts_owned),
            },
            "nfts_owned": nft_details,
            "joined_at": user.joined_at,
        }
    
    def check_communication_network(self) -> Dict[str, Any]:
        status = self.communication_layer.update_network_status()
        
        pending = self.communication_layer.process_pending_messages()
        
        satellites = self.communication_layer.get_satellite_info()
        
        stats = self.communication_layer.get_statistics()
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "network_status": status,
            "pending_messages": pending,
            "satellite_info": satellites,
            "communication_statistics": stats,
        }
    
    def get_system_overview(self) -> Dict[str, Any]:
        chain_info = self.token_system.get_chain_info()
        
        agent_info = self.resilience_agent.get_statistics()
        
        comm_stats = self.communication_layer.get_statistics()
        
        weather_stats = self.weather_simulator.get_statistics()
        
        user_summaries = []
        for user_id, user in self.users.items():
            user_summaries.append({
                "user_id": user_id,
                "name": user.name,
                "role": user.role,
                "reputation": user.reputation_score,
                "total_actions": user.total_actions,
                "carbon_contributions": user.carbon_contributions,
                "nft_count": len(user.nfts_owned),
            })
        
        return {
            "success": True,
            "system_name": self.community_name,
            "system_version": self.SYSTEM_VERSION,
            "timestamp": datetime.now().isoformat(),
            "architecture": {
                "description": "集生态修复、社区互助与生存韧性于一体的智慧治理元宇宙",
                "core_components": [
                    {
                        "name": "ClimateResilienceGym",
                        "type": "强化学习环境",
                        "description": "基于长春春季风沙数据的马尔可夫决策过程环境",
                    },
                    {
                        "name": "ResilienceAgent",
                        "type": "DQN智能体",
                        "description": "预测互助需求的强化学习智能体",
                    },
                    {
                        "name": "StarlinkCommLayer",
                        "type": "卫星通信冗余层",
                        "description": "地面网络中断时的应急通信",
                    },
                    {
                        "name": "PolygonTokenSystem",
                        "type": "区块链碳汇通证",
                        "description": "碳汇积分与NFT成就铸币系统",
                    },
                ],
            },
            "system_metrics": self.system_metrics.copy(),
            "blockchain": {
                "chain_name": chain_info.get("chain_name"),
                "block_height": chain_info.get("block_height"),
                "total_wallets": chain_info.get("statistics", {}).get("total_wallets", 0),
                "total_transactions": chain_info.get("statistics", {}).get("total_transactions", 0),
                "total_nfts": chain_info.get("statistics", {}).get("total_nfts", 0),
                "token_info": chain_info.get("token_info", {}),
            },
            "reinforcement_learning": {
                "agent_info": agent_info,
                "gym_config": {
                    "observation_dim": ClimateResilienceGym.OBSERVATION_DIM,
                    "action_dim": ClimateResilienceGym.ACTION_DIM,
                    "wind_threshold": ClimateResilienceGym.WIND_LEVEL_THRESHOLD,
                    "aqi_threshold": ClimateResilienceGym.AQI_THRESHOLD,
                },
            },
            "communication": {
                "ground_network": comm_stats.get("network_status", {}).get("ground", "unknown"),
                "satellite_network": comm_stats.get("network_status", {}).get("satellite", "unknown"),
                "total_messages": comm_stats.get("message_statistics", {}).get("total_sent", 0),
                "downtime_minutes": comm_stats.get("downtime", {}).get("total_downtime_minutes", 0),
            },
            "community_users": {
                "total_users": len(self.users),
                "users": user_summaries,
            },
            "weather_simulation": weather_stats,
            "evolution_path": {
                "from": "功能性应用",
                "to": "具备自我进化与经济激励价值的元宇宙生态",
                "key_upgrades": [
                    "强化学习动态博弈引擎",
                    "Starlink低轨卫星应急通信",
                    "Polygon区块链碳汇通证体系",
                    "NFT成就铸币",
                    "社区声誉系统",
                ],
            },
        }
