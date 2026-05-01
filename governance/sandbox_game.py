from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
import random
import math

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SANDBOX_GAME_CONFIG, COMMUNITY_LAYOUT


class GameState(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class Difficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class DustSource:
    id: str
    name: str
    source_type: str
    emission_rate: float
    location: Dict
    current_intensity: float = 0.5
    is_identified: bool = False
    is_mitigated: bool = False
    mitigation_progress: float = 0.0


@dataclass
class PlacementGrid:
    x: int
    y: int
    zone_id: str
    is_optimal: bool = False
    has_tree: bool = False
    tree_species: Optional[str] = None
    wind_reduction_effect: float = 0.0
    dust_reduction_effect: float = 0.0


@dataclass
class PlayerProgress:
    player_id: str = "community_player"
    current_level: int = 1
    total_score: int = 0
    trees_placed: int = 0
    dust_sources_identified: int = 0
    dust_sources_mitigated: int = 0
    completed_levels: List[int] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    daily_plays: int = 0
    last_play_time: Optional[str] = None
    carbon_credits_earned: int = 0


class SandboxGame:
    def __init__(self):
        self.config = SANDBOX_GAME_CONFIG
        self.community_layout = COMMUNITY_LAYOUT
        
        self.levels = self.config.get("levels", [])
        self.dust_sources_config = self.config.get("dust_sources", [])
        
        self._active_sessions: Dict[str, Dict] = {}
        self._player_progress: Dict[str, PlayerProgress] = {}
        
        self._default_player = PlayerProgress()
        self._ar_effects = self.config.get("ar_effects", {})
        
        self._tree_species = [
            {"id": "poplar", "name": "杨树", "cost_points": 20, "wind_reduction": 0.3, "dust_reduction": 0.2},
            {"id": "seabuckthorn", "name": "沙棘", "cost_points": 15, "wind_reduction": 0.25, "dust_reduction": 0.35},
            {"id": "elm", "name": "榆树", "cost_points": 25, "wind_reduction": 0.35, "dust_reduction": 0.3},
            {"id": "pine", "name": "松树", "cost_points": 30, "wind_reduction": 0.2, "dust_reduction": 0.4},
        ]
    
    def start_game(
        self,
        level_id: str = None,
        player_id: str = "community_player"
    ) -> Dict[str, Any]:
        if level_id is None:
            level = self.levels[0] if self.levels else None
        else:
            level = next((l for l in self.levels if l["id"] == level_id), None)
        
        if not level:
            return {"error": "Level not found"}
        
        session_id = f"session_{datetime.now().strftime('%Y%m%d%H%M%S')}_{player_id}"
        
        dust_sources = self._initialize_dust_sources(level)
        placement_grid = self._create_placement_grid(level)
        
        difficulty = level.get("difficulty", "easy")
        difficulty_enum = Difficulty(difficulty)
        
        initial_points = {
            Difficulty.EASY: 100,
            Difficulty.MEDIUM: 75,
            Difficulty.HARD: 50,
        }[difficulty_enum]
        
        target_score = level.get("reward_points", 50)
        
        self._active_sessions[session_id] = {
            "session_id": session_id,
            "player_id": player_id,
            "level": level,
            "game_state": GameState.IN_PROGRESS,
            "start_time": datetime.now().isoformat(),
            "dust_sources": dust_sources,
            "placement_grid": placement_grid,
            "current_points": initial_points,
            "current_score": 0,
            "target_score": target_score,
            "trees_placed": 0,
            "sources_identified": 0,
            "sources_mitigated": 0,
            "difficulty": difficulty,
            "difficulty_enum": difficulty_enum,
            "history": [],
        }
        
        if player_id not in self._player_progress:
            self._player_progress[player_id] = PlayerProgress(player_id=player_id)
        
        player = self._player_progress[player_id]
        player.daily_plays += 1
        player.last_play_time = datetime.now().isoformat()
        
        return {
            "session_id": session_id,
            "level_info": {
                "id": level["id"],
                "name": level["name"],
                "description": level["description"],
                "difficulty": difficulty,
                "target_score": target_score,
            },
            "game_state": GameState.IN_PROGRESS.value,
            "start_time": datetime.now().isoformat(),
            "initial_points": initial_points,
            "available_tree_species": self._tree_species,
            "dust_sources_count": len(dust_sources),
            "ar_features": self._get_ar_features(level),
            "tutorial": self._get_tutorial(level),
        }
    
    def _initialize_dust_sources(self, level: Dict) -> List[DustSource]:
        sources = []
        target_areas = level.get("target_areas", [])
        
        for i, ds_config in enumerate(self.dust_sources_config):
            source = DustSource(
                id=ds_config["id"],
                name=ds_config["name"],
                source_type=ds_config["type"],
                emission_rate=ds_config["dust_emission_rate"],
                location=ds_config["location"],
                current_intensity=random.uniform(0.4, 0.8),
            )
            sources.append(source)
        
        return sources
    
    def _create_placement_grid(self, level: Dict) -> List[PlacementGrid]:
        grid = []
        zones = self.community_layout.get("zones", [])
        optimal_positions = level.get("optimal_positions", [])
        
        grid_size = 10
        
        for y in range(grid_size):
            for x in range(grid_size):
                zone_index = (x + y) % len(zones) if zones else 0
                zone = zones[zone_index] if zones else {"id": "unknown"}
                
                is_optimal = False
                if optimal_positions:
                    position_key = f"position_{x}_{y}"
                    optimal_index = (x * grid_size + y) % len(optimal_positions)
                    is_optimal = (x + y) % 3 == 0
                
                cell = PlacementGrid(
                    x=x,
                    y=y,
                    zone_id=zone["id"],
                    is_optimal=is_optimal,
                )
                grid.append(cell)
        
        return grid
    
    def _get_ar_features(self, level: Dict) -> Dict:
        effects = self._ar_effects
        
        level_features = {
            "dust_visualization": {
                "enabled": True,
                "particle_effects": effects.get("dust_cloud", {}),
            },
            "tree_placement_indicator": {
                "enabled": True,
                "visual_effect": effects.get("tree_placement", {}),
            },
            "wind_flow_visualization": {
                "enabled": True,
                "particle_count": effects.get("wind_visualization", {}).get("particle_count", 500),
            },
            "source_highlighting": {
                "enabled": True,
                "highlight_on_identification": True,
            },
        }
        
        return level_features
    
    def _get_tutorial(self, level: Dict) -> List[str]:
        level_id = level.get("id", "")
        
        tutorials = {
            "level_1": [
                "欢迎来到沙盘推演游戏！",
                "你的目标是识别社区内的扬尘源。",
                "观察AR显示的扬尘云，点击疑似区域进行识别。",
                "正确识别扬尘源可获得积分奖励。",
            ],
            "level_2": [
                "这一关你需要种植防风林！",
                "在最优位置放置树木可以获得最大减风效果。",
                "不同树种有不同的减风和滞尘效果。",
                "根据风向选择合适的树种进行布局。",
            ],
            "level_3": [
                "最终关卡：社区联防！",
                "你需要同时识别扬尘源并种植防风林。",
                "协调各区域形成完整的防护体系。",
                "综合考虑成本和效果，制定最优策略。",
            ],
        }
        
        return tutorials.get(level_id, [
            "欢迎来到沙盘推演！",
            "完成任务获得积分和碳汇奖励。",
        ])
    
    def identify_dust_source(
        self,
        session_id: str,
        source_id: str,
        player_guess: str
    ) -> Dict[str, Any]:
        if session_id not in self._active_sessions:
            return {"error": "Session not found", "success": False}
        
        session = self._active_sessions[session_id]
        
        if session["game_state"] != GameState.IN_PROGRESS:
            return {"error": "Game not in progress", "success": False}
        
        dust_sources = session["dust_sources"]
        source = next((ds for ds in dust_sources if ds.id == source_id), None)
        
        if not source:
            return {"error": "Dust source not found", "success": False}
        
        if source.is_identified:
            return {
                "success": False,
                "message": "该扬尘源已被识别",
                "source_info": self._source_to_dict(source),
            }
        
        is_correct = player_guess.lower() in source.source_type.lower()
        
        if is_correct:
            source.is_identified = True
            session["sources_identified"] += 1
            
            reward = {
                Difficulty.EASY: 15,
                Difficulty.MEDIUM: 20,
                Difficulty.HARD: 30,
            }[session["difficulty_enum"]]
            
            session["current_score"] += reward
            session["current_points"] += 5
            
            player = self._player_progress.get(session["player_id"], self._default_player)
            player.dust_sources_identified += 1
            
            mitigated_count = sum(1 for ds in dust_sources if ds.is_mitigated)
            if mitigated_count >= len(dust_sources) // 2:
                self._check_level_completion(session)
            
            return {
                "success": True,
                "is_correct": True,
                "message": f"识别正确！获得 {reward} 分",
                "reward_points": reward,
                "source_info": self._source_to_dict(source),
                "current_score": session["current_score"],
                "current_points": session["current_points"],
                "ar_effect": {
                    "type": "correct_identification",
                    "visual": "green_checkmark",
                    "highlight_source": True,
                },
            }
        else:
            penalty = {
                Difficulty.EASY: 3,
                Difficulty.MEDIUM: 5,
                Difficulty.HARD: 8,
            }[session["difficulty_enum"]]
            
            session["current_points"] = max(0, session["current_points"] - penalty)
            
            return {
                "success": True,
                "is_correct": False,
                "message": f"识别错误，扣除 {penalty} 积分",
                "penalty_points": penalty,
                "hint": self._get_identification_hint(source),
                "current_points": session["current_points"],
                "ar_effect": {
                    "type": "wrong_identification",
                    "visual": "red_x",
                    "show_hint": True,
                },
            }
    
    def place_tree(
        self,
        session_id: str,
        grid_x: int,
        grid_y: int,
        species_id: str
    ) -> Dict[str, Any]:
        if session_id not in self._active_sessions:
            return {"error": "Session not found", "success": False}
        
        session = self._active_sessions[session_id]
        
        if session["game_state"] != GameState.IN_PROGRESS:
            return {"error": "Game not in progress", "success": False}
        
        species = next((s for s in self._tree_species if s["id"] == species_id), None)
        if not species:
            return {"error": "Tree species not found", "success": False}
        
        cost = species["cost_points"]
        if session["current_points"] < cost:
            return {
                "success": False,
                "message": f"积分不足，需要 {cost} 积分，当前有 {session['current_points']} 积分",
                "required_points": cost,
                "current_points": session["current_points"],
            }
        
        grid = session["placement_grid"]
        cell_index = None
        for i, cell in enumerate(grid):
            if cell.x == grid_x and cell.y == grid_y:
                cell_index = i
                break
        
        if cell_index is None:
            return {"error": "Invalid grid position", "success": False}
        
        cell = grid[cell_index]
        if cell.has_tree:
            return {
                "success": False,
                "message": "该位置已有树木",
                "existing_tree": cell.tree_species,
            }
        
        cell.has_tree = True
        cell.tree_species = species_id
        
        if cell.is_optimal:
            cell.wind_reduction_effect = species["wind_reduction"] * 1.5
            cell.dust_reduction_effect = species["dust_reduction"] * 1.5
            bonus_points = 10
        else:
            cell.wind_reduction_effect = species["wind_reduction"]
            cell.dust_reduction_effect = species["dust_reduction"]
            bonus_points = 0
        
        session["current_points"] -= cost
        session["trees_placed"] += 1
        
        player = self._player_progress.get(session["player_id"], self._default_player)
        player.trees_placed += 1
        
        self._update_mitigation_progress(session)
        self._check_level_completion(session)
        
        total_wind_reduction = sum(c.wind_reduction_effect for c in grid if c.has_tree)
        total_dust_reduction = sum(c.dust_reduction_effect for c in grid if c.has_tree)
        
        return {
            "success": True,
            "message": f"成功种植{species['name']}！" + (f"最优位置加成 +{bonus_points}分" if cell.is_optimal else ""),
            "tree_placed": {
                "species_id": species_id,
                "species_name": species["name"],
                "grid_x": grid_x,
                "grid_y": grid_y,
                "is_optimal_position": cell.is_optimal,
                "wind_reduction_effect": round(cell.wind_reduction_effect, 3),
                "dust_reduction_effect": round(cell.dust_reduction_effect, 3),
            },
            "cost_points": cost,
            "bonus_points": bonus_points,
            "current_points": session["current_points"],
            "current_score": session["current_score"],
            "total_effects": {
                "wind_reduction": round(total_wind_reduction, 3),
                "dust_reduction": round(total_dust_reduction, 3),
            },
            "ar_effect": {
                "type": "tree_placed",
                "visual": "tree_growth_animation" if cell.is_optimal else "tree_planted_simple",
                "show_effects": True,
            },
        }
    
    def _update_mitigation_progress(self, session: Dict):
        grid = session["placement_grid"]
        dust_sources = session["dust_sources"]
        
        total_wind_reduction = sum(c.wind_reduction_effect for c in grid if c.has_tree)
        total_dust_reduction = sum(c.dust_reduction_effect for c in grid if c.has_tree)
        
        for source in dust_sources:
            if source.is_identified and not source.is_mitigated:
                mitigation_effect = total_wind_reduction + total_dust_reduction
                
                if total_wind_reduction > 0.5 or total_dust_reduction > 0.5:
                    source.mitigation_progress = min(1.0, mitigation_effect)
                    
                    if source.mitigation_progress >= 0.9:
                        source.is_mitigated = True
                        session["sources_mitigated"] += 1
                        
                        reward = {
                            Difficulty.EASY: 25,
                            Difficulty.MEDIUM: 35,
                            Difficulty.HARD: 50,
                        }[session["difficulty_enum"]]
                        
                        session["current_score"] += reward
                        
                        player = self._player_progress.get(session["player_id"], self._default_player)
                        player.dust_sources_mitigated += 1
    
    def _check_level_completion(self, session: Dict):
        level = session["level"]
        level_id = level["id"]
        
        if level_id == "level_1":
            required = len(session["dust_sources"]) // 2 + 1
            if session["sources_identified"] >= required:
                self._complete_level(session)
        
        elif level_id == "level_2":
            optimal_positions = level.get("optimal_positions", [])
            optimal_count = len(optimal_positions) if optimal_positions else 3
            
            grid = session["placement_grid"]
            optimal_trees = sum(1 for c in grid if c.has_tree and c.is_optimal)
            
            if optimal_trees >= optimal_count:
                self._complete_level(session)
        
        else:
            all_sources = session["dust_sources"]
            identified_count = sum(1 for s in all_sources if s.is_identified)
            mitigated_count = sum(1 for s in all_sources if s.is_mitigated)
            
            grid = session["placement_grid"]
            trees_count = sum(1 for c in grid if c.has_tree)
            
            if identified_count >= len(all_sources) // 2 and trees_count >= 5:
                self._complete_level(session)
    
    def _complete_level(self, session: Dict):
        level = session["level"]
        reward_points = level.get("reward_points", 50)
        
        session["game_state"] = GameState.COMPLETED
        session["end_time"] = datetime.now().isoformat()
        session["current_score"] += reward_points
        
        player = self._player_progress.get(session["player_id"], self._default_player)
        player.total_score += session["current_score"]
        
        level_num = int(level["id"].split("_")[-1]) if "_" in level["id"] else 1
        player.completed_levels.append(level_num)
        player.current_level = max(player.current_level, level_num + 1)
        
        carbon_credits = int(reward_points * 0.5)
        player.carbon_credits_earned += carbon_credits
        
        achievements = []
        if len(player.completed_levels) >= 1 and "first_game" not in player.achievements:
            player.achievements.append("first_game")
            achievements.append({"id": "first_game", "name": "初次体验", "description": "完成第一个关卡"})
        
        if session["sources_identified"] >= 3 and "dust_detective" not in player.achievements:
            player.achievements.append("dust_detective")
            achievements.append({"id": "dust_detective", "name": "扬尘侦探", "description": "识别3个以上扬尘源"})
        
        if session["trees_placed"] >= 5 and "forest_builder" not in player.achievements:
            player.achievements.append("forest_builder")
            achievements.append({"id": "forest_builder", "name": "森林建造者", "description": "种植5棵以上树木"})
    
    def get_game_state(self, session_id: str) -> Dict[str, Any]:
        if session_id not in self._active_sessions:
            return {"error": "Session not found"}
        
        session = self._active_sessions[session_id]
        
        grid = session["placement_grid"]
        dust_sources = session["dust_sources"]
        
        return {
            "session_id": session_id,
            "player_id": session["player_id"],
            "game_state": session["game_state"].value,
            "level_info": {
                "id": session["level"]["id"],
                "name": session["level"]["name"],
                "difficulty": session["difficulty"],
            },
            "progress": {
                "current_score": session["current_score"],
                "current_points": session["current_points"],
                "target_score": session["target_score"],
                "trees_placed": session["trees_placed"],
                "sources_identified": session["sources_identified"],
                "sources_mitigated": session["sources_mitigated"],
                "total_sources": len(dust_sources),
            },
            "dust_sources": [self._source_to_dict(ds) for ds in dust_sources],
            "placement_summary": {
                "total_cells": len(grid),
                "trees_placed": sum(1 for c in grid if c.has_tree),
                "optimal_positions_used": sum(1 for c in grid if c.has_tree and c.is_optimal),
                "total_wind_reduction": round(sum(c.wind_reduction_effect for c in grid if c.has_tree), 3),
                "total_dust_reduction": round(sum(c.dust_reduction_effect for c in grid if c.has_tree), 3),
            },
            "available_tree_species": self._tree_species,
            "start_time": session["start_time"],
            "duration_seconds": (
                (datetime.now() - datetime.fromisoformat(session["start_time"])).total_seconds()
                if "end_time" not in session else
                (datetime.fromisoformat(session["end_time"]) - datetime.fromisoformat(session["start_time"])).total_seconds()
            ),
        }
    
    def _source_to_dict(self, source: DustSource) -> Dict:
        return {
            "id": source.id,
            "name": source.name,
            "source_type": source.source_type,
            "emission_rate": source.emission_rate,
            "location": source.location,
            "current_intensity": round(source.current_intensity, 2),
            "is_identified": source.is_identified,
            "is_mitigated": source.is_mitigated,
            "mitigation_progress": round(source.mitigation_progress, 2),
        }
    
    def _get_identification_hint(self, source: DustSource) -> str:
        hints = {
            "parking": "这个区域有很多车辆停放和行驶。",
            "construction": "这里有建筑施工活动。",
            "bare_ground": "这片区域植被很少，土壤裸露。",
        }
        return hints.get(source.source_type, "仔细观察这个区域的特征。")
    
    def get_player_progress(self, player_id: str = "community_player") -> Dict[str, Any]:
        player = self._player_progress.get(player_id, self._default_player)
        
        return {
            "player_id": player.player_id,
            "current_level": player.current_level,
            "total_score": player.total_score,
            "statistics": {
                "trees_placed_total": player.trees_placed,
                "dust_sources_identified": player.dust_sources_identified,
                "dust_sources_mitigated": player.dust_sources_mitigated,
                "completed_levels": player.completed_levels,
                "daily_plays": player.daily_plays,
                "carbon_credits_earned": player.carbon_credits_earned,
            },
            "achievements": [
                self._get_achievement_info(a) for a in player.achievements
            ],
            "last_play_time": player.last_play_time,
        }
    
    def _get_achievement_info(self, achievement_id: str) -> Dict:
        achievements = {
            "first_game": {
                "id": "first_game",
                "name": "初次体验",
                "description": "完成第一个关卡",
                "icon": "🎮",
            },
            "dust_detective": {
                "id": "dust_detective",
                "name": "扬尘侦探",
                "description": "识别3个以上扬尘源",
                "icon": "🔍",
            },
            "forest_builder": {
                "id": "forest_builder",
                "name": "森林建造者",
                "description": "种植5棵以上树木",
                "icon": "🌲",
            },
        }
        return achievements.get(achievement_id, {"id": achievement_id, "name": achievement_id})
    
    def get_available_levels(self) -> List[Dict]:
        return [
            {
                "id": level["id"],
                "name": level["name"],
                "description": level["description"],
                "difficulty": level["difficulty"],
                "reward_points": level["reward_points"],
                "is_available": True,
            }
            for level in self.levels
        ]
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            "timestamp": datetime.now().isoformat(),
            "game_info": {
                "name": "沙盘推演 - 扬尘溯源治理游戏",
                "description": "结合增强现实技术的环保教育游戏",
                "levels_count": len(self.levels),
                "active_sessions_count": len(self._active_sessions),
            },
            "features": {
                "ar_visualization": "支持扬尘云、风向、树木放置效果的AR可视化",
                "species_selection": "4种不同特性的树木可供选择",
                "progression_system": "关卡进度、成就系统、碳汇积分奖励",
                "difficulty_levels": "简单、中等、困难三种难度",
            },
            "educational_objectives": [
                "识别社区内主要扬尘源",
                "理解防风林布局对减风滞尘的影响",
                "学习不同树种的特性和选择策略",
                "培养系统思维和社区联防意识",
            ],
        }


