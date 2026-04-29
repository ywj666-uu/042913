from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import sys
import os
import math

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import WIND_WHISPERER_CONFIG, COMMUNITY_LAYOUT


@dataclass
class GridCell:
    x: int
    y: int
    wind_speed: float = 0.0
    wind_direction: float = 0.0
    turbulence_intensity: float = 0.0
    dust_concentration: float = 0.0
    tree_count: int = 0
    vegetation_density: float = 0.0
    wind_protection_score: float = 0.0


class FluidDynamicsSimulator:
    def __init__(self, grid_size: int = 50):
        self.grid_size = grid_size
        self.grid: List[List[GridCell]] = []
        self._initialize_grid()
        
    def _initialize_grid(self):
        self.grid = []
        for y in range(self.grid_size):
            row = []
            for x in range(self.grid_size):
                row.append(GridCell(x=x, y=y))
            self.grid.append(row)
    
    def simulate_wind_field(
        self,
        dominant_direction: str = "NW",
        base_speed: float = 5.0,
        wind_corridors: List[Dict] = None
    ) -> List[List[GridCell]]:
        wind_corridors = wind_corridors or [
            {"from": "NW", "to": "SE", "strength": "high"},
            {"from": "N", "to": "S", "strength": "medium"},
        ]
        
        direction_angles = {
            "N": 0.0, "NE": 45.0, "E": 90.0, "SE": 135.0,
            "S": 180.0, "SW": 225.0, "W": 270.0, "NW": 315.0
        }
        
        base_angle = direction_angles.get(dominant_direction, 0.0)
        strength_multipliers = {"high": 1.5, "medium": 1.0, "low": 0.7}
        
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                cell = self.grid[y][x]
                
                corridor_effect = 1.0
                for corridor in wind_corridors:
                    corridor_angle = direction_angles.get(corridor["from"], 0.0)
                    angle_diff = abs(base_angle - corridor_angle)
                    if angle_diff < 45 or angle_diff > 315:
                        multiplier = strength_multipliers.get(corridor["strength"], 1.0)
                        corridor_effect = max(corridor_effect, multiplier)
                
                dist_from_edge = min(x, y, self.grid_size - x - 1, self.grid_size - y - 1)
                edge_factor = 1.0 + (1.0 - dist_from_edge / (self.grid_size / 2)) * 0.3
                
                cell.wind_speed = base_speed * corridor_effect * edge_factor
                cell.wind_direction = base_angle + (x + y) * 0.5
                
                cell.turbulence_intensity = 0.1 + (cell.wind_speed - 3.0) * 0.02 if cell.wind_speed > 3.0 else 0.1
                cell.turbulence_intensity = min(cell.turbulence_intensity, 0.8)
        
        return self.grid
    
    def calculate_wind_reduction(
        self,
        tree_positions: List[Tuple[int, int, str]],
        species_data: List[Dict]
    ) -> Dict[str, float]:
        species_lookup = {s["id"]: s for s in species_data}
        total_reduction = 0.0
        max_possible_reduction = 0.8
        
        for x, y, species_id in tree_positions:
            if 0 <= y < self.grid_size and 0 <= x < self.grid_size:
                cell = self.grid[y][x]
                species = species_lookup.get(species_id, {})
                
                wind_resistance = species.get("wind_resistance", "medium")
                resistance_multiplier = {
                    "very_low": 0.5, "low": 0.7, "medium": 1.0, 
                    "high": 1.3, "very_high": 1.5
                }.get(wind_resistance, 1.0)
                
                base_reduction = 0.02 * resistance_multiplier
                total_reduction += base_reduction
                
                cell.tree_count += 1
                cell.vegetation_density = min(1.0, cell.vegetation_density + 0.1)
        
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                cell = self.grid[y][x]
                
                nearby_trees = 0
                for dy in range(-3, 4):
                    for dx in range(-3, 4):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < self.grid_size and 0 <= nx < self.grid_size:
                            nearby_trees += self.grid[ny][nx].tree_count
                
                reduction_effect = min(1.0, total_reduction / max_possible_reduction)
                cell.wind_speed *= max(0.3, 1.0 - reduction_effect * 0.6)
                
                cell.wind_protection_score = min(1.0, nearby_trees / 10.0)
                cell.wind_protection_score = cell.wind_protection_score * (1.0 - cell.wind_speed / 20.0)
                cell.wind_protection_score = max(0.0, min(1.0, cell.wind_protection_score))
        
        avg_wind_protection = sum(
            cell.wind_protection_score 
            for row in self.grid for cell in row
        ) / (self.grid_size * self.grid_size)
        
        return {
            "total_reduction_factor": min(total_reduction, max_possible_reduction),
            "average_wind_protection_score": round(avg_wind_protection, 3),
            "max_wind_protection_score": round(max(
                cell.wind_protection_score 
                for row in self.grid for cell in row
            ), 3),
            "min_wind_protection_score": round(min(
                cell.wind_protection_score 
                for row in self.grid for cell in row
            ), 3),
        }


