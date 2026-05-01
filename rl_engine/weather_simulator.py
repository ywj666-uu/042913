from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random
import math
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SEASON_CONFIG


class ActionType(Enum):
    DO_NOTHING = 0
    DEPLOY_WIND_INSPECTORS = 1
    DEPLOY_DUST_SUPPLIES = 2
    ACTIVATE_ELDERLY_CHECK = 3
    DEPLOY_ALL_RESOURCES = 4
    ISSUE_EARLY_WARNING = 5
    MOBILIZE_COMMUNITY = 6


class ChangchunSpringSimulator:
    BASE_WIND_LEVEL = 3
    BASE_AQI = 60
    
    HIGH_WIND_PROBABILITY = 0.4
    DUST_STORM_PROBABILITY = 0.2
    COLD_SNAP_PROBABILITY = 0.15
    
    WIND_LEVELS = {
        0: {"name": "无风", "speed_range": (0.0, 0.2)},
        1: {"name": "软风", "speed_range": (0.3, 1.5)},
        2: {"name": "轻风", "speed_range": (1.6, 3.3)},
        3: {"name": "微风", "speed_range": (3.4, 5.4)},
        4: {"name": "和风", "speed_range": (5.5, 7.9)},
        5: {"name": "清风", "speed_range": (8.0, 10.7)},
        6: {"name": "强风", "speed_range": (10.8, 13.8)},
        7: {"name": "疾风", "speed_range": (13.9, 17.1)},
        8: {"name": "大风", "speed_range": (17.2, 20.7)},
    }
    
    AQI_CATEGORIES = {
        "good": {"range": (0, 50), "name": "优"},
        "moderate": {"range": (51, 100), "name": "良"},
        "light_pollution": {"range": (101, 150), "name": "轻度污染"},
        "moderate_pollution": {"range": (151, 200), "name": "中度污染"},
        "heavy_pollution": {"range": (201, 300), "name": "重度污染"},
        "severe_pollution": {"range": (301, 500), "name": "严重污染"},
    }
    
    def __init__(self, seed: int = None):
        if seed is not None:
            random.seed(seed)
        
        self.current_day = 0
        self.current_hour = 0
        
        april_config = SEASON_CONFIG.get("changchun_april", {})
        self.high_wind_chance = april_config.get("high_wind_chance", 0.4)
        self.dust_storm_chance = april_config.get("dust_storm_chance", 0.2)
        self.cold_snap_chance = april_config.get("cold_snap_chance", 0.15)
        
        self.base_wind = april_config.get("base_wind_speed", 5.0)
        self.base_temp = april_config.get("base_temperature", 8.0)
        self.base_humidity = april_config.get("base_humidity", 45.0)
        
        self.history: List[Dict[str, Any]] = []
    
    def _wind_level_to_speed(self, level: int) -> float:
        if level in self.WIND_LEVELS:
            speed_range = self.WIND_LEVELS[level]["speed_range"]
            return random.uniform(speed_range[0], speed_range[1])
        return 0.0
    
    def _speed_to_wind_level(self, speed: float) -> int:
        for level, info in self.WIND_LEVELS.items():
            if info["speed_range"][0] <= speed <= info["speed_range"][1]:
                return level
        return 8 if speed > 20.7 else 0
    
    def generate_hourly_weather(self) -> Dict[str, Any]:
        hour_factor = 1.0
        if 6 <= self.current_hour < 18:
            hour_factor = 1.3
        elif 18 <= self.current_hour < 22:
            hour_factor = 1.1
        else:
            hour_factor = 0.7
        
        is_high_wind_event = random.random() < self.high_wind_chance * 0.1
        is_dust_storm_event = random.random() < self.dust_storm_chance * 0.08
        is_cold_snap_event = random.random() < self.cold_snap_chance * 0.05
        
        if is_high_wind_event:
            wind_level = random.randint(5, 7)
        else:
            wind_variation = random.gauss(0, 1.5)
            base_level = self._speed_to_wind_level(self.base_wind)
            wind_level = max(0, min(7, int(round(base_level + wind_variation * hour_factor))))
        
        wind_speed = self._wind_level_to_speed(wind_level)
        
        if is_dust_storm_event:
            aqi = random.randint(180, 350)
            if wind_level >= 5:
                aqi += random.randint(50, 100)
        else:
            base_aqi = self.BASE_AQI + random.gauss(0, 20)
            if wind_level >= 5:
                base_aqi += random.uniform(30, 60)
            aqi = max(0, int(round(base_aqi)))
        
        if is_cold_snap_event:
            temp = self.base_temp - random.uniform(8, 15)
        else:
            temp_variation = random.gauss(0, 3)
            hour_temp_factor = 1.0
            if 10 <= self.current_hour < 16:
                hour_temp_factor = 1.5
            elif 2 <= self.current_hour < 6:
                hour_temp_factor = -0.5
            temp = self.base_temp + temp_variation + hour_temp_factor
        
        humidity = self.base_humidity + random.gauss(0, 10)
        if wind_level >= 5:
            humidity -= random.uniform(10, 20)
        humidity = max(20, min(90, humidity))
        
        weather = {
            "day": self.current_day,
            "hour": self.current_hour,
            "timestamp": datetime.now().isoformat(),
            "wind_level": wind_level,
            "wind_speed": round(wind_speed, 1),
            "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
            "aqi": aqi,
            "pm25": round(aqi * random.uniform(0.8, 1.2), 1),
            "pm10": round(aqi * random.uniform(1.2, 1.8), 1),
            "temperature": round(temp, 1),
            "humidity": round(humidity, 1),
            "events": {
                "high_wind": is_high_wind_event or wind_level >= 5,
                "dust_storm": is_dust_storm_event or aqi >= 150,
                "cold_snap": is_cold_snap_event,
            },
            "severity_score": self._calculate_severity(wind_level, aqi),
        }
        
        self.history.append(weather)
        if len(self.history) > 1000:
            self.history = self.history[-1000:]
        
        return weather
    
    def _calculate_severity(self, wind_level: int, aqi: int) -> float:
        wind_score = min(1.0, wind_level / 8.0)
        aqi_score = min(1.0, aqi / 300.0)
        
        wind_weight = 0.5
        aqi_weight = 0.5
        
        if wind_level >= 5:
            wind_weight = 0.6
        if aqi >= 150:
            aqi_weight = 0.6
        
        total_weight = wind_weight + aqi_weight
        severity = (wind_score * wind_weight + aqi_score * aqi_weight) / total_weight
        
        if wind_level >= 5 and aqi >= 150:
            severity *= 1.3
        
        return min(1.0, severity)
    
    def advance_time(self, hours: int = 1) -> List[Dict[str, Any]]:
        weathers = []
        for _ in range(hours):
            self.current_hour += 1
            if self.current_hour >= 24:
                self.current_hour = 0
                self.current_day += 1
            weathers.append(self.generate_hourly_weather())
        return weathers
    
    def generate_episode_data(
        self, 
        start_day: int = 0, 
        days: int = 30
    ) -> List[Dict[str, Any]]:
        self.current_day = start_day
        self.current_hour = 0
        
        episode_data = []
        total_hours = days * 24
        
        for _ in range(total_hours):
            episode_data.append(self.generate_hourly_weather())
            self.current_hour += 1
            if self.current_hour >= 24:
                self.current_hour = 0
                self.current_day += 1
        
        return episode_data
    
    def get_statistics(self) -> Dict[str, Any]:
        if not self.history:
            return {"message": "No data available"}
        
        wind_levels = [w["wind_level"] for w in self.history]
        aqis = [w["aqi"] for w in self.history]
        temps = [w["temperature"] for w in self.history]
        
        high_wind_count = sum(1 for w in self.history if w["events"]["high_wind"])
        dust_storm_count = sum(1 for w in self.history if w["events"]["dust_storm"])
        cold_snap_count = sum(1 for w in self.history if w["events"]["cold_snap"])
        
        return {
            "total_records": len(self.history),
            "time_range": {
                "start_day": self.history[0]["day"],
                "start_hour": self.history[0]["hour"],
                "end_day": self.history[-1]["day"],
                "end_hour": self.history[-1]["hour"],
            },
            "wind_statistics": {
                "mean_level": round(sum(wind_levels) / len(wind_levels), 2),
                "max_level": max(wind_levels),
                "min_level": min(wind_levels),
                "high_wind_count": high_wind_count,
                "high_wind_ratio": round(high_wind_count / len(self.history), 3),
            },
            "aqi_statistics": {
                "mean": round(sum(aqis) / len(aqis), 1),
                "max": max(aqis),
                "min": min(aqis),
                "dust_storm_count": dust_storm_count,
                "dust_storm_ratio": round(dust_storm_count / len(self.history), 3),
            },
            "temperature_statistics": {
                "mean": round(sum(temps) / len(temps), 1),
                "max": max(temps),
                "min": min(temps),
                "cold_snap_count": cold_snap_count,
            },
            "changchun_april_profile": {
                "high_wind_probability": self.high_wind_chance,
                "dust_storm_probability": self.dust_storm_chance,
                "cold_snap_probability": self.cold_snap_chance,
                "base_wind_speed": self.base_wind,
                "base_temperature": self.base_temp,
            },
        }
