import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import WEATHER_CONFIG


class WeatherModule:
    def __init__(self, use_mock: bool = None):
        self.use_mock = use_mock if use_mock is not None else WEATHER_CONFIG.get("use_mock", True)
        self.api_key = WEATHER_CONFIG.get("api_key", "")
        self.city = WEATHER_CONFIG.get("city", "Beijing")
        self._current_data = None
        self._last_update = None
        self._historical_data = []
        
        if not self.use_mock and not self.api_key:
            print("警告: 未配置天气API密钥，将使用模拟模式")
            self.use_mock = True
        
        self._initialize_mock_data()

    def _initialize_mock_data(self):
        self._base_temperature = 18.0
        self._base_humidity = 50.0
        self._base_wind_speed = 3.0
        
        now = datetime.now()
        for i in range(24):
            time_point = now - timedelta(hours=24 - i)
            hour = time_point.hour
            
            temp_variation = 8 * (1 - abs(hour - 14) / 12)
            humidity_variation = 20 * (abs(hour - 14) / 12)
            wind_variation = 2 * (1 - abs(hour - 14) / 12)
            
            temp = self._base_temperature + temp_variation + random.uniform(-2, 2)
            humidity = max(20, min(90, self._base_humidity + humidity_variation + random.uniform(-5, 5)))
            wind_speed = max(0, self._base_wind_speed + wind_variation + random.uniform(-1, 2))
            
            self._historical_data.append({
                "timestamp": time_point.isoformat(),
                "temperature": round(temp, 1),
                "humidity": round(humidity, 1),
                "wind_speed": round(wind_speed, 1),
                "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
                "precipitation": round(random.uniform(0, 5) if random.random() < 0.3 else 0, 2),
                "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
                "cloud_cover": round(random.uniform(0, 100), 1),
                "pressure": round(random.uniform(1000, 1030), 1),
            })

    def _calculate_sunlight_intensity(self, hour: int) -> float:
        if hour < 6 or hour > 18:
            return 0.0
        elif 6 <= hour < 9:
            return (hour - 6) * 30
        elif 9 <= hour < 15:
            return 90 + random.uniform(-10, 10)
        else:
            return (18 - hour) * 30

    def get_current_weather(self) -> Dict[str, Any]:
        if self.use_mock:
            return self._get_mock_weather()
        
        return self._get_api_weather()

    def _get_mock_weather(self) -> Dict[str, Any]:
        now = datetime.now()
        hour = now.hour
        
        if self._current_data and self._last_update:
            time_since_update = (now - self._last_update).total_seconds()
            if time_since_update < 300:
                return self._current_data
        
        temp_variation = 8 * (1 - abs(hour - 14) / 12)
        humidity_variation = 20 * (abs(hour - 14) / 12)
        wind_variation = 2 * (1 - abs(hour - 14) / 12)
        
        temperature = self._base_temperature + temp_variation + random.uniform(-1.5, 1.5)
        humidity = max(20, min(90, self._base_humidity + humidity_variation + random.uniform(-3, 3)))
        wind_speed = max(0, self._base_wind_speed + wind_variation + random.uniform(-0.5, 1))
        
        weather_conditions = [
            {"condition": "晴朗", "icon": "☀️", "cloud_cover": random.uniform(0, 20)},
            {"condition": "多云", "icon": "⛅", "cloud_cover": random.uniform(20, 70)},
            {"condition": "阴天", "icon": "☁️", "cloud_cover": random.uniform(70, 100)},
        ]
        
        if random.random() < 0.15:
            weather_condition = {"condition": "小雨", "icon": "🌧️", "cloud_cover": random.uniform(80, 100)}
            precipitation = round(random.uniform(1, 10), 2)
        elif random.random() < 0.25:
            weather_condition = weather_conditions[2]
            precipitation = 0
        elif random.random() < 0.5:
            weather_condition = weather_conditions[1]
            precipitation = 0
        else:
            weather_condition = weather_conditions[0]
            precipitation = 0
        
        self._current_data = {
            "timestamp": now.isoformat(),
            "city": self.city,
            "temperature": round(temperature, 1),
            "temperature_feels_like": round(temperature + random.uniform(-2, 2), 1),
            "humidity": round(humidity, 1),
            "wind_speed": round(wind_speed, 1),
            "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
            "precipitation": precipitation,
            "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
            "cloud_cover": round(weather_condition["cloud_cover"], 1),
            "pressure": round(random.uniform(1000, 1030), 1),
            "condition": weather_condition["condition"],
            "icon": weather_condition["icon"],
            "air_quality_index": random.randint(30, 120),
            "air_quality_level": self._get_air_quality_level,
        }
        
        self._last_update = now
        return self._current_data

    def _get_api_weather(self) -> Dict[str, Any]:
        try:
            import requests
            
            url = f"https://api.openweathermap.org/data/2.5/weather?q={self.city}&appid={self.api_key}&units=metric"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if response.status_code == 200:
                now = datetime.now()
                hour = now.hour
                
                weather_data = {
                    "timestamp": now.isoformat(),
                    "city": self.city,
                    "temperature": round(data["main"]["temp"], 1),
                    "temperature_feels_like": round(data["main"]["feels_like"], 1),
                    "humidity": round(data["main"]["humidity"], 1),
                    "wind_speed": round(data["wind"]["speed"], 1),
                    "wind_direction": self._deg_to_direction(data["wind"].get("deg", 0)),
                    "precipitation": round(data.get("rain", {}).get("1h", 0), 2),
                    "sunlight_intensity": round(self._calculate_sunlight_intensity(hour), 2),
                    "cloud_cover": round(data["clouds"]["all"], 1),
                    "pressure": round(data["main"]["pressure"], 1),
                    "condition": data["weather"][0]["description"],
                    "icon": self._get_weather_icon(data["weather"][0]["icon"]),
                    "air_quality_index": random.randint(30, 120),
                    "air_quality_level": self._get_air_quality_level,
                }
                
                self._current_data = weather_data
                self._last_update = now
                return weather_data
            else:
                print(f"天气API请求失败: {data.get('message', 'Unknown error')}")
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

    def get_historical_weather(self, hours: int = 24) -> list:
        if self.use_mock:
            return self._historical_data[-hours:] if hours <= len(self._historical_data) else self._historical_data
        
        return self._historical_data

    def get_weather_impact_factors(self) -> Dict[str, float]:
        weather = self.get_current_weather()
        
        temp = weather["temperature"]
        temp_factor = 1.0
        if temp < 5:
            temp_factor = 0.6
        elif temp < 15:
            temp_factor = 0.85
        elif temp < 25:
            temp_factor = 1.0
        elif temp < 35:
            temp_factor = 0.9
        else:
            temp_factor = 0.7
        
        humidity = weather["humidity"]
        humidity_factor = 1.0
        if humidity < 30:
            humidity_factor = 0.7
        elif humidity < 50:
            humidity_factor = 0.9
        elif humidity < 70:
            humidity_factor = 1.0
        else:
            humidity_factor = 0.85
        
        sunlight = weather["sunlight_intensity"]
        sunlight_factor = min(1.0, sunlight / 90)
        
        cloud_cover = weather["cloud_cover"]
        cloud_factor = 1.0 - (cloud_cover / 200)
        
        precipitation = weather["precipitation"]
        precipitation_factor = 1.0
        if precipitation > 0:
            precipitation_factor = 0.8
        
        absorption_factor = temp_factor * humidity_factor * sunlight_factor * cloud_factor * precipitation_factor
        
        return {
            "temperature_factor": round(temp_factor, 3),
            "humidity_factor": round(humidity_factor, 3),
            "sunlight_factor": round(sunlight_factor, 3),
            "cloud_factor": round(cloud_factor, 3),
            "precipitation_factor": round(precipitation_factor, 3),
            "combined_absorption_factor": round(absorption_factor, 3),
        }