class WindWhisperer:
    def __init__(self):
        self.config = WIND_WHISPERER_CONFIG
        self.community_layout = COMMUNITY_LAYOUT
        self.simulator = FluidDynamicsSimulator(
            grid_size=self.config.get("simulation_grid_size", 50)
        )
        self.planting_history: List[Dict] = []
        self._current_analysis: Optional[Dict] = None
        
    def analyze_current_state(
        self,
        wind_data: Dict = None,
        vegetation_data: Dict = None
    ) -> Dict[str, Any]:
        wind_data = wind_data or {
            "speed": 5.0,
            "direction": "NW",
            "level": 3
        }
        
        zones = self.community_layout.get("zones", [])
        wind_corridors = self.community_layout.get("wind_corridors", [])
        
        self.simulator.simulate_wind_field(
            dominant_direction=wind_data.get("direction", "NW"),
            base_speed=wind_data.get("speed", 5.0),
            wind_corridors=wind_corridors
        )
        
        tree_positions = self._extract_tree_positions(vegetation_data)
        wind_reduction = self.simulator.calculate_wind_reduction(
            tree_positions,
            self.config.get("tree_species", [])
        )
        
        weak_points = self._identify_weak_points(zones)
        optimal_planting_sites = self._find_optimal_planting_sites(zones, wind_corridors)
        
        species_recommendations = self._recommend_species(wind_data)
        
        self._current_analysis = {
            "timestamp": datetime.now().isoformat(),
            "wind_conditions": wind_data,
            "wind_reduction_analysis": wind_reduction,
            "zones_analysis": self._analyze_zones(zones),
            "weak_points": weak_points,
            "optimal_planting_sites": optimal_planting_sites,
            "species_recommendations": species_recommendations,
            "priority_actions": self._generate_priority_actions(weak_points, optimal_planting_sites),
        }
        
        return self._current_analysis
    
    def _extract_tree_positions(self, vegetation_data: Dict = None) -> List[Tuple[int, int, str]]:
        positions = []
        zones = self.community_layout.get("zones", [])
        
        for zone in zones:
            zone_id = zone["id"]
            tree_count = zone.get("current_trees", 0)
            
            for i in range(min(tree_count, 5)):
                x = hash(zone_id + str(i)) % 50
                y = hash(zone_id + str(i) + "_y") % 50
                species = "poplar" if i % 3 == 0 else "seabuckthorn" if i % 3 == 1 else "elm"
                positions.append((x, y, species))
        
        if vegetation_data:
            for zone_id, data in vegetation_data.items():
                extra_trees = data.get("newly_planted", 0)
                for i in range(extra_trees):
                    x = hash(zone_id + "extra" + str(i)) % 50
                    y = hash(zone_id + "extra" + str(i) + "_y") % 50
                    species = data.get("species", "poplar")
                    positions.append((x, y, species))
        
        return positions
    
    def _analyze_zones(self, zones: List[Dict]) -> List[Dict]:
        analysis = []
        thresholds = self.config.get("wind_protection_threshold", {})
        
        for zone in zones:
            rating = zone.get("wind_protection_rating", "medium")
            density = zone.get("vegetation_density", 0.5)
            
            threshold_value = thresholds.get(rating, 0.5)
            is_adequate = density >= threshold_value
            
            analysis.append({
                "zone_id": zone["id"],
                "zone_name": zone["name"],
                "type": zone["type"],
                "current_trees": zone.get("current_trees", 0),
                "optimal_trees": zone.get("optimal_trees", 0),
                "deficit": max(0, zone.get("optimal_trees", 0) - zone.get("current_trees", 0)),
                "vegetation_density": density,
                "wind_protection_rating": rating,
                "dust_retention_rating": zone.get("dust_retention_rating", "medium"),
                "is_adequate": is_adequate,
                "priority_score": self._calculate_zone_priority(zone),
            })
        
        return sorted(analysis, key=lambda x: x["priority_score"], reverse=True)
    
    def _calculate_zone_priority(self, zone: Dict) -> float:
        score = 0.0
        
        deficit = max(0, zone.get("optimal_trees", 0) - zone.get("current_trees", 0))
        score += deficit * 2
        
        wind_rating = zone.get("wind_protection_rating", "medium")
        rating_scores = {"very_low": 10, "low": 7, "medium": 4, "high": 1}
        score += rating_scores.get(wind_rating, 4)
        
        zone_type = zone.get("type", "park")
        type_weights = {
            "entrance": 1.5, "parking": 1.4, "commercial": 1.3,
            "recreation": 1.2, "park": 1.0
        }
        score *= type_weights.get(zone_type, 1.0)
        
        return score
    
    def _identify_weak_points(self, zones: List[Dict]) -> List[Dict]:
        weak_points = []
        wind_corridors = self.community_layout.get("wind_corridors", [])
        
        for zone in zones:
            wind_rating = zone.get("wind_protection_rating", "medium")
            density = zone.get("vegetation_density", 0.5)
            
            is_weak = wind_rating in ["very_low", "low"] or density < 0.4
            
            if is_weak:
                affected_corridors = []
                for corridor in wind_corridors:
                    if corridor.get("strength") == "high":
                        affected_corridors.append(corridor)
                
                weak_points.append({
                    "zone_id": zone["id"],
                    "zone_name": zone["name"],
                    "type": zone["type"],
                    "weakness_type": "wind_protection" if wind_rating in ["very_low", "low"] else "vegetation_gap",
                    "severity": "critical" if wind_rating == "very_low" else "high",
                    "affected_corridors": affected_corridors,
                    "recommended_action": f"在{zone['name']}增加防风林",
                    "estimated_trees_needed": max(0, zone.get("optimal_trees", 0) - zone.get("current_trees", 0)),
                })
        
        return sorted(weak_points, key=lambda x: 0 if x["severity"] == "critical" else 1)
    
    def _find_optimal_planting_sites(
        self,
        zones: List[Dict],
        wind_corridors: List[Dict]
    ) -> List[Dict]:
        sites = []
        
        for corridor in wind_corridors:
            if corridor.get("strength") == "high":
                sites.append({
                    "site_id": f"corridor_{corridor['from']}_to_{corridor['to']}",
                    "type": "wind_corridor",
                    "description": f"风廊防护带 ({corridor['from']}->{corridor['to']})",
                    "priority": "critical",
                    "reasoning": "高风力走廊需要直接防护",
                    "recommended_species": ["poplar", "elm"],
                    "estimated_trees_needed": 15,
                    "wind_reduction_potential": 0.35,
                })
        
        entrance_zones = [z for z in zones if z["type"] == "entrance"]
        for zone in entrance_zones:
            sites.append({
                "site_id": f"entrance_{zone['id']}",
                "type": "entrance",
                "zone_name": zone["name"],
                "description": f"社区入口防护带 ({zone['name']})",
                "priority": "high",
                "reasoning": "社区入口是风沙主要入侵通道",
                "recommended_species": ["seabuckthorn", "caragana"],
                "estimated_trees_needed": max(0, zone.get("optimal_trees", 0) - zone.get("current_trees", 0)),
                "wind_reduction_potential": 0.25,
            })
        
        parking_zones = [z for z in zones if z["type"] == "parking"]
        for zone in parking_zones:
            sites.append({
                "site_id": f"parking_{zone['id']}",
                "type": "parking_lot",
                "zone_name": zone["name"],
                "description": f"停车场绿化 ({zone['name']})",
                "priority": "medium",
                "reasoning": "停车场裸地是主要扬尘源",
                "recommended_species": ["pine", "elm"],
                "estimated_trees_needed": max(0, zone.get("optimal_trees", 0) - zone.get("current_trees", 0)),
                "wind_reduction_potential": 0.20,
            })
        
        return sorted(
            sites,
            key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x["priority"], 3)
        )
    
    def _recommend_species(self, wind_data: Dict) -> List[Dict]:
        species_list = self.config.get("tree_species", [])
        wind_speed = wind_data.get("speed", 5.0)
        is_high_wind = wind_speed >= 8.0
        
        scored_species = []
        for species in species_list:
            score = 0
            
            wind_resistance = species.get("wind_resistance", "medium")
            resistance_scores = {"very_low": 1, "low": 3, "medium": 5, "high": 8, "very_high": 10}
            score += resistance_scores.get(wind_resistance, 5)
            
            if is_high_wind and wind_resistance in ["high", "very_high"]:
                score += 3
            
            dust_retention = species.get("dust_retention", "medium")
            dust_scores = {"very_low": 1, "low": 3, "medium": 5, "high": 8, "very_high": 10}
            score += dust_scores.get(dust_retention, 5)
            
            growth_rate = species.get("growth_rate", "medium")
            growth_scores = {"slow": 2, "medium": 5, "fast": 8}
            score += growth_scores.get(growth_rate, 5)
            
            maturity_years = species.get("maturity_years", 5)
            score += max(0, 10 - maturity_years)
            
            scored_species.append({
                **species,
                "recommendation_score": score,
                "is_recommended_for_high_wind": wind_resistance in ["high", "very_high"],
                "time_to_maturity_years": maturity_years,
            })
        
        return sorted(scored_species, key=lambda x: x["recommendation_score"], reverse=True)
    
    def _generate_priority_actions(
        self,
        weak_points: List[Dict],
        optimal_sites: List[Dict]
    ) -> List[Dict]:
        actions = []
        
        critical_weak = [w for w in weak_points if w["severity"] == "critical"]
        for wp in critical_weak[:3]:
            actions.append({
                "action_id": f"plant_{wp['zone_id']}_critical",
                "type": "planting",
                "priority": "critical",
                "title": f"紧急补植: {wp['zone_name']}防风林",
                "description": wp["recommended_action"],
                "zone_id": wp["zone_id"],
                "trees_needed": wp["estimated_trees_needed"],
                "estimated_cost": wp["estimated_trees_needed"] * 100,
                "carbon_benefit_kg_per_year": wp["estimated_trees_needed"] * 15,
            })
        
        high_priority_sites = [s for s in optimal_sites if s["priority"] in ["critical", "high"]]
        for site in high_priority_sites[:3]:
            actions.append({
                "action_id": f"plant_{site['site_id']}",
                "type": "strategic_planting",
                "priority": site["priority"],
                "title": f"战略种植: {site['description']}",
                "description": site["reasoning"],
                "site_id": site["site_id"],
                "trees_needed": site["estimated_trees_needed"],
                "recommended_species": site["recommended_species"],
                "wind_reduction_potential": site["wind_reduction_potential"],
                "estimated_cost": site["estimated_trees_needed"] * 120,
            })
        
        actions.append({
            "action_id": "monitoring_enhance",
            "type": "monitoring",
            "priority": "medium",
            "title": "增强风场监测",
            "description": "在关键风廊增设风速监测点，实时评估防风效果",
            "estimated_cost": 5000,
        })
        
        return actions
    
    def simulate_planting_scenario(
        self,
        planting_plan: List[Dict],
        wind_data: Dict = None
    ) -> Dict[str, Any]:
        if not self._current_analysis:
            self.analyze_current_state(wind_data)
        
        base_protection = self._current_analysis["wind_reduction_analysis"]["average_wind_protection_score"]
        
        total_trees = sum(p.get("trees_needed", 0) for p in planting_plan)
        total_cost = sum(p.get("estimated_cost", 0) for p in planting_plan)
        
        improvement_estimate = min(0.4, total_trees * 0.005)
        new_protection = min(1.0, base_protection + improvement_estimate)
        
        wind_speed = wind_data.get("speed", 5.0) if wind_data else 5.0
        current_dust_risk = self._calculate_dust_risk(wind_speed, base_protection)
        improved_dust_risk = self._calculate_dust_risk(wind_speed, new_protection)
        
        carbon_benefit = total_trees * 15
        
        return {
            "timestamp": datetime.now().isoformat(),
            "base_analysis": {
                "average_wind_protection": round(base_protection, 3),
                "dust_risk_level": current_dust_risk["level"],
                "dust_risk_score": round(current_dust_risk["score"], 2),
            },
            "scenario_analysis": {
                "total_trees_planned": total_trees,
                "total_estimated_cost": total_cost,
                "estimated_wind_protection_improvement": round(improvement_estimate, 3),
                "new_average_wind_protection": round(new_protection, 3),
                "improved_dust_risk_level": improved_dust_risk["level"],
                "improved_dust_risk_score": round(improved_dust_risk["score"], 2),
                "carbon_benefit_kg_per_year": carbon_benefit,
                "carbon_benefit_kg_over_10_years": carbon_benefit * 10,
            },
            "recommendation": self._generate_scenario_recommendation(
                base_protection, new_protection, total_cost
            ),
        }
    
    def _calculate_dust_risk(self, wind_speed: float, protection_score: float) -> Dict:
        base_risk = wind_speed / 20.0
        risk_score = base_risk * (1.0 - protection_score * 0.7)
        
        if risk_score < 0.2:
            level = "low"
        elif risk_score < 0.4:
            level = "medium"
        elif risk_score < 0.6:
            level = "high"
        else:
            level = "critical"
        
        return {"score": risk_score, "level": level}
    
    def _generate_scenario_recommendation(
        self,
        base_protection: float,
        new_protection: float,
        total_cost: float
    ) -> str:
        improvement = new_protection - base_protection
        
        if improvement < 0.1:
            return "当前方案改善效果有限，建议重新评估种植位置选择。"
        elif improvement < 0.2:
            return f"方案有一定改善效果（提升{improvement*100:.1f}%），投资{total_cost}元基本合理。"
        elif improvement < 0.3:
            return f"方案改善效果良好（提升{improvement*100:.1f}%），建议按计划实施。"
        else:
            return f"方案改善效果显著（提升{improvement*100:.1f}%），强烈推荐优先实施。"
    
    def record_planting(
        self,
        zone_id: str,
        tree_count: int,
        species: str,
        cost: float = 0.0
    ) -> Dict:
        record = {
            "timestamp": datetime.now().isoformat(),
            "zone_id": zone_id,
            "tree_count": tree_count,
            "species": species,
            "cost": cost,
            "carbon_credit_earned": tree_count * 5,
        }
        
        self.planting_history.append(record)
        
        return record
    
    def get_planting_history(self, days: int = 30) -> List[Dict]:
        if days <= 0:
            return self.planting_history
        
        cutoff = datetime.now() - timedelta(days=days)
        return [
            h for h in self.planting_history
            if datetime.fromisoformat(h["timestamp"]) >= cutoff
        ]
    
    def get_summary(self) -> Dict:
        if not self._current_analysis:
            self.analyze_current_state()
        
        zones_analysis = self._current_analysis.get("zones_analysis", [])
        total_current = sum(z.get("current_trees", 0) for z in zones_analysis)
        total_optimal = sum(z.get("optimal_trees", 0) for z in zones_analysis)
        total_deficit = sum(z.get("deficit", 0) for z in zones_analysis)
        
        weak_points = self._current_analysis.get("weak_points", [])
        critical_count = sum(1 for w in weak_points if w["severity"] == "critical")
        high_count = sum(1 for w in weak_points if w["severity"] == "high")
        
        wind_analysis = self._current_analysis.get("wind_reduction_analysis", {})
        
        return {
            "timestamp": datetime.now().isoformat(),
            "community_overview": {
                "total_zones": len(zones_analysis),
                "total_current_trees": total_current,
                "total_optimal_trees": total_optimal,
                "total_deficit": total_deficit,
                "deficit_percentage": round(total_deficit / total_optimal * 100, 1) if total_optimal > 0 else 0,
            },
            "wind_protection_status": {
                "average_protection_score": wind_analysis.get("average_wind_protection_score", 0),
                "max_protection_score": wind_analysis.get("max_wind_protection_score", 0),
                "min_protection_score": wind_analysis.get("min_wind_protection_score", 0),
                "status_rating": self._get_protection_rating(wind_analysis.get("average_wind_protection_score", 0)),
            },
            "alerts": {
                "critical_weak_points": critical_count,
                "high_priority_weak_points": high_count,
                "needs_attention": critical_count > 0 or high_count > 2,
            },
            "planting_activity": {
                "total_records": len(self.planting_history),
                "total_trees_planted": sum(h.get("tree_count", 0) for h in self.planting_history),
                "total_cost": sum(h.get("cost", 0) for h in self.planting_history),
                "total_carbon_credits_earned": sum(h.get("carbon_credit_earned", 0) for h in self.planting_history),
            },
        }
    
    def _get_protection_rating(self, score: float) -> str:
        if score >= 0.8:
            return "excellent"
        elif score >= 0.6:
            return "good"
        elif score >= 0.4:
            return "fair"
        elif score >= 0.2:
            return "poor"
        else:
            return "critical"


