from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import math
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("Warning: numpy not available. Using standard Python lists.")

try:
    import torch
    import torch.nn as nn
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("Warning: PyTorch not available. Some features may be limited.")

from rl_engine.weather_simulator import ChangchunSpringSimulator, ActionType


class EnvironmentState:
    def __init__(self, max_history: int = 24):
        self.max_history = max_history
        self.weather_history: List[Dict[str, Any]] = []
        self.community_state = {
            "resources_deployed": {
                "wind_inspectors": 0,
                "dust_supplies": 0,
                "elderly_checkers": 0,
            },
            "community_morale": 1.0,
            "carbon_balance": 0,
            "aid_requests_pending": 0,
            "aid_requests_completed": 0,
            "supplies_available": {
                "n95_masks": 100,
                "wind_breaks": 50,
                "safety_ropes": 30,
                "goggles": 40,
            },
        }
        self.recent_actions: List[int] = []
        self.cumulative_reward = 0.0
    
    def update_weather(self, weather: Dict[str, Any]):
        self.weather_history.append(weather)
        if len(self.weather_history) > self.max_history:
            self.weather_history = self.weather_history[-self.max_history:]
    
    def to_vector(self) -> List[float]:
        if not self.weather_history:
            return [0.0] * 30
        
        current = self.weather_history[-1]
        
        features = []
        
        features.append(current["wind_level"] / 8.0)
        features.append(current["wind_speed"] / 20.0)
        features.append(current["aqi"] / 500.0)
        features.append(current["pm25"] / 500.0)
        features.append(current["temperature"] / 40.0)
        features.append(current["humidity"] / 100.0)
        features.append(current["severity_score"])
        
        features.append(1.0 if current["events"]["high_wind"] else 0.0)
        features.append(1.0 if current["events"]["dust_storm"] else 0.0)
        features.append(1.0 if current["events"]["cold_snap"] else 0.0)
        
        if len(self.weather_history) >= 6:
            recent = self.weather_history[-6:]
            avg_wind = sum(w["wind_level"] for w in recent) / 6
            avg_aqi = sum(w["aqi"] for w in recent) / 6
            trend_wind = recent[-1]["wind_level"] - recent[0]["wind_level"]
            trend_aqi = recent[-1]["aqi"] - recent[0]["aqi"]
            
            features.append(avg_wind / 8.0)
            features.append(avg_aqi / 500.0)
            features.append(max(-1.0, min(1.0, trend_wind / 4.0)))
            features.append(max(-1.0, min(1.0, trend_aqi / 100.0)))
        else:
            features.extend([0.0, 0.0, 0.0, 0.0])
        
        resources = self.community_state["resources_deployed"]
        features.append(resources["wind_inspectors"] / 10.0)
        features.append(resources["dust_supplies"] / 10.0)
        features.append(resources["elderly_checkers"] / 10.0)
        
        features.append(self.community_state["community_morale"])
        features.append(self.community_state["aid_requests_pending"] / 20.0)
        features.append(self.community_state["aid_requests_completed"] / 100.0)
        
        last_5_actions = self.recent_actions[-5:] if len(self.recent_actions) >= 5 else self.recent_actions
        for _ in range(5 - len(last_5_actions)):
            features.append(0.0)
        for action in last_5_actions:
            features.append(action / len(ActionType))
        
        while len(features) < 30:
            features.append(0.0)
        
        return features[:30]
    
    def get_info(self) -> Dict[str, Any]:
        return {
            "weather_history_length": len(self.weather_history),
            "current_weather": self.weather_history[-1] if self.weather_history else None,
            "community_state": self.community_state.copy(),
            "cumulative_reward": self.cumulative_reward,
        }