if __name__ == "__main__":
    weather = WeatherModule(use_mock=True)
    
    print("测试气象数据模块...")
    
    print("\n当前天气:")
    current = weather.get_current_weather()
    print(f"  城市: {current['city']}")
    print(f"  时间: {current['timestamp']}")
    print(f"  天气状况: {current['icon']} {current['condition']}")
    print(f"  温度: {current['temperature']}°C (体感: {current['temperature_feels_like']}°C)")
    print(f"  湿度: {current['humidity']}%")
    print(f"  风速: {current['wind_speed']} m/s, 方向: {current['wind_direction']}")
    print(f"  降水: {current['precipitation']} mm/h")
    print(f"  日照强度: {current['sunlight_intensity']} W/m²")
    print(f"  云量: {current['cloud_cover']}%")
    print(f"  气压: {current['pressure']} hPa")
    print(f"  空气质量指数: {current['air_quality_index']}")
    
    print("\n天气影响因子:")
    factors = weather.get_weather_impact_factors()
    print(f"  温度因子: {factors['temperature_factor']}")
    print(f"  湿度因子: {factors['humidity_factor']}")
    print(f"  日照因子: {factors['sunlight_factor']}")
    print(f"  云量因子: {factors['cloud_factor']}")
    print(f"  降水因子: {factors['precipitation_factor']}")
    print(f"  综合碳吸收因子: {factors['combined_absorption_factor']}")
    
    print("\n最近12小时历史数据:")
    historical = weather.get_historical_weather(hours=12)
    for i, data in enumerate(historical):
        time_str = data['timestamp'].split('T')[1][:5]
        print(f"  {time_str}: {data['temperature']}°C, 湿度: {data['humidity']}%, 日照: {data['sunlight_intensity']:.0f} W/m²")