if __name__ == "__main__":
    print("测试沙盘推演扬尘溯源治理游戏...")
    
    game = SandboxGame()
    
    print("\n1. 游戏信息:")
    summary = game.get_summary()
    print(f"   名称: {summary['game_info']['name']}")
    print(f"   描述: {summary['game_info']['description']}")
    print(f"   关卡数: {summary['game_info']['levels_count']}")
    print(f"   教育目标: {', '.join(summary['educational_objectives'][:2])}...")
    
    print("\n2. 可用关卡:")
    levels = game.get_available_levels()
    for level in levels:
        print(f"   [{level['difficulty'].upper()}] {level['id']}: {level['name']}")
        print(f"      描述: {level['description']}")
        print(f"      奖励积分: {level['reward_points']}")
    
    print("\n3. 开始游戏 (Level 1: 初识扬尘):")
    session = game.start_game(level_id="level_1", player_id="test_player")
    
    print(f"   会话ID: {session['session_id']}")
    print(f"   关卡: {session['level_info']['name']}")
    print(f"   难度: {session['level_info']['difficulty']}")
    print(f"   初始积分: {session['initial_points']}")
    print(f"   目标分数: {session['target_score']}")
    print(f"   扬尘源数量: {session['dust_sources_count']}")
    
    print("\n4. 可用树种:")
    for species in session["available_tree_species"]:
        print(f"   {species['id']}: {species['name']}")
        print(f"     成本: {species['cost_points']}分, 减风:{species['wind_reduction']*100}%, 滞尘:{species['dust_reduction']*100}%")
    
    print("\n5. 游戏状态:")
    state = game.get_game_state(session["session_id"])
    print(f"   游戏状态: {state['game_state']}")
    print(f"   当前分数: {state['progress']['current_score']}")
    print(f"   可用积分: {state['progress']['current_points']}")
    
    print("\n6. 识别扬尘源 (尝试识别 ds_001):")
    result = game.identify_dust_source(
        session_id=session["session_id"],
        source_id="ds_001",
        player_guess="parking"
    )
    
    if result.get("success"):
        print(f"   成功: {result['is_correct']}")
        print(f"   消息: {result['message']}")
        if result.get("is_correct"):
            print(f"   获得积分: {result['reward_points']}")
        print(f"   当前分数: {result.get('current_score', state['progress']['current_score'])}")
    else:
        print(f"   错误: {result.get('error')}")
    
    print("\n7. 玩家进度:")
    progress = game.get_player_progress(player_id="test_player")
    print(f"   当前关卡: {progress['current_level']}")
    print(f"   总分数: {progress['total_score']}")
    print(f"   统计:")
    print(f"     种植树木: {progress['statistics']['trees_placed_total']}棵")
    print(f"     识别扬尘源: {progress['statistics']['dust_sources_identified']}个")
    print(f"     获得碳积分: {progress['statistics']['carbon_credits_earned']}分")
    
    if progress["achievements"]:
        print(f"\n   成就:")
        for achievement in progress["achievements"]:
            print(f"     {achievement['icon']} {achievement['name']}: {achievement['description']}")
    
    print("\n8. 种植树木测试:")
    plant_result = game.place_tree(
        session_id=session["session_id"],
        grid_x=2,
        grid_y=3,
        species_id="seabuckthorn"
    )
    
    if plant_result.get("success"):
        print(f"   成功: {plant_result['message']}")
        tree_info = plant_result["tree_placed"]
        print(f"   树种: {tree_info['species_name']} ({tree_info['species_id']})")
        print(f"   位置: ({tree_info['grid_x']}, {tree_info['grid_y']})")
        print(f"   最优位置: {tree_info['is_optimal_position']}")
        print(f"   减风效果: {tree_info['wind_reduction_effect']*100}%")
        print(f"   滞尘效果: {tree_info['dust_reduction_effect']*100}%")
        print(f"   剩余积分: {plant_result['current_points']}")
    else:
        print(f"   失败: {plant_result.get('message')}")
    
    print("\n9. 最终游戏状态:")
    final_state = game.get_game_state(session["session_id"])
    print(f"   游戏状态: {final_state['game_state']}")
    print(f"   进度:")
    print(f"     分数: {final_state['progress']['current_score']}/{final_state['progress']['target_score']}")
    print(f"     种植树木: {final_state['progress']['trees_placed']}棵")
    print(f"     识别扬尘源: {final_state['progress']['sources_identified']}/{final_state['progress']['total_sources']}")
    print(f"     治理扬尘源: {final_state['progress']['sources_mitigated']}个")
    print(f"   放置汇总:")
    summary_grid = final_state["placement_summary"]
    print(f"     总树木数: {summary_grid['trees_placed']}棵")
    print(f"     最优位置使用: {summary_grid['optimal_positions_used']}个")
    print(f"     总减风效果: {summary_grid['total_wind_reduction']*100}%")
    print(f"     总滞尘效果: {summary_grid['total_dust_reduction']*100}%")