class ClimateResilienceGym:
    OBSERVATION_DIM = 30
    ACTION_DIM = len(ActionType)
    
    WIND_LEVEL_THRESHOLD = 5
    AQI_THRESHOLD = 150
    
    def __init__(
        self,
        seed: int = None,
        max_steps_per_episode: int = 100,
        use_changchun_profile: bool = True,
    ):
        self.seed = seed
        self.max_steps_per_episode = max_steps_per_episode
        self.use_changchun_profile = use_changchun_profile
        
        self.weather_simulator = ChangchunSpringSimulator(seed=seed)
        self.state = EnvironmentState(max_history=24)
        
        self.current_step = 0
        self.episode_count = 0
        self.episode_history: List[Dict[str, Any]] = []
        
        self._action_help_requests = {
            ActionType.DO_NOTHING: 0,
            ActionType.DEPLOY_WIND_INSPECTORS: 5,
            ActionType.DEPLOY_DUST_SUPPLIES: 8,
            ActionType.ACTIVATE_ELDERLY_CHECK: 3,
            ActionType.DEPLOY_ALL_RESOURCES: 15,
            ActionType.ISSUE_EARLY_WARNING: 2,
            ActionType.MOBILIZE_COMMUNITY: 10,
        }
        
        self._action_costs = {
            ActionType.DO_NOTHING: 0.0,
            ActionType.DEPLOY_WIND_INSPECTORS: 5.0,
            ActionType.DEPLOY_DUST_SUPPLIES: 3.0,
            ActionType.ACTIVATE_ELDERLY_CHECK: 2.0,
            ActionType.DEPLOY_ALL_RESOURCES: 15.0,
            ActionType.ISSUE_EARLY_WARNING: 1.0,
            ActionType.MOBILIZE_COMMUNITY: 8.0,
        }
    
    def reset(self, start_day: int = None) -> Tuple[List[float], Dict[str, Any]]:
        if start_day is not None:
            self.weather_simulator.current_day = start_day
            self.weather_simulator.current_hour = 0
        
        self.weather_simulator.history = []
        self.state = EnvironmentState(max_history=24)
        
        initial_weather = self.weather_simulator.generate_hourly_weather()
        self.state.update_weather(initial_weather)
        
        self.current_step = 0
        self.episode_count += 1
        
        return self.state.to_vector(), self.state.get_info()
    
    def step(self, action: int) -> Tuple[List[float], float, bool, Dict[str, Any]]:
        try:
            action_enum = ActionType(action)
        except ValueError:
            action_enum = ActionType.DO_NOTHING
        
        current_weather = self.state.weather_history[-1] if self.state.weather_history else {}
        
        reward = self._calculate_reward(action_enum, current_weather)
        
        self._apply_action(action_enum, current_weather)
        
        new_weather = self.weather_simulator.advance_time()[0]
        self.state.update_weather(new_weather)
        
        self.state.recent_actions.append(action)
        if len(self.state.recent_actions) > 10:
            self.state.recent_actions = self.state.recent_actions[-10:]
        
        self.current_step += 1
        done = self.current_step >= self.max_steps_per_episode
        
        if done:
            episode_data = {
                "episode": self.episode_count,
                "steps": self.current_step,
                "cumulative_reward": self.state.cumulative_reward,
                "final_weather": new_weather,
            }
            self.episode_history.append(episode_data)
        
        self.state.cumulative_reward += reward
        
        return (
            self.state.to_vector(),
            reward,
            done,
            self.state.get_info(),
        )
    
    def _calculate_reward(self, action: ActionType, weather: Dict[str, Any]) -> float:
        if not weather:
            return 0.0
        
        wind_level = weather.get("wind_level", 0)
        aqi = weather.get("aqi", 0)
        severity = weather.get("severity_score", 0.0)
        
        is_high_wind = wind_level >= self.WIND_LEVEL_THRESHOLD
        is_high_aqi = aqi >= self.AQI_THRESHOLD
        
        reward = 0.0
        
        if is_high_wind or is_high_aqi:
            if action == ActionType.DEPLOY_WIND_INSPECTORS and is_high_wind:
                reward += 10.0
            elif action == ActionType.DEPLOY_DUST_SUPPLIES and is_high_aqi:
                reward += 8.0
            elif action == ActionType.DEPLOY_ALL_RESOURCES and (is_high_wind and is_high_aqi):
                reward += 20.0
            elif action == ActionType.ISSUE_EARLY_WARNING:
                reward += 3.0
            elif action == ActionType.ACTIVATE_ELDERLY_CHECK:
                reward += 5.0
            elif action == ActionType.MOBILIZE_COMMUNITY and severity > 0.5:
                reward += 12.0
            
            if severity > 0.7:
                if action != ActionType.DO_NOTHING:
                    reward += 5.0
            
            if action == ActionType.DO_NOTHING:
                reward -= 5.0 * severity
        else:
            if action == ActionType.DO_NOTHING:
                reward += 1.0
            else:
                cost = self._action_costs.get(action, 0.0)
                reward -= cost * 0.5
        
        event_bonus = 0.0
        if is_high_wind and action in [ActionType.DEPLOY_WIND_INSPECTORS, ActionType.DEPLOY_ALL_RESOURCES]:
            event_bonus += wind_level * 0.5
        if is_high_aqi and action in [ActionType.DEPLOY_DUST_SUPPLIES, ActionType.DEPLOY_ALL_RESOURCES]:
            event_bonus += (aqi / 50.0) * 0.5
        
        reward += event_bonus
        
        return reward
    
    def _apply_action(self, action: ActionType, weather: Dict[str, Any]):
        resources = self.state.community_state["resources_deployed"]
        supplies = self.state.community_state["supplies_available"]
        
        if action == ActionType.DEPLOY_WIND_INSPECTORS:
            resources["wind_inspectors"] = min(10, resources["wind_inspectors"] + 2)
            supplies["safety_ropes"] = max(0, supplies["safety_ropes"] - 5)
            self.state.community_state["aid_requests_completed"] += 2
            
        elif action == ActionType.DEPLOY_DUST_SUPPLIES:
            resources["dust_supplies"] = min(10, resources["dust_supplies"] + 3)
            supplies["n95_masks"] = max(0, supplies["n95_masks"] - 10)
            self.state.community_state["aid_requests_completed"] += 3
            
        elif action == ActionType.ACTIVATE_ELDERLY_CHECK:
            resources["elderly_checkers"] = min(10, resources["elderly_checkers"] + 1)
            self.state.community_state["aid_requests_completed"] += 1
            
        elif action == ActionType.DEPLOY_ALL_RESOURCES:
            resources["wind_inspectors"] = 10
            resources["dust_supplies"] = 10
            resources["elderly_checkers"] = 10
            supplies["n95_masks"] = max(0, supplies["n95_masks"] - 20)
            supplies["safety_ropes"] = max(0, supplies["safety_ropes"] - 10)
            self.state.community_state["aid_requests_completed"] += 8
            
        elif action == ActionType.ISSUE_EARLY_WARNING:
            self.state.community_state["community_morale"] = min(
                1.0, self.state.community_state["community_morale"] + 0.1
            )
            
        elif action == ActionType.MOBILIZE_COMMUNITY:
            self.state.community_state["community_morale"] = min(
                1.0, self.state.community_state["community_morale"] + 0.2
            )
            self.state.community_state["carbon_balance"] += 10
        
        self.state.community_state["aid_requests_pending"] = max(
            0, self.state.community_state["aid_requests_pending"] - 
            self.state.community_state["aid_requests_completed"] // 10
        )
    
    def render(self, mode: str = "text"):
        if mode == "text":
            info = self.state.get_info()
            current = info.get("current_weather", {})
            
            print("=" * 60)
            print(f"ClimateResilienceGym - 第 {self.current_step} 步")
            print("=" * 60)
            
            if current:
                print(f"\n【当前天气】")
                print(f"  风力等级: {current.get('wind_level', 0)} 级 ({current.get('wind_speed', 0)} m/s)")
                print(f"  AQI: {current.get('aqi', 0)}")
                print(f"  温度: {current.get('temperature', 0)}°C")
                print(f"  湿度: {current.get('humidity', 0)}%")
                print(f"  严重程度: {current.get('severity_score', 0):.2f}")
                print(f"  事件: 大风={current['events'].get('high_wind', False)}, "
                      f"沙尘={current['events'].get('dust_storm', False)}, "
                      f"倒春寒={current['events'].get('cold_snap', False)}")
            
            resources = info.get("community_state", {}).get("resources_deployed", {})
            print(f"\n【资源部署】")
            print(f"  防风巡查: {resources.get('wind_inspectors', 0)}")
            print(f"  防尘物资: {resources.get('dust_supplies', 0)}")
            print(f"  老人探访: {resources.get('elderly_checkers', 0)}")
            
            print(f"\n【累计奖励】: {info.get('cumulative_reward', 0):.2f}")
            print("=" * 60)
    
    def get_available_actions(self) -> List[int]:
        return [a.value for a in ActionType]
    
    def get_action_meanings(self) -> Dict[int, str]:
        action_names = {
            ActionType.DO_NOTHING: "保持现状",
            ActionType.DEPLOY_WIND_INSPECTORS: "部署防风巡查",
            ActionType.DEPLOY_DUST_SUPPLIES: "部署防尘物资",
            ActionType.ACTIVATE_ELDERLY_CHECK: "激活老人探访",
            ActionType.DEPLOY_ALL_RESOURCES: "部署全部资源",
            ActionType.ISSUE_EARLY_WARNING: "发布预警",
            ActionType.MOBILIZE_COMMUNITY: "动员社区",
        }
        return {k.value: v for k, v in action_names.items()}
    
    def sample_action(self) -> int:
        return random.choice(self.get_available_actions())
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "episodes_completed": self.episode_count,
            "current_step": self.current_step,
            "max_steps_per_episode": self.max_steps_per_episode,
            "weather_statistics": self.weather_simulator.get_statistics(),
            "episode_history": self.episode_history[-10:] if self.episode_history else [],
            "observation_dimension": self.OBSERVATION_DIM,
            "action_dimension": self.ACTION_DIM,
            "config": {
                "seed": self.seed,
                "use_changchun_profile": self.use_changchun_profile,
                "wind_threshold": self.WIND_LEVEL_THRESHOLD,
                "aqi_threshold": self.AQI_THRESHOLD,
            },
        }


if NUMPY_AVAILABLE:
    class ClimateResilienceGymNumpy(ClimateResilienceGym):
        def reset(self, start_day: int = None) -> Tuple["np.ndarray", Dict[str, Any]]:
            state_vec, info = super().reset(start_day)
            return np.array(state_vec, dtype=np.float32), info
        
        def step(self, action: int) -> Tuple["np.ndarray", float, bool, Dict[str, Any]]:
            state_vec, reward, done, info = super().step(action)
            return np.array(state_vec, dtype=np.float32), reward, done, info
