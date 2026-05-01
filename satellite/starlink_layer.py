from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import uuid
import sys
import os


class NetworkStatus(Enum):
    ONLINE = "online"
    DEGRADED = "degraded"
    OFFLINE = "offline"


class SatelliteStatus(Enum):
    VISIBLE = "visible"
    RISING = "rising"
    SETTING = "setting"
    BELOW_HORIZON = "below_horizon"


@dataclass
class Satellite:
    id: str
    name: str
    latitude: float
    longitude: float
    altitude: float
    status: SatelliteStatus
    signal_strength: float
    azimuth: float
    elevation: float
    last_update: str


@dataclass
class CommunicationLog:
    id: str
    timestamp: str
    source: str
    destination: str
    message_type: str
    status: str
    latency_ms: float
    data_size_kb: float
    error_message: Optional[str] = None


@dataclass
class EmergencyMessage:
    id: str
    timestamp: str
    priority: str
    message_type: str
    content: Dict[str, Any]
    source_block: str
    destination: Optional[str] = None
    acknowledged: bool = False
    acknowledged_at: Optional[str] = None


class StarlinkCommLayer:
    STARLINK_LATENCY_LOW_MS = 20
    STARLINK_LATENCY_HIGH_MS = 150
    
    STARLINK_BANDWIDTH_LOW_MBPS = 50
    STARLINK_BANDWIDTH_HIGH_MBPS = 500
    
    GROUND_NETWORK_FAIL_PROBABILITY = 0.05
    
    SATELLITE_PASS_INTERVAL_MINUTES = 90
    
    PRIORITY_WEIGHTS = {
        "critical": 1.0,
        "high": 0.8,
        "medium": 0.5,
        "low": 0.2,
    }
    
    MESSAGE_TYPES = {
        "emergency_alert": {"priority": "critical", "size_kb": 0.5},
        "aid_request": {"priority": "high", "size_kb": 2.0},
        "weather_alert": {"priority": "high", "size_kb": 1.0},
        "supply_update": {"priority": "medium", "size_kb": 3.0},
        "carbon_update": {"priority": "medium", "size_kb": 1.0},
        "community_message": {"priority": "low", "size_kb": 5.0},
        "status_heartbeat": {"priority": "low", "size_kb": 0.1},
    }
    
    def __init__(
        self,
        community_lat: float = 43.88,
        community_lon: float = 125.35,
        community_name: str = "Changchun Community",
        use_simulation: bool = True,
    ):
        self.community_lat = community_lat
        self.community_lon = community_lon
        self.community_name = community_name
        self.use_simulation = use_simulation
        
        self.ground_network_status = NetworkStatus.ONLINE
        self.satellite_network_status = NetworkStatus.ONLINE
        
        self.visible_satellites: List[Satellite] = []
        self.communication_logs: List[CommunicationLog] = []
        self.emergency_messages: List[EmergencyMessage] = []
        
        self.pending_messages: List[EmergencyMessage] = []
        
        self.ground_network_downtime_start: Optional[datetime] = None
        self.total_downtime_seconds = 0
        
        self.statistics = {
            "total_messages_sent": 0,
            "total_messages_via_satellite": 0,
            "total_messages_via_ground": 0,
            "total_latency_ms": 0,
            "network_failures": 0,
            "satellite_handovers": 0,
        }
        
        self._initialize_satellites()
    
    def _initialize_satellites(self):
        satellite_names = [
            "Starlink-1001", "Starlink-1005", "Starlink-1012",
            "Starlink-1023", "Starlink-1035", "Starlink-1048",
        ]
        
        for i, name in enumerate(satellite_names):
            azimuth = random.uniform(0, 360)
            elevation = random.uniform(20, 80)
            
            if elevation < 10:
                status = SatelliteStatus.BELOW_HORIZON
            elif elevation < 30:
                status = SatelliteStatus.RISING if random.random() > 0.5 else SatelliteStatus.SETTING
            else:
                status = SatelliteStatus.VISIBLE
            
            signal_strength = 0.0
            if status == SatelliteStatus.VISIBLE:
                signal_strength = random.uniform(0.7, 1.0)
            elif status in [SatelliteStatus.RISING, SatelliteStatus.SETTING]:
                signal_strength = random.uniform(0.3, 0.7)
            
            self.visible_satellites.append(Satellite(
                id=f"SL-{1001 + i}",
                name=name,
                latitude=self.community_lat + random.uniform(-5, 5),
                longitude=self.community_lon + random.uniform(-10, 10),
                altitude=550 + random.uniform(-20, 20),
                status=status,
                signal_strength=signal_strength,
                azimuth=azimuth,
                elevation=elevation,
                last_update=datetime.now().isoformat(),
            ))
    
    def update_network_status(self) -> Dict[str, Any]:
        ground_failure = random.random() < self.GROUND_NETWORK_FAIL_PROBABILITY
        
        old_ground_status = self.ground_network_status
        
        if ground_failure:
            if self.ground_network_status == NetworkStatus.ONLINE:
                self.ground_network_status = NetworkStatus.DEGRADED
            elif self.ground_network_status == NetworkStatus.DEGRADED:
                self.ground_network_status = NetworkStatus.OFFLINE
                self.ground_network_downtime_start = datetime.now()
                self.statistics["network_failures"] += 1
        else:
            if self.ground_network_status == NetworkStatus.OFFLINE:
                if self.ground_network_downtime_start:
                    downtime = (datetime.now() - self.ground_network_downtime_start).total_seconds()
                    self.total_downtime_seconds += downtime
                    self.ground_network_downtime_start = None
                self.ground_network_status = NetworkStatus.ONLINE
            elif random.random() < 0.1:
                self.ground_network_status = NetworkStatus.ONLINE
        
        visible_count = sum(
            1 for sat in self.visible_satellites
            if sat.status in [SatelliteStatus.VISIBLE, SatelliteStatus.RISING, SatelliteStatus.SETTING]
            and sat.signal_strength > 0.3
        )
        
        if visible_count >= 3:
            self.satellite_network_status = NetworkStatus.ONLINE
        elif visible_count >= 1:
            self.satellite_network_status = NetworkStatus.DEGRADED
        else:
            self.satellite_network_status = NetworkStatus.OFFLINE
        
        for sat in self.visible_satellites:
            sat.elevation += random.uniform(-5, 5)
            sat.elevation = max(0, min(90, sat.elevation))
            sat.azimuth += random.uniform(-10, 10)
            sat.azimuth = sat.azimuth % 360
            
            if sat.elevation < 10:
                sat.status = SatelliteStatus.BELOW_HORIZON
                sat.signal_strength = 0.0
            elif sat.elevation < 30:
                sat.status = SatelliteStatus.RISING if random.random() > 0.5 else SatelliteStatus.SETTING
                sat.signal_strength = random.uniform(0.3, 0.7)
            else:
                sat.status = SatelliteStatus.VISIBLE
                sat.signal_strength = random.uniform(0.7, 1.0)
            
            sat.last_update = datetime.now().isoformat()
        
        status_changed = old_ground_status != self.ground_network_status
        
        return {
            "timestamp": datetime.now().isoformat(),
            "ground_network": {
                "status": self.ground_network_status.value,
                "status_changed": status_changed,
                "downtime_seconds": self.total_downtime_seconds,
            },
            "satellite_network": {
                "status": self.satellite_network_status.value,
                "visible_satellites": visible_count,
                "total_satellites": len(self.visible_satellites),
            },
            "network_health": {
                "overall_available": (
                    self.ground_network_status == NetworkStatus.ONLINE
                    or self.satellite_network_status in [NetworkStatus.ONLINE, NetworkStatus.DEGRADED]
                ),
                "primary_network": "ground" if self.ground_network_status == NetworkStatus.ONLINE else "satellite",
                "redundancy_active": self.ground_network_status != NetworkStatus.ONLINE,
            },
            "statistics": self.statistics.copy(),
        }
    
    def send_message(
        self,
        message_type: str,
        content: Dict[str, Any],
        source_block: str = "central",
        destination: Optional[str] = None,
        priority: Optional[str] = None,
    ) -> Dict[str, Any]:
        if priority is None:
            priority = self.MESSAGE_TYPES.get(message_type, {}).get("priority", "medium")
        
        message_size = self.MESSAGE_TYPES.get(message_type, {}).get("size_kb", 1.0)
        
        if priority == "critical":
            use_satellite = True
            network_used = "satellite"
        elif self.ground_network_status == NetworkStatus.ONLINE:
            use_satellite = False
            network_used = "ground"
        elif self.satellite_network_status in [NetworkStatus.ONLINE, NetworkStatus.DEGRADED]:
            use_satellite = True
            network_used = "satellite"
        else:
            pending_msg = EmergencyMessage(
                id=str(uuid.uuid4())[:8],
                timestamp=datetime.now().isoformat(),
                priority=priority,
                message_type=message_type,
                content=content,
                source_block=source_block,
                destination=destination,
            )
            self.pending_messages.append(pending_msg)
            
            log = CommunicationLog(
                id=str(uuid.uuid4())[:8],
                timestamp=datetime.now().isoformat(),
                source=source_block,
                destination=destination or "broadcast",
                message_type=message_type,
                status="queued",
                latency_ms=0,
                data_size_kb=message_size,
                error_message="All networks unavailable - message queued",
            )
            self.communication_logs.append(log)
            
            return {
                "success": False,
                "status": "queued",
                "message": "All communication networks unavailable. Message queued for later delivery.",
                "message_id": pending_msg.id,
                "queue_position": len(self.pending_messages),
            }
        
        if use_satellite:
            visible_sats = [
                sat for sat in self.visible_satellites
                if sat.status in [SatelliteStatus.VISIBLE, SatelliteStatus.RISING]
                and sat.signal_strength > 0.3
            ]
            
            if not visible_sats:
                pending_msg = EmergencyMessage(
                    id=str(uuid.uuid4())[:8],
                    timestamp=datetime.now().isoformat(),
                    priority=priority,
                    message_type=message_type,
                    content=content,
                    source_block=source_block,
                    destination=destination,
                )
                self.pending_messages.append(pending_msg)
                
                return {
                    "success": False,
                    "status": "queued",
                    "message": "No satellites visible. Message queued for next satellite pass.",
                    "message_id": pending_msg.id,
                }
            
            selected_sat = max(visible_sats, key=lambda s: s.signal_strength)
            
            base_latency = random.uniform(
                self.STARLINK_LATENCY_LOW_MS,
                self.STARLINK_LATENCY_HIGH_MS
            )
            
            signal_penalty = (1 - selected_sat.signal_strength) * 50
            latency = base_latency + signal_penalty
            
            bandwidth_factor = selected_sat.signal_strength
            
            if self.ground_network_status != NetworkStatus.ONLINE:
                self.statistics["total_messages_via_satellite"] += 1
            else:
                self.statistics["total_messages_via_ground"] += 1
        else:
            latency = random.uniform(5, 30)
            bandwidth_factor = 1.0
            self.statistics["total_messages_via_ground"] += 1
        
        delivery_success = random.random() < (0.95 if network_used == "ground" else 0.9 * bandwidth_factor)
        
        if delivery_success:
            status = "delivered"
            error_msg = None
        else:
            status = "failed"
            error_msg = f"Delivery failed via {network_used} network"
            
            if priority in ["critical", "high"] and network_used == "ground":
                return self.send_message(
                    message_type=message_type,
                    content=content,
                    source_block=source_block,
                    destination=destination,
                    priority=priority,
                )
        
        log = CommunicationLog(
            id=str(uuid.uuid4())[:8],
            timestamp=datetime.now().isoformat(),
            source=source_block,
            destination=destination or "broadcast",
            message_type=message_type,
            status=status,
            latency_ms=latency,
            data_size_kb=message_size,
            error_message=error_msg,
        )
        self.communication_logs.append(log)
        
        self.statistics["total_messages_sent"] += 1
        self.statistics["total_latency_ms"] += latency
        
        message = EmergencyMessage(
            id=str(uuid.uuid4())[:8],
            timestamp=datetime.now().isoformat(),
            priority=priority,
            message_type=message_type,
            content=content,
            source_block=source_block,
            destination=destination,
            acknowledged=delivery_success,
            acknowledged_at=datetime.now().isoformat() if delivery_success else None,
        )
        self.emergency_messages.append(message)
        
        return {
            "success": delivery_success,
            "status": status,
            "message_id": message.id,
            "network_used": network_used,
            "satellite_used": selected_sat.name if use_satellite else None,
            "latency_ms": round(latency, 2),
            "bandwidth_quality": bandwidth_factor,
            "message_details": {
                "type": message_type,
                "priority": priority,
                "size_kb": message_size,
                "content": content,
            },
        }
    
    def broadcast_weather_alert(
        self,
        weather_data: Dict[str, Any],
        alert_level: str = "warning",
    ) -> Dict[str, Any]:
        wind_level = weather_data.get("wind_level", 0)
        aqi = weather_data.get("aqi", 0)
        severity = weather_data.get("severity_score", 0.0)
        
        if severity >= 0.7:
            priority = "critical"
        elif severity >= 0.5:
            priority = "high"
        else:
            priority = "medium"
        
        content = {
            "weather_data": weather_data,
            "alert_level": alert_level,
            "recommendations": [],
        }
        
        if wind_level >= 5:
            content["recommendations"].extend([
                "避免高空作业",
                "检查高空设施",
                "远离高楼",
                "加固阳台物品",
            ])
        
        if aqi >= 150:
            content["recommendations"].extend([
                "紧闭门窗",
                "减少外出",
                "使用防尘口罩",
                "开启空气净化器",
            ])
        
        return self.send_message(
            message_type="weather_alert",
            content=content,
            source_block="central",
            destination="all_blocks",
            priority=priority,
        )
    
    def relay_aid_request(
        self,
        request_data: Dict[str, Any],
        source_block: str,
    ) -> Dict[str, Any]:
        return self.send_message(
            message_type="aid_request",
            content=request_data,
            source_block=source_block,
            destination="response_team",
            priority="high",
        )
    
    def send_carbon_update(
        self,
        carbon_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        return self.send_message(
            message_type="carbon_update",
            content=carbon_data,
            source_block="carbon_bank",
            destination="blockchain_node",
            priority="medium",
        )
    
    def send_heartbeat(self) -> Dict[str, Any]:
        status = self.update_network_status()
        
        return self.send_message(
            message_type="status_heartbeat",
            content={
                "ground_status": self.ground_network_status.value,
                "satellite_status": self.satellite_network_status.value,
                "visible_satellites": len([
                    s for s in self.visible_satellites
                    if s.status in [SatelliteStatus.VISIBLE, SatelliteStatus.RISING]
                ]),
            },
            source_block="comm_node",
            destination="monitoring_center",
            priority="low",
        )
    
    def process_pending_messages(self) -> Dict[str, Any]:
        if not self.pending_messages:
            return {
                "success": True,
                "message": "No pending messages to process",
                "processed_count": 0,
            }
        
        if (self.ground_network_status == NetworkStatus.ONLINE or
            self.satellite_network_status in [NetworkStatus.ONLINE, NetworkStatus.DEGRADED]):
            
            processed = 0
            failed = 0
            
            for msg in list(self.pending_messages):
                result = self.send_message(
                    message_type=msg.message_type,
                    content=msg.content,
                    source_block=msg.source_block,
                    destination=msg.destination,
                    priority=msg.priority,
                )
                
                if result.get("success"):
                    self.pending_messages.remove(msg)
                    processed += 1
                else:
                    failed += 1
            
            return {
                "success": True,
                "message": f"Processed {processed} pending messages, {failed} still queued",
                "processed_count": processed,
                "remaining_count": len(self.pending_messages),
            }
        
        return {
            "success": False,
            "message": "Networks still unavailable",
            "pending_count": len(self.pending_messages),
        }
    
    def get_satellite_info(self) -> Dict[str, Any]:
        visible = []
        below_horizon = []
        
        for sat in self.visible_satellites:
            sat_info = {
                "id": sat.id,
                "name": sat.name,
                "position": {
                    "lat": sat.latitude,
                    "lon": sat.longitude,
                    "altitude_km": sat.altitude,
                },
                "status": sat.status.value,
                "signal_strength": round(sat.signal_strength, 3),
                "direction": {
                    "azimuth": round(sat.azimuth, 1),
                    "elevation": round(sat.elevation, 1),
                },
                "last_update": sat.last_update,
            }
            
            if sat.status in [SatelliteStatus.VISIBLE, SatelliteStatus.RISING, SatelliteStatus.SETTING]:
                visible.append(sat_info)
            else:
                below_horizon.append(sat_info)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "community_location": {
                "lat": self.community_lat,
                "lon": self.community_lon,
                "name": self.community_name,
            },
            "satellite_network_status": self.satellite_network_status.value,
            "visible_satellites": visible,
            "below_horizon_satellites": below_horizon,
            "total_satellites": len(self.visible_satellites),
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        avg_latency = 0.0
        if self.statistics["total_messages_sent"] > 0:
            avg_latency = self.statistics["total_latency_ms"] / self.statistics["total_messages_sent"]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "network_status": {
                "ground": self.ground_network_status.value,
                "satellite": self.satellite_network_status.value,
            },
            "message_statistics": {
                "total_sent": self.statistics["total_messages_sent"],
                "via_ground": self.statistics["total_messages_via_ground"],
                "via_satellite": self.statistics["total_messages_via_satellite"],
                "average_latency_ms": round(avg_latency, 2),
                "network_failures": self.statistics["network_failures"],
                "satellite_handovers": self.statistics["satellite_handovers"],
            },
            "downtime": {
                "total_downtime_seconds": self.total_downtime_seconds,
                "total_downtime_minutes": round(self.total_downtime_seconds / 60, 2),
            },
            "queue_status": {
                "pending_messages": len(self.pending_messages),
                "total_logs": len(self.communication_logs),
                "total_emergency_messages": len(self.emergency_messages),
            },
            "redundancy_info": {
                "description": "Starlink低轨卫星作为地面网络中断时的应急通信冗余层",
                "features": [
                    "自动检测地面网络故障",
                    "无缝切换到卫星通信",
                    "消息队列系统确保不丢失数据",
                    "关键消息优先传输",
                    "实时卫星可见性监控",
                ],
                "use_cases": [
                    "极端天气导致地面通信中断",
                    "社区应急响应通信",
                    "碳汇交易数据传输",
                    "互助请求中继",
                ],
            },
        }
