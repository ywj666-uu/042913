from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import sys
import os
import math
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import VERTICAL_FOREST_CONFIG, COMMUNITY_LAYOUT, WIND_WHISPERER_CONFIG


@dataclass
class SensorReading:
    timestamp: str
    pm25: float = 0.0
    pm10: float = 0.0
    temperature: float = 20.0
    humidity: float = 50.0
    wind_speed: float = 3.0
    wind_direction: float = 0.0
    noise: float = 50.0
    co2: float = 400.0
    nox: float = 0.0


class DustRetentionCalculator:
    def __init__(self):
        self.rates = VERTICAL_FOREST_CONFIG.get("dust_retention_rates", {})
        
    def calculate_dust_retention(
        self,
        tree_species: str,
        tree_count: int,
        leaf_area_index: float = 3.0,
        wind_speed: float = 3.0,
        particle_size: str = "pm25"
    ) -> Dict[str, float]:
        base_rate = self.rates.get(tree_species, 0.35)
        
        wind_factor = max(0.5, 1.0 - (wind_speed - 3.0) * 0.1) if wind_speed > 3.0 else 1.0
        
        leaf_factor = min(1.5, leaf_area_index / 2.0)
        
        particle_factor = {
            "pm25": 0.8,
            "pm10": 1.0,
            "tsp": 1.2
        }.get(particle_size, 1.0)
        
        retention_rate = base_rate * wind_factor * leaf_factor * particle_factor
        retention_per_tree_hour = retention_rate * 0.001
        
        total_retention_hour = retention_per_tree_hour * tree_count
        
        return {
            "retention_rate": round(retention_rate, 4),
            "retention_per_tree_hour_g": round(retention_per_tree_hour * 1000, 4),
            "total_retention_hour_g": round(total_retention_hour * 1000, 4),
            "total_retention_day_g": round(total_retention_hour * 24 * 1000, 2),
            "total_retention_year_kg": round(total_retention_hour * 24 * 365, 2),
            "factors": {
                "wind_factor": round(wind_factor, 3),
                "leaf_factor": round(leaf_factor, 3),
                "particle_factor": round(particle_factor, 3),
            }
        }
    
    def compare_species_efficiency(
        self,
        species_list: List[str],
        tree_count: int = 10,
        wind_speed: float = 5.0
    ) -> List[Dict]:
        results = []
        for species in species_list:
            retention = self.calculate_dust_retention(
                tree_species=species,
                tree_count=tree_count,
                wind_speed=wind_speed
            )
            results.append({
                "species": species,
                "species_name": self._get_species_name(species),
                "base_retention_rate": self.rates.get(species, 0.35),
                "daily_retention_g": retention["total_retention_day_g"],
                "yearly_retention_kg": retention["total_retention_year_kg"],
            })
        
        return sorted(results, key=lambda x: x["daily_retention_g"], reverse=True)
    
    def _get_species_name(self, species_id: str) -> str:
        names = {
            "poplar": "杨树",
            "seabuckthorn": "沙棘",
            "caragana": "柠条",
            "elm": "榆树",
            "pine": "松树",
            "grass": "草坪",
            "shrub": "灌木",
        }
        return names.get(species_id, species_id)