if __name__ == "__main__":
    print("测试风语者社区防风林动态补植算法...")
    
    wind_whisperer = WindWhisperer()
    
    print("\n1. 分析当前社区防风状态:")
    analysis = wind_whisperer.analyze_current_state(
        wind_data={"speed": 7.5, "direction": "NW", "level": 4}
    )
    
    print(f"   风场分析:")
    print(f"     平均防护分数: {analysis['wind_reduction_analysis']['average_wind_protection_score']}")
    print(f"     最大防护分数: {analysis['wind_reduction_analysis']['max_wind_protection_score']}")
    
    print(f"\n   区域分析 (按优先级):")
    for zone in analysis["zones_analysis"][:3]:
        print(f"     {zone['zone_name']}: {zone['current_trees']}/{zone['optimal_trees']} 棵 (缺口{zone['deficit']}), 优先级分数: {zone['priority_score']:.1f}")
    
    print(f"\n   薄弱点分析:")
    for wp in analysis["weak_points"]:
        print(f"     [{wp['severity'].upper()}] {wp['zone_name']}: {wp['weakness_type']} - 需要{wp['estimated_trees_needed']}棵树")
    
    print(f"\n   最优种植位置:")
    for site in analysis["optimal_planting_sites"][:3]:
        print(f"     [{site['priority'].upper()}] {site['description']} - 潜在减风{site['wind_reduction_potential']*100:.0f}%")
    
    print(f"\n   推荐树种 (按分数):")
    for species in analysis["species_recommendations"][:3]:
        print(f"     {species['name']}: 分数{species['recommendation_score']}, 抗风{species['wind_resistance']}")
    
    print("\n2. 模拟种植方案效果:")
    planting_plan = analysis["priority_actions"][:2]
    simulation = wind_whisperer.simulate_planting_scenario(
        planting_plan=planting_plan,
        wind_data={"speed": 7.5, "direction": "NW"}
    )
    
    print(f"   基准防护分数: {simulation['base_analysis']['average_wind_protection']}")
    print(f"   模拟后防护分数: {simulation['scenario_analysis']['new_average_wind_protection']}")
    print(f"   改善幅度: {simulation['scenario_analysis']['estimated_wind_protection_improvement']*100:.1f}%")
    print(f"   基准扬尘风险: {simulation['base_analysis']['dust_risk_level']}")
    print(f"   模拟后扬尘风险: {simulation['scenario_analysis']['improved_dust_risk_level']}")
    print(f"   年碳吸收效益: {simulation['scenario_analysis']['carbon_benefit_kg_per_year']} kg")
    print(f"   建议: {simulation['recommendation']}")
    
    print("\n3. 记录种植活动:")
    record = wind_whisperer.record_planting(
        zone_id="zone_b",
        tree_count=10,
        species="seabuckthorn",
        cost=800
    )
    print(f"   记录成功: {record['tree_count']}棵{record['species']}, 获得{record['carbon_credit_earned']}碳积分")
    
    print("\n4. 系统摘要:")
    summary = wind_whisperer.get_summary()
    print(f"   社区总览: {summary['community_overview']['total_current_trees']}/{summary['community_overview']['total_optimal_trees']}棵, 缺口{summary['community_overview']['deficit_percentage']}%")
    print(f"   防风状态: {summary['wind_protection_status']['status_rating']} (平均{summary['wind_protection_status']['average_protection_score']})")
    print(f"   警报: 关键薄弱点{summary['alerts']['critical_weak_points']}个, 高优先级{summary['alerts']['high_priority_weak_points']}个")
