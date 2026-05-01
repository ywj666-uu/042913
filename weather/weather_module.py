import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import WEATHER_CONFIG, SEASON_CONFIG, ENVIRONMENT_RULES


class WeatherModule:
    def __init__(self, use_mock: bool = None):
        self.use_mock = use_mock if use_mock is not None else WEATHER_CONFIG.get("use_mock", True)
        self.api_key = WEATHER_CONFIG.get("api_key", "")
        self.city = WEATHER_CONFIG.get("city", "Changchun")
        self.city_name_cn = WEATHER_CONFIG.get("city_name_cn", "长春")
        self.latitude = WEATHER_CONFIG.get("latitude", 43.88)
        self.longitude = WEATHER_CONFIG.get("longitude", 125.35)
        
        self._current_data = None
        self._last_update = None
        self._historical_data = []
        self._environment_alerts = []
        
        if not self.use_mock and not self.api_key:
            print("警告: 未配置天气API密钥，将使用模拟模式")
            self.use_mock = True
        
        self._initialize_mock_data()

    def _initialize_mock_data(self):
        now = datetime.now()
        month = now.month
        
        changchun_april = SEASON_CONFIG.get("changchun_april", {})
        if month == 4:
            self._base_temperature = changchun_april.get("base_temperature", 8.0)
            self._base_humidity = changchun_april.get("base_humidity", 45.0)
            self._base_wind_speed = changchun_april.get("base_wind_speed", 5.0)
            self._high_wind_chance = changchun_april.get("high_wind_chance", 0.4)
            self._dust_storm_chance = changchun_april.get("dust_storm_chance", 0.2)
            self._cold_snap_chance = changchun_april.get("cold_snap_chance", 0.15)
        else:
            self._base_temperature = 18.0
            self._base_humidity = 50.0
            self._base_wind_speed = 3.0
            self._high_wind_chance = 0.2
            self._dust_storm_chance = 0.1
            self._cold_snap_chance = 0.05
        
        self._is_cold_snap = False
        self._is_dust_storm = False
        self._is_high_wind = False
        
        if random.random() < self._cold_snap_chance:
            self._is_cold_snap = True
            self._base_temperature -= random.uniform(5, 12)
        
        if random.random() < self._high_wind_chance:
            self._is_high_wind = True
            self._base_wind_speed += random.uniform(3, 8)
        
        if random.random() < self._dust_storm_chance:
            self._is_dust_storm = True
            self._is_high_wind = True
        
        for i in range(24):
            time_point = now - timedelta(hours=24 - i)
            hour = time_point.hour
            
            temp_variation = 6 * (1 - abs(hour - 14) / 12)
            humidity_variation = 15 * (abs(hour - 14) / 12)
            wind_variation = 3 * (1 - abs(hour - 14) / 12)
            
            temp = self._base_temperature + temp_variation + random.uniform(-2, 2)
            humidity = max(20, min(90, self._base_humidity + humidity_variation + random.uniform(-5, 5)))
            wind_speed = max(0, self._base_wind_speed + wind_variation + random.uniform(-1, 2))
            
            aqi = self._generate_aqi(hour, self._is_dust_storm)
            
            self._historical_data.append({
                "timestamp": time_point.isoformat(),
                "temperature": round(temp, 1),
                "humidity": round(humidity, 1),
                "wind_speed": round(wind_speed, 1),
                "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
                "precipitation": round(random.uniform(0, 5) if random.random() < 0.1 else 0, 2),
                "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
                "cloud_cover": round(random.uniform(0, 100), 1),
                "pressure": round(random.uniform(1000, 1030), 1),
                "air_quality_index": aqi,
                "air_quality_level": self._get_air_quality_level(aqi),
            })

    def _generate_aqi(self, hour: int, is_dust_storm: bool = False) -> int:
        if is_dust_storm:
            return random.randint(150, 300)
        
        if 7 <= hour <= 9 or 17 <= hour <= 19:
            return random.randint(80, 150)
        
        if 22 <= hour <= 5:
            return random.randint(40, 100)
        
        return random.randint(30, 120)

    def _calculate_sunlight_intensity(self, hour: int) -> float:
        if hour < 5 or hour > 19:
            return 0.0
        elif 5 <= hour < 8:
            return (hour - 5) * 30
        elif 8 <= hour < 16:
            return 90 + random.uniform(-15, 10)
        else:
            return max(0, (19 - hour) * 30)

    def _get_air_quality_level(self, aqi: int) -> str:
        if aqi <= 50:
            return "优"
        elif aqi <= 100:
            return "良"
        elif aqi <= 150:
            return "轻度污染"
        elif aqi <= 200:
            return "中度污染"
        elif aqi <= 300:
            return "重度污染"
        else:
            return "严重污染"

    def _get_wind_level(self, wind_speed: float) -> Tuple[int, str]:
        if wind_speed < 0.3:
            return (0, "无风")
        elif wind_speed < 1.6:
            return (1, "软风")
        elif wind_speed < 3.4:
            return (2, "轻风")
        elif wind_speed < 5.5:
            return (3, "微风")
        elif wind_speed < 8.0:
            return (4, "和风")
        elif wind_speed < 10.8:
            return (5, "清风")
        elif wind_speed < 13.9:
            return (6, "强风")
        elif wind_speed < 17.2:
            return (7, "劲风")
        elif wind_speed < 20.8:
            return (8, "大风")
        elif wind_speed < 24.5:
            return (9, "烈风")
        elif wind_speed < 28.5:
            return (10, "狂风")
        elif wind_speed < 32.7:
            return (11, "暴风")
        else:
            return (12, "飓风")

    def check_environment_alerts(
        self,
        wind_speed: float,
        aqi: int,
        temperature: float,
        previous_temperature: float = None
    ) -> Dict[str, Any]:
        alerts = []
        warnings = []
        
        high_wind_rule = ENVIRONMENT_RULES.get("high_wind", {})
        wind_threshold = high_wind_rule.get("wind_speed_threshold", 8.0)
        wind_level, wind_level_name = self._get_wind_level(wind_speed)
        
        if wind_speed >= wind_threshold or wind_level >= 5:
            alerts.append({
                "type": "high_wind",
                "severity": "warning" if wind_level < 7 else "high",
                "message": f"当前风速较大（{wind_speed} m/s，{wind_level_name}），建议减少户外活动。",
                "wind_speed": wind_speed,
                "wind_level": wind_level,
                "wind_level_name": wind_level_name,
                "reduce_outdoor": True,
                "alternative_recommendations": ["public_transport", "indoor_activities"],
            })
        
        aqi_rule = ENVIRONMENT_RULES.get("poor_air_quality", {})
        aqi_threshold = aqi_rule.get("aqi_threshold", 100)
        
        if aqi > aqi_threshold:
            aqi_level = self._get_air_quality_level(aqi)
            severity = "warning" if aqi <= 150 else "high" if aqi <= 200 else "critical"
            
            alerts.append({
                "type": "poor_air_quality",
                "severity": severity,
                "message": f"当前空气质量不佳（AQI: {aqi}，{aqi_level}），建议减少户外活动。",
                "aqi": aqi,
                "aqi_level": aqi_level,
                "reduce_outdoor": True,
                "alternative_recommendations": ["public_transport", "indoor_activities"],
            })
        
        cold_snap_rule = ENVIRONMENT_RULES.get("cold_snap", {})
        low_temp_threshold = cold_snap_rule.get("low_temp_threshold", 0)
        
        if temperature < low_temp_threshold:
            alerts.append({
                "type": "low_temperature",
                "severity": "warning",
                "message": f"当前气温较低（{temperature}°C），请注意保暖，减少户外骑行。",
                "temperature": temperature,
                "reduce_outdoor": True,
                "alternative_recommendations": ["public_transport", "indoor_activities"],
            })
        
        if self._is_dust_storm:
            alerts.append({
                "type": "dust_storm",
                "severity": "high",
                "message": "当前为沙尘天气，建议避免户外活动，关闭门窗。",
                "reduce_outdoor": True,
                "alternative_recommendations": ["indoor_activities"],
            })
        
        if self._is_cold_snap:
            warnings.append({
                "type": "cold_snap_warning",
                "message": "近期有倒春寒天气，气温波动较大，请注意保暖。",
            })
        
        return {
            "has_alerts": len(alerts) > 0,
            "has_warnings": len(warnings) > 0,
            "alerts": alerts,
            "warnings": warnings,
            "reduce_outdoor_activities": any(a.get("reduce_outdoor", False) for a in alerts),
            "alternative_recommendations": list(set(
                rec for a in alerts 
                for rec in a.get("alternative_recommendations", [])
            )),
        }

    def get_current_weather(self) -> Dict[str, Any]:
        if self.use_mock:
            return self._get_mock_weather()
        
        return self._get_api_weather()

    def _get_mock_weather(self) -> Dict[str, Any]:
        now = datetime.now()
        hour = now.hour
        month = now.month
        
        if self._current_data and self._last_update:
            time_since_update = (now - self._last_update).total_seconds()
            if time_since_update < 300:
                return self._current_data
        
        is_changchun_april = (month == 4)
        
        temp_variation = 6 * (1 - abs(hour - 14) / 12)
        humidity_variation = 15 * (abs(hour - 14) / 12)
        wind_variation = 2 * (1 - abs(hour - 14) / 12)
        
        temperature = self._base_temperature + temp_variation + random.uniform(-1.5, 1.5)
        humidity = max(20, min(90, self._base_humidity + humidity_variation + random.uniform(-3, 3)))
        wind_speed = max(0, self._base_wind_speed + wind_variation + random.uniform(-0.5, 1.5))
        
        wind_level, wind_level_name = self._get_wind_level(wind_speed)
        
        is_rush_hour = (7 <= hour <= 9) or (17 <= hour <= 19)
        aqi = self._generate_aqi(hour, self._is_dust_storm)
        aqi_level = self._get_air_quality_level(aqi)
        
        weather_conditions = []
        
        if self._is_dust_storm:
            weather_conditions = [{"condition": "浮尘", "icon": "🌫️", "cloud_cover": random.uniform(60, 100)}]
        elif self._is_cold_snap and temperature < 5:
            weather_conditions = [{"condition": "晴冷", "icon": "🌤️", "cloud_cover": random.uniform(10, 30)}]
        else:
            weather_conditions = [
                {"condition": "晴朗", "icon": "☀️", "cloud_cover": random.uniform(0, 20)},
                {"condition": "多云", "icon": "⛅", "cloud_cover": random.uniform(20, 70)},
                {"condition": "阴天", "icon": "☁️", "cloud_cover": random.uniform(70, 100)},
            ]
        
        if random.random() < 0.1:
            weather_condition = {"condition": "小雨", "icon": "🌧️", "cloud_cover": random.uniform(80, 100)}
            precipitation = round(random.uniform(1, 8), 2)
        elif random.random() < 0.2:
            weather_condition = weather_conditions[2]
            precipitation = 0
        elif random.random() < 0.5:
            weather_condition = weather_conditions[1]
            precipitation = 0
        else:
            weather_condition = weather_conditions[0]
            precipitation = 0
        
        previous_temp = self._base_temperature + random.uniform(-2, 2)
        environment_alerts = self.check_environment_alerts(
            wind_speed=wind_speed,
            aqi=aqi,
            temperature=temperature,
            previous_temperature=previous_temp
        )
        
        self._current_data = {
            "timestamp": now.isoformat(),
            "city": self.city,
            "city_name_cn": self.city_name_cn,
            "latitude": self.latitude,
            "longitude": self.longitude,
            
            "temperature": round(temperature, 1),
            "temperature_feels_like": round(temperature + random.uniform(-3, 2) - (wind_speed * 0.5), 1),
            "humidity": round(humidity, 1),
            
            "wind_speed": round(wind_speed, 1),
            "wind_level": wind_level,
            "wind_level_name": wind_level_name,
            "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
            
            "precipitation": precipitation,
            "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
            "cloud_cover": round(weather_condition["cloud_cover"], 1),
            "pressure": round(random.uniform(1000, 1030), 1),
            
            "condition": weather_condition["condition"],
            "icon": weather_condition["icon"],
            
            "air_quality_index": aqi,
            "air_quality_level": aqi_level,
            
            "is_changchun_april": is_changchun_april,
            "is_cold_snap": self._is_cold_snap,
            "is_dust_storm": self._is_dust_storm,
            "is_high_wind": wind_speed >= 8.0,
            
            "environment_alerts": environment_alerts,
        }
        
        self._last_update = now
        return self._current_data

    def _get_api_weather(self) -> Dict[str, Any]:
        try:
            import requests
            
            weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={self.latitude}&lon={self.longitude}&appid={self.api_key}&units=metric"
            weather_response = requests.get(weather_url, timeout=10)
            weather_data = weather_response.json()
            
            aqi_url = f"https://api.openweathermap.org/data/2.5/air_pollution?lat={self.latitude}&lon={self.longitude}&appid={self.api_key}"
            aqi_response = requests.get(aqi_url, timeout=10)
            aqi_data = aqi_response.json()
            
            if weather_response.status_code == 200 and aqi_response.status_code == 200:
                now = datetime.now()
                hour = now.hour
                month = now.month
                
                wind_speed = weather_data["wind"]["speed"]
                wind_level, wind_level_name = self._get_wind_level(wind_speed)
                
                aqi = aqi_data["list"][0]["main"]["aqi"] * 50
                aqi_level = self._get_air_quality_level(aqi)
                
                temperature = weather_data["main"]["temp"]
                environment_alerts = self.check_environment_alerts(
                    wind_speed=wind_speed,
                    aqi=aqi,
                    temperature=temperature
                )
                
                weather_data_result = {
                    "timestamp": now.isoformat(),
                    "city": self.city,
                    "city_name_cn": self.city_name_cn,
                    "latitude": self.latitude,
                    "longitude": self.longitude,
                    
                    "temperature": round(temperature, 1),
                    "temperature_feels_like": round(weather_data["main"]["feels_like"], 1),
                    "humidity": round(weather_data["main"]["humidity"], 1),
                    
                    "wind_speed": round(wind_speed, 1),
                    "wind_level": wind_level,
                    "wind_level_name": wind_level_name,
                    "wind_direction": self._deg_to_direction(weather_data["wind"].get("deg", 0)),
                    
                    "precipitation": round(weather_data.get("rain", {}).get("1h", 0), 2),
                    "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
                    "cloud_cover": round(weather_data["clouds"]["all"], 1),
                    "pressure": round(weather_data["main"]["pressure"], 1),
                    
                    "condition": weather_data["weather"][0]["description"],
                    "icon": self._get_weather_icon(weather_data["weather"][0]["icon"]),
                    
                    "air_quality_index": aqi,
                    "air_quality_level": aqi_level,
                    
                    "is_changchun_april": (month == 4),
                    "is_cold_snap": False,
                    "is_dust_storm": aqi > 150,
                    "is_high_wind": wind_speed >= 8.0,
                    
                    "environment_alerts": environment_alerts,
                }
                
                self._current_data = weather_data_result
                self._last_update = now
                return weather_data_result
            else:
                print(f"天气API请求失败")
                return self._get_mock_weather()
                
        except Exception as e:
            print(f"天气API调用出错: {e}")
            return self._get_mock_weather()

    def _deg_to_direction(self, degrees: float) -> str:
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        index = round(degrees / 45) % 8
        return directions[index]

    def _get_weather_icon(self, icon_code: str) -> str:
        icon_map = {
            "01d": "☀️", "01n": "🌙",
            "02d": "⛅", "02n": "☁️",
            "03d": "☁️", "03n": "☁️",
            "04d": "☁️", "04n": "☁️",
            "09d": "🌧️", "09n": "🌧️",
            "10d": "🌦️", "10n": "🌧️",
            "11d": "⛈️", "11n": "⛈️",
            "13d": "❄️", "13n": "❄️",
            "50d": "🌫️", "50n": "🌫️",
        }
        return icon_map.get(icon_code, "☀️")

    def get_historical_weather(self, hours: int = 24) -> list:
        if self.use_mock:
            return self._historical_data[-hours:] if hours <= len(self._historical_data) else self._historical_data
        
        return self._historical_data

    def get_weather_impact_factors(self) -> Dict[str, float]:
        weather = self.get_current_weather()
        
        temp = weather["temperature"]
        temp_factor = 1.0
        
        if temp < -10:
            temp_factor = 0.4
        elif temp < 0:
            temp_factor = 0.5
        elif temp < 5:
            temp_factor = 0.6
        elif temp < 15:
            temp_factor = 0.85
        elif temp < 25:
            temp_factor = 1.0
        elif temp < 30:
            temp_factor = 0.95
        elif temp < 35:
            temp_factor = 0.85
        else:
            temp_factor = 0.7
        
        humidity = weather["humidity"]
        humidity_factor = 1.0
        if humidity < 20:
            humidity_factor = 0.6
        elif humidity < 30:
            humidity_factor = 0.75
        elif humidity < 50:
            humidity_factor = 0.9
        elif humidity < 70:
            humidity_factor = 1.0
        elif humidity < 85:
            humidity_factor = 0.9
        else:
            humidity_factor = 0.75
        
        sunlight = weather["sunlight_intensity"]
        sunlight_factor = min(1.0, sunlight / 90)
        
        cloud_cover = weather["cloud_cover"]
        cloud_factor = 1.0 - (cloud_cover / 200)
        
        precipitation = weather["precipitation"]
        precipitation_factor = 1.0
        if precipitation > 0:
            if precipitation > 5:
                precipitation_factor = 0.6
            else:
                precipitation_factor = 0.8
        
        wind_speed = weather["wind_speed"]
        wind_factor = 1.0
        if wind_speed > 10:
            wind_factor = 0.7
        elif wind_speed > 8:
            wind_factor = 0.85
        elif wind_speed > 5:
            wind_factor = 0.95
        
        aqi = weather["air_quality_index"]
        aqi_factor = 1.0
        if aqi > 200:
            aqi_factor = 0.7
        elif aqi > 150:
            aqi_factor = 0.8
        elif aqi > 100:
            aqi_factor = 0.9
        
        absorption_factor = temp_factor * humidity_factor * sunlight_factor * cloud_factor * precipitation_factor * wind_factor * aqi_factor
        
        return {
            "temperature_factor": round(temp_factor, 3),
            "humidity_factor": round(humidity_factor, 3),
            "sunlight_factor": round(sunlight_factor, 3),
            "cloud_factor": round(cloud_factor, 3),
            "precipitation_factor": round(precipitation_factor, 3),
            "wind_factor": round(wind_factor, 3),
            "aqi_factor": round(aqi_factor, 3),
            "combined_absorption_factor": round(absorption_factor, 3),
        }

    def get_changchun_april_specific_info(self) -> Dict[str, Any]:
        now = datetime.now()
        month = now.month
        
        if month != 4:
            return {
                "is_april": False,
                "message": "当前不是4月，长春4月特定信息不适用。"
            }
        
        weather = self.get_current_weather()
        alerts = weather.get("environment_alerts", {})
        
        return {
            "is_april": True,
            "city": "长春",
            "seasonal_characteristics": {
                "description": "长春4月正值春季，气温波动大，多风，可能有倒春寒和沙尘天气。",
                "typical_temperature_range": "0°C - 15°C",
                "common_weather_conditions": ["大风", "沙尘", "倒春寒", "晴冷"],
                "agricultural_activities": ["春耕", "播种", "植树"],
            },
            "current_conditions": {
                "temperature": weather.get("temperature"),
                "wind_speed": weather.get("wind_speed"),
                "wind_level_name": weather.get("wind_level_name"),
                "aqi": weather.get("air_quality_index"),
                "aqi_level": weather.get("air_quality_level"),
                "is_cold_snap": weather.get("is_cold_snap", False),
                "is_dust_storm": weather.get("is_dust_storm", False),
                "is_high_wind": weather.get("is_high_wind", False),
            },
            "alerts": alerts.get("alerts", []),
            "recommendations": {
                "outdoor_activities": "不建议" if alerts.get("reduce_outdoor_activities", False) else "建议",
                "transportation_preference": "公共交通/室内活动" if alerts.get("reduce_outdoor_activities", False) else "骑行/步行/公共交通",
                "special_notes": [
                    "注意保暖，气温波动大",
                    "大风天气注意高空坠物",
                    "沙尘天气关闭门窗",
                    "春耕季节注意防火",
                ]
            }
        }