class VerticalForestMonitor:
    def __init__(self):
        self.config = VERTICAL_FOREST_CONFIG
        self.community_layout = COMMUNITY_LAYOUT
        self.dust_calculator = DustRetentionCalculator()
        
        self.monitoring_points = self.config.get("monitoring_points", [])
        self._sensor_data_history: Dict[str, List[SensorReading]] = {}
        self._initialize_sensor_data()
        
        self.planting_records: List[Dict] = []
        self._alerts: List[Dict] = []
    
    def _initialize_sensor_data(self):
        now = datetime.now()
        for mp in self.monitoring_points:
            mp_id = mp["id"]
            self._sensor_data_history[mp_id] = []
            
            for h in range(24):
                timestamp = (now - timedelta(hours=23 - h)).isoformat()
                base_pm25 = random.uniform(20, 80)
                base_pm10 = base_pm25 * random.uniform(1.5, 2.5)
                
                if 6 <= h <= 9 or 17 <= h <= 20:
                    base_pm25 *= 1.3
                    base_pm10 *= 1.3
                
                reading = SensorReading(
                    timestamp=timestamp,
                    pm25=round(base_pm25 + random.uniform(-10, 10), 1),
                    pm10=round(base_pm10 + random.uniform(-15, 15), 1),
                    temperature=round(10 + random.uniform(-5, 10), 1),
                    humidity=round(45 + random.uniform(-10, 15), 1),
                    wind_speed=round(3 + random.uniform(-1, 5), 1),
                    noise=round(50 + random.uniform(-10, 20), 1),
                    co2=round(400 + random.uniform(-50, 100), 1),
                )
                self._sensor_data_history[mp_id].append(reading)
    
    def get_current_readings(self) -> Dict[str, Any]:
        current_data = {}
        
        for mp in self.monitoring_points:
            mp_id = mp["id"]
            if mp_id in self._sensor_data_history and self._sensor_data_history[mp_id]:
                latest = self._sensor_data_history[mp_id][-1]
                current_data[mp_id] = {
                    "monitoring_point_name": mp["name"],
                    "zone": mp["zone"],
                    "location": mp["location"],
                    "sensors": mp["sensors"],
                    "readings": {
                        "timestamp": latest.timestamp,
                        "pm25": latest.pm25,
                        "pm25_level": self._get_aqi_level(latest.pm25, "pm25"),
                        "pm10": latest.pm10,
                        "pm10_level": self._get_aqi_level(latest.pm10, "pm10"),
                        "temperature": latest.temperature,
                        "humidity": latest.humidity,
                        "wind_speed": latest.wind_speed,
                        "wind_direction": latest.wind_direction,
                        "noise": latest.noise,
                        "co2": latest.co2,
                        "nox": latest.nox,
                    }
                }
        
        overall_stats = self._calculate_overall_stats(current_data)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "monitoring_points": current_data,
            "overall_statistics": overall_stats,
            "alerts": self._get_current_alerts(current_data),
        }
    
    def _get_aqi_level(self, value: float, pollutant: str) -> Dict:
        if pollutant == "pm25":
            thresholds = [0, 35, 75, 115, 150, 250, 500]
            levels = ["优", "良", "轻度污染", "中度污染", "重度污染", "严重污染"]
        else:
            thresholds = [0, 50, 150, 250, 350, 420, 500]
            levels = ["优", "良", "轻度污染", "中度污染", "重度污染", "严重污染"]
        
        index = 0
        for i, t in enumerate(thresholds[1:]):
            if value < t:
                index = i
                break
        else:
            index = len(levels) - 1
        
        return {
            "level_name": levels[index],
            "level_index": index,
            "is_healthy": index < 2,
            "action_required": index >= 2,
        }
    
    def _calculate_overall_stats(self, current_data: Dict) -> Dict:
        if not current_data:
            return {}
        
        pm25_values = [d["readings"]["pm25"] for d in current_data.values()]
        pm10_values = [d["readings"]["pm10"] for d in current_data.values()]
        temp_values = [d["readings"]["temperature"] for d in current_data.values()]
        wind_values = [d["readings"]["wind_speed"] for d in current_data.values()]
        
        return {
            "average_pm25": round(sum(pm25_values) / len(pm25_values), 1),
            "max_pm25": round(max(pm25_values), 1),
            "min_pm25": round(min(pm25_values), 1),
            "average_pm10": round(sum(pm10_values) / len(pm10_values), 1),
            "average_temperature": round(sum(temp_values) / len(temp_values), 1),
            "average_wind_speed": round(sum(wind_values) / len(wind_values), 1),
            "overall_health_status": self._get_overall_health_status(pm25_values),
        }
    
    def _get_overall_health_status(self, pm25_values: List[float]) -> str:
        avg = sum(pm25_values) / len(pm25_values)
        if avg < 35:
            return "优"
        elif avg < 75:
            return "良"
        elif avg < 115:
            return "轻度污染"
        elif avg < 150:
            return "中度污染"
        elif avg < 250:
            return "重度污染"
        else:
            return "严重污染"
    
    def _get_current_alerts(self, current_data: Dict) -> List[Dict]:
        alerts = []
        
        for mp_id, data in current_data.items():
            readings = data["readings"]
            
            if readings["pm25_level"]["action_required"]:
                alerts.append({
                    "type": "air_quality_pm25",
                    "severity": "warning" if readings["pm25_level"]["level_index"] == 2 else "critical",
                    "monitoring_point": data["monitoring_point_name"],
                    "zone": data["zone"],
                    "value": readings["pm25"],
                    "level": readings["pm25_level"]["level_name"],
                    "message": f"{data['monitoring_point_name']} PM2.5严重超标（{readings['pm25']}μg/m³，{readings['pm25_level']['level_name']}），建议减少户外活动。",
                    "timestamp": readings["timestamp"],
                })
            
            if readings["wind_speed"] >= 10.0:
                alerts.append({
                    "type": "high_wind",
                    "severity": "warning" if readings["wind_speed"] < 15.0 else "critical",
                    "monitoring_point": data["monitoring_point_name"],
                    "zone": data["zone"],
                    "value": readings["wind_speed"],
                    "message": f"{data['monitoring_point_name']}风速较大（{readings['wind_speed']}m/s），注意扬尘风险。",
                    "timestamp": readings["timestamp"],
                })
            
            if readings["noise"] > 70:
                alerts.append({
                    "type": "noise",
                    "severity": "warning",
                    "monitoring_point": data["monitoring_point_name"],
                    "zone": data["zone"],
                    "value": readings["noise"],
                    "message": f"{data['monitoring_point_name']}噪音超标（{readings['noise']}dB）。",
                    "timestamp": readings["timestamp"],
                })
        
        self._alerts.extend(alerts)
        return alerts
    
    def get_historical_data(
        self,
        hours: int = 24,
        monitoring_point_id: str = None
    ) -> Dict[str, Any]:
        result = {}
        
        if monitoring_point_id:
            points_to_query = [monitoring_point_id] if monitoring_point_id in self._sensor_data_history else []
        else:
            points_to_query = list(self._sensor_data_history.keys())
        
        for mp_id in points_to_query:
            readings = self._sensor_data_history.get(mp_id, [])
            if readings:
                recent = readings[-hours:]
                result[mp_id] = {
                    "count": len(recent),
                    "time_range": {
                        "start": recent[0].timestamp if recent else None,
                        "end": recent[-1].timestamp if recent else None,
                    },
                    "readings": [
                        {
                            "timestamp": r.timestamp,
                            "pm25": r.pm25,
                            "pm10": r.pm10,
                            "temperature": r.temperature,
                            "humidity": r.humidity,
                            "wind_speed": r.wind_speed,
                        }
                        for r in recent
                    ],
                    "summary": {
                        "avg_pm25": round(sum(r.pm25 for r in recent) / len(recent), 1),
                        "avg_pm10": round(sum(r.pm10 for r in recent) / len(recent), 1),
                        "max_pm25": round(max(r.pm25 for r in recent), 1),
                        "min_pm25": round(min(r.pm25 for r in recent), 1),
                        "avg_wind_speed": round(sum(r.wind_speed for r in recent) / len(recent), 1),
                    }
                }
        
        return {
            "timestamp": datetime.now().isoformat(),
            "hours_queried": hours,
            "data": result,
        }
    
    def calculate_zone_dust_retention(
        self,
        zone_id: str,
        tree_species: str = "poplar",
        tree_count: int = None
    ) -> Dict[str, Any]:
        zones = self.community_layout.get("zones", [])
        zone = next((z for z in zones if z["id"] == zone_id), None)
        
        if not zone:
            return {"error": f"Zone {zone_id} not found"}
        
        if tree_count is None:
            tree_count = zone.get("current_trees", 10)
        
        mp_for_zone = [mp for mp in self.monitoring_points if mp["zone"] == zone_id]
        avg_wind_speed = 5.0
        if mp_for_zone:
            mp_id = mp_for_zone[0]["id"]
            if mp_id in self._sensor_data_history and self._sensor_data_history[mp_id]:
                avg_wind_speed = self._sensor_data_history[mp_id][-1].wind_speed
        
        dust_retention = self.dust_calculator.calculate_dust_retention(
            tree_species=tree_species,
            tree_count=tree_count,
            wind_speed=avg_wind_speed
        )
        
        vegetation_density = zone.get("vegetation_density", 0.5)
        density_factor = min(1.5, vegetation_density * 2)
        
        adjusted_retention = {
            k: v * density_factor if isinstance(v, (int, float)) else v
            for k, v in dust_retention.items()
        }
        
        return {
            "timestamp": datetime.now().isoformat(),
            "zone_info": {
                "zone_id": zone_id,
                "zone_name": zone["name"],
                "current_trees": zone.get("current_trees", 0),
                "optimal_trees": zone.get("optimal_trees", 0),
                "vegetation_density": vegetation_density,
                "wind_protection_rating": zone.get("wind_protection_rating", "medium"),
                "dust_retention_rating": zone.get("dust_retention_rating", "medium"),
            },
            "calculation_params": {
                "tree_species": tree_species,
                "tree_species_name": self.dust_calculator._get_species_name(tree_species),
                "tree_count_used": tree_count,
                "wind_speed_used": avg_wind_speed,
                "density_factor": round(density_factor, 3),
            },
            "dust_retention": adjusted_retention,
            "comparison_with_other_species": self.dust_calculator.compare_species_efficiency(
                ["poplar", "seabuckthorn", "pine", "elm"],
                tree_count=tree_count,
                wind_speed=avg_wind_speed
            ),
            "potential_improvement": self._calculate_potential_improvement(zone, tree_species),
        }
    
    def _calculate_potential_improvement(
        self,
        zone: Dict,
        tree_species: str
    ) -> Dict:
        current = zone.get("current_trees", 0)
        optimal = zone.get("optimal_trees", 0)
        deficit = max(0, optimal - current)
        
        if deficit <= 0:
            return {"message": "当前树木数量已达最优"}
        
        current_retention = self.dust_calculator.calculate_dust_retention(
            tree_species=tree_species,
            tree_count=current,
            wind_speed=5.0
        )
        
        optimal_retention = self.dust_calculator.calculate_dust_retention(
            tree_species=tree_species,
            tree_count=optimal,
            wind_speed=5.0
        )
        
        return {
            "current_trees": current,
            "optimal_trees": optimal,
            "deficit": deficit,
            "current_daily_retention_g": current_retention["total_retention_day_g"],
            "optimal_daily_retention_g": optimal_retention["total_retention_day_g"],
            "improvement_potential_g_per_day": round(
                optimal_retention["total_retention_day_g"] - current_retention["total_retention_day_g"], 2
            ),
            "improvement_percentage": round(
                (optimal_retention["total_retention_day_g"] / current_retention["total_retention_day_g"] - 1) * 100, 1
            ) if current_retention["total_retention_day_g"] > 0 else 0,
        }
    
    def get_real_time_efficiency_display(self) -> Dict[str, Any]:
        current_readings = self.get_current_readings()
        overall_stats = current_readings.get("overall_statistics", {})
        
        zones = self.community_layout.get("zones", [])
        zone_efficiencies = []
        
        for zone in zones:
            efficiency = self.calculate_zone_dust_retention(
                zone_id=zone["id"],
                tree_species="poplar"
            )
            zone_efficiencies.append({
                "zone_id": zone["id"],
                "zone_name": zone["name"],
                "zone_type": zone["type"],
                "vegetation_density": zone.get("vegetation_density", 0.5),
                "daily_dust_retention_g": efficiency.get("dust_retention", {}).get("total_retention_day_g", 0),
                "efficiency_rating": self._get_efficiency_rating(zone),
            })
        
        total_retention = sum(z["daily_dust_retention_g"] for z in zone_efficiencies)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "display_title": "呼吸之间 - 垂直森林监测屏",
            "real_time_air_quality": {
                "average_pm25": overall_stats.get("average_pm25", 0),
                "average_pm10": overall_stats.get("average_pm10", 0),
                "health_status": overall_stats.get("overall_health_status", "未知"),
                "temperature": overall_stats.get("average_temperature", 0),
                "wind_speed": overall_stats.get("average_wind_speed", 0),
            },
            "dust_retention_efficiency": {
                "total_daily_retention_g": round(total_retention, 2),
                "total_daily_retention_kg": round(total_retention / 1000, 4),
                "total_yearly_retention_kg": round(total_retention * 365 / 1000, 2),
                "equivalent_air_cleaners": round(total_retention / 200, 1),
            },
            "zone_breakdown": sorted(
                zone_efficiencies,
                key=lambda x: x["daily_dust_retention_g"],
                reverse=True
            ),
            "alerts": current_readings.get("alerts", []),
            "recommendations": self._generate_efficiency_recommendations(zone_efficiencies, overall_stats),
        }
    
    def _get_efficiency_rating(self, zone: Dict) -> str:
        density = zone.get("vegetation_density", 0.5)
        wind_rating = zone.get("wind_protection_rating", "medium")
        dust_rating = zone.get("dust_retention_rating", "medium")
        
        base_score = density * 100
        
        rating_scores = {"very_low": 0, "low": 25, "medium": 50, "high": 75, "very_high": 100}
        wind_score = rating_scores.get(wind_rating, 50)
        dust_score = rating_scores.get(dust_rating, 50)
        
        total_score = (base_score + wind_score + dust_score) / 3
        
        if total_score >= 80:
            return "excellent"
        elif total_score >= 60:
            return "good"
        elif total_score >= 40:
            return "fair"
        elif total_score >= 20:
            return "poor"
        else:
            return "critical"
    
    def _generate_efficiency_recommendations(
        self,
        zone_efficiencies: List[Dict],
        overall_stats: Dict
    ) -> List[Dict]:
        recommendations = []
        
        poor_zones = [z for z in zone_efficiencies if z["efficiency_rating"] in ["poor", "critical"]]
        if poor_zones:
            recommendations.append({
                "type": "planting_needed",
                "priority": "high",
                "title": "急需增加绿化",
                "zones": [z["zone_name"] for z in poor_zones],
                "message": f"以下区域滞尘效率较低，建议优先增加绿化：{', '.join([z['zone_name'] for z in poor_zones])}",
            })
        
        avg_pm25 = overall_stats.get("average_pm25", 0)
        if avg_pm25 > 75:
            recommendations.append({
                "type": "air_quality_alert",
                "priority": "critical" if avg_pm25 > 115 else "high",
                "title": "空气质量不佳",
                "message": f"当前PM2.5平均浓度为{avg_pm25}μg/m³，建议：1) 减少户外活动 2) 关闭门窗 3) 使用空气净化器",
            })
        
        wind_speed = overall_stats.get("average_wind_speed", 0)
        if wind_speed >= 8.0:
            recommendations.append({
                "type": "dust_prevention",
                "priority": "high",
                "title": "大风天气注意防尘",
                "message": f"当前风速{wind_speed}m/s，建议：1) 保持地面湿润 2) 关闭门窗 3) 避免在裸露地面活动",
            })
        
        return recommendations
    
    def record_planting(
        self,
        zone_id: str,
        tree_count: int,
        species: str,
        location_notes: str = ""
    ) -> Dict:
        zones = self.community_layout.get("zones", [])
        zone = next((z for z in zones if z["id"] == zone_id), None)
        
        record = {
            "timestamp": datetime.now().isoformat(),
            "zone_id": zone_id,
            "zone_name": zone["name"] if zone else "未知区域",
            "tree_count": tree_count,
            "species": species,
            "species_name": self.dust_calculator._get_species_name(species),
            "location_notes": location_notes,
            "dust_retention_benefit": self.dust_calculator.calculate_dust_retention(
                tree_species=species,
                tree_count=tree_count,
                wind_speed=5.0
            ),
        }
        
        self.planting_records.append(record)
        return record
    
    def get_summary(self) -> Dict[str, Any]:
        current = self.get_real_time_efficiency_display()
        zones = self.community_layout.get("zones", [])
        
        total_current_trees = sum(z.get("current_trees", 0) for z in zones)
        total_optimal_trees = sum(z.get("optimal_trees", 0) for z in zones)
        
        alerts = self._alerts[-10:] if len(self._alerts) > 10 else self._alerts
        critical_alerts = [a for a in alerts if a.get("severity") == "critical"]
        warning_alerts = [a for a in alerts if a.get("severity") == "warning"]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "monitoring_overview": {
                "monitoring_points_count": len(self.monitoring_points),
                "sensors_per_point": [len(mp.get("sensors", [])) for mp in self.monitoring_points],
                "total_sensors": sum(len(mp.get("sensors", [])) for mp in self.monitoring_points),
            },
            "vegetation_overview": {
                "total_zones": len(zones),
                "total_current_trees": total_current_trees,
                "total_optimal_trees": total_optimal_trees,
                "total_deficit": max(0, total_optimal_trees - total_current_trees),
                "deficit_percentage": round((total_optimal_trees - total_current_trees) / total_optimal_trees * 100, 1) if total_optimal_trees > 0 else 0,
            },
            "air_quality_status": {
                "current_pm25": current["real_time_air_quality"]["average_pm25"],
                "health_status": current["real_time_air_quality"]["health_status"],
                "alerts_count": {
                    "critical": len(critical_alerts),
                    "warning": len(warning_alerts),
                },
            },
            "dust_retention_status": {
                "daily_retention_g": current["dust_retention_efficiency"]["total_daily_retention_g"],
                "yearly_retention_kg": current["dust_retention_efficiency"]["total_yearly_retention_kg"],
                "equivalent_air_cleaners": current["dust_retention_efficiency"]["equivalent_air_cleaners"],
            },
            "planting_activity": {
                "total_records": len(self.planting_records),
                "total_trees_planted": sum(r.get("tree_count", 0) for r in self.planting_records),
            },
        }


if __name__ == "__main__":
    print("测试呼吸之间垂直森林监测屏...")
    
    monitor = VerticalForestMonitor()
    
    print("\n1. 当前监测数据:")
    current = monitor.get_current_readings()
    overall = current["overall_statistics"]
    
    print(f"   平均PM2.5: {overall['average_pm25']}μg/m³ ({overall['overall_health_status']})")
    print(f"   平均PM10: {overall['average_pm10']}μg/m³")
    print(f"   平均温度: {overall['average_temperature']}°C")
    print(f"   平均风速: {overall['average_wind_speed']}m/s")
    
    if current["alerts"]:
        print(f"\n   当前警报:")
        for alert in current["alerts"][:3]:
            print(f"     [{alert['severity'].upper()}] {alert['message'][:60]}...")
    
    print("\n2. 监测点详情 (中心花园):")
    for mp_id, data in current["monitoring_points"].items():
        if "花园" in data["monitoring_point_name"]:
            readings = data["readings"]
            print(f"   监测点: {data['monitoring_point_name']}")
            print(f"     PM2.5: {readings['pm25']}μg/m³ ({readings['pm25_level']['level_name']})")
            print(f"     PM10: {readings['pm10']}μg/m³ ({readings['pm10_level']['level_name']})")
            print(f"     温度: {readings['temperature']}°C, 湿度: {readings['humidity']}%")
            print(f"     风速: {readings['wind_speed']}m/s, 噪音: {readings['noise']}dB")
            break
    
    print("\n3. 区域滞尘效率计算 (中心花园 zone_a):")
    efficiency = monitor.calculate_zone_dust_retention(
        zone_id="zone_a",
        tree_species="poplar"
    )
    
    print(f"   区域: {efficiency['zone_info']['zone_name']}")
    print(f"   当前树木: {efficiency['zone_info']['current_trees']}棵")
    print(f"   植被密度: {efficiency['zone_info']['vegetation_density']*100:.0f}%")
    print(f"   树种: {efficiency['calculation_params']['tree_species_name']}")
    print(f"   日滞尘量: {efficiency['dust_retention']['total_retention_day_g']}g")
    print(f"   年滞尘量: {efficiency['dust_retention']['total_retention_year_kg']}kg")
    
    if "potential_improvement" in efficiency and "improvement_potential_g_per_day" in efficiency["potential_improvement"]:
        potential = efficiency["potential_improvement"]
        print(f"\n   改善潜力:")
        print(f"     缺口: {potential.get('deficit', 0)}棵")
        print(f"     可增加日滞尘: {potential.get('improvement_potential_g_per_day', 0)}g")
        print(f"     改善幅度: {potential.get('improvement_percentage', 0)}%")
    
    print("\n4. 树种滞尘效率对比:")
    comparison = efficiency["comparison_with_other_species"]
    for sp in comparison:
        print(f"   {sp['species_name']}: 日滞尘{sp['daily_retention_g']}g, 年滞尘{sp['yearly_retention_kg']}kg")
    
    print("\n5. 实时效率大屏显示:")
    display = monitor.get_real_time_efficiency_display()
    
    print(f"   标题: {display['display_title']}")
    print(f"   空气质量: PM2.5={display['real_time_air_quality']['average_pm25']}μg/m³ ({display['real_time_air_quality']['health_status']})")
    print(f"   总滞尘效率:")
    print(f"     日滞尘: {display['dust_retention_efficiency']['total_daily_retention_g']}g")
    print(f"     年滞尘: {display['dust_retention_efficiency']['total_yearly_retention_kg']}kg")
    print(f"     相当于 {display['dust_retention_efficiency']['equivalent_air_cleaners']} 台空气净化器")
    
    print(f"\n   区域效率排名:")
    for zone in display["zone_breakdown"][:3]:
        print(f"     {zone['zone_name']}: 日滞尘{zone['daily_dust_retention_g']}g, 效率评级:{zone['efficiency_rating']}")
    
    if display["recommendations"]:
        print(f"\n   建议:")
        for rec in display["recommendations"][:2]:
            print(f"     [{rec['priority'].upper()}] {rec['title']}: {rec['message'][:80]}...")
    
    print("\n6. 系统摘要:")
    summary = monitor.get_summary()
    
    print(f"   监测点: {summary['monitoring_overview']['monitoring_points_count']}个, 共{summary['monitoring_overview']['total_sensors']}个传感器")
    print(f"   树木状况: {summary['vegetation_overview']['total_current_trees']}/{summary['vegetation_overview']['total_optimal_trees']}棵, 缺口{summary['vegetation_overview']['deficit_percentage']}%")
    print(f"   空气质量: {summary['air_quality_status']['health_status']}")
    print(f"   警报: 严重{summary['air_quality_status']['alerts_count']['critical']}个, 警告{summary['air_quality_status']['alerts_count']['warning']}个")
    print(f"   滞尘效率: 日{summary['dust_retention_status']['daily_retention_g']}g, 年{summary['dust_retention_status']['yearly_retention_kg']}kg")
    print(f"   种植活动: {summary['planting_activity']['total_records']}次记录, 共{summary['planting_activity']['total_trees_planted']}棵树")