if __name__ == "__main__":
    weather = WeatherModule(use_mock=True)
    
    print("测试增强版气象数据模块（长春4月特定）...")
    
    print("\n" + "=" * 60)
    print("1. 当前天气详情:")
    print("=" * 60)
    current = weather.get_current_weather()
    print(f"  城市: {current['city_name_cn']} ({current['city']})")
    print(f"  坐标: {current['latitude']}°N, {current['longitude']}°E")
    print(f"  时间: {current['timestamp']}")
    print(f"\n  温度: {current['temperature']}°C (体感: {current['temperature_feels_like']}°C)")
    print(f"  湿度: {current['humidity']}%")
    print(f"\n  风速: {current['wind_speed']} m/s")
    print(f"  风力等级: {current['wind_level']}级 ({current['wind_level_name']})")
    print(f"  风向: {current['wind_direction']}")
    print(f"\n  天气状况: {current['icon']} {current['condition']}")
    print(f"  降水: {current['precipitation']} mm/h")
    print(f"  日照强度: {current['sunlight_intensity']:.0f} W/m²")
    print(f"  云量: {current['cloud_cover']}%")
    print(f"\n  空气质量指数 (AQI): {current['air_quality_index']}")
    print(f"  空气质量等级: {current['air_quality_level']}")
    print(f"\n  长春4月特定状态:")
    print(f"    是4月: {current['is_changchun_april']}")
    print(f"    倒春寒: {current['is_cold_snap']}")
    print(f"    沙尘天气: {current['is_dust_storm']}")
    print(f"    大风: {current['is_high_wind']}")
    
    print("\n" + "=" * 60)
    print("2. 环境警报:")
    print("=" * 60)
    alerts = current.get("environment_alerts", {})
    print(f"  有警报: {alerts.get('has_alerts', False)}")
    print(f"  减少户外活动: {alerts.get('reduce_outdoor_activities', False)}")
    
    if alerts.get("alerts"):
        print(f"\n  详细警报:")
        for i, alert in enumerate(alerts["alerts"], 1):
            print(f"\n    警报 #{i}:")
            print(f"      类型: {alert['type']}")
            print(f"      严重程度: {alert['severity']}")
            print(f"      消息: {alert['message']}")
    
    print("\n" + "=" * 60)
    print("3. 天气影响因子:")
    print("=" * 60)
    factors = weather.get_weather_impact_factors()
    print(f"  温度因子: {factors['temperature_factor']}")
    print(f"  湿度因子: {factors['humidity_factor']}")
    print(f"  日照因子: {factors['sunlight_factor']}")
    print(f"  云量因子: {factors['cloud_factor']}")
    print(f"  降水因子: {factors['precipitation_factor']}")
    print(f"  风力因子: {factors['wind_factor']}")
    print(f"  空气质量因子: {factors['aqi_factor']}")
    print(f"  综合碳吸收因子: {factors['combined_absorption_factor']}")
    
    print("\n" + "=" * 60)
    print("4. 长春4月特定信息:")
    print("=" * 60)
    changchun_info = weather.get_changchun_april_specific_info()
    if changchun_info.get("is_april"):
        print(f"  季节特征: {changchun_info['seasonal_characteristics']['description']}")
        print(f"  典型温度范围: {changchun_info['seasonal_characteristics']['typical_temperature_range']}")
        print(f"  常见天气: {', '.join(changchun_info['seasonal_characteristics']['common_weather_conditions'])}")
        print(f"  农业活动: {', '.join(changchun_info['seasonal_characteristics']['agricultural_activities'])}")
        print(f"\n  户外活动建议: {changchun_info['recommendations']['outdoor_activities']}")
        print(f"  交通偏好: {changchun_info['recommendations']['transportation_preference']}")
        print(f"\n  特别提示:")
        for note in changchun_info['recommendations']['special_notes']:
            print(f"    - {note}")
    else:
        print(f"  {changchun_info['message']}")
    
    print("\n" + "=" * 60)
    print("5. 模拟不同天气场景测试:")
    print("=" * 60)
    
    print("\n  场景1: 大风天气 (风速 10 m/s):")
    wind_alerts = weather.check_environment_alerts(wind_speed=10.0, aqi=80, temperature=10.0)
    print(f"    有警报: {wind_alerts['has_alerts']}")
    print(f"    减少户外活动: {wind_alerts['reduce_outdoor_activities']}")
    if wind_alerts['alerts']:
        print(f"    警报: {wind_alerts['alerts'][0]['message']}")
    
    print("\n  场景2: 沙尘天气 (AQI 200):")
    aqi_alerts = weather.check_environment_alerts(wind_speed=5.0, aqi=200, temperature=12.0)
    print(f"    有警报: {aqi_alerts['has_alerts']}")
    print(f"    减少户外活动: {aqi_alerts['reduce_outdoor_activities']}")
    if aqi_alerts['alerts']:
        print(f"    警报: {aqi_alerts['alerts'][0]['message']}")
    
    print("\n  场景3: 低温天气 (温度 -5°C):")
    cold_alerts = weather.check_environment_alerts(wind_speed=3.0, aqi=60, temperature=-5.0)
    print(f"    有警报: {cold_alerts['has_alerts']}")
    print(f"    减少户外活动: {cold_alerts['reduce_outdoor_activities']}")
    if cold_alerts['alerts']:
        print(f"    警报: {cold_alerts['alerts'][0]['message']}")
    
    print("\n  场景4: 理想天气 (风速 2 m/s, AQI 50, 温度 15°C):")
    good_alerts = weather.check_environment_alerts(wind_speed=2.0, aqi=50, temperature=15.0)
    print(f"    有警报: {good_alerts['has_alerts']}")
    print(f"    减少户外活动: {good_alerts['reduce_outdoor_activities']}")
