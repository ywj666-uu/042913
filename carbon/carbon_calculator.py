from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CARBON_CONFIG


class CarbonCalculator:
    def __init__(self):
        self.config = CARBON_CONFIG
        self._historical_data = []
        self._initialize_historical_data()

    def _initialize_historical_data(self):
        now = datetime.now()
        for i in range(24):
            time_point = now - timedelta(hours=24 - i)
            hour = time_point.hour
            
            import random
            base_absorption = 10 + random.uniform(-3, 3)
            base_emission = 8 + random.uniform(-2, 4)
            
            absorption_factor = 1.0
            if hour < 6 or hour > 20:
                absorption_factor = 0.3
            elif hour < 8 or hour > 18:
                absorption_factor = 0.6
            
            emission_factor = 1.0
            if hour >= 7 and hour <= 9:
                emission_factor = 1.5
            elif hour >= 11 and hour <= 13:
                emission_factor = 1.2
            elif hour >= 17 and hour <= 19:
                emission_factor = 1.6
            
            absorption = base_absorption * absorption_factor
            emission = base_emission * emission_factor
            
            self._historical_data.append({
                "timestamp": time_point.isoformat(),
                "hour": hour,
                "carbon_absorption_kg": round(absorption, 3),
                "carbon_emission_kg": round(emission, 3),
                "net_carbon_kg": round(absorption - emission, 3),
                "source": "historical"
            })

    def calculate_carbon_absorption(
        self, 
        tree_count: int, 
        grass_area_sqm: float, 
        weather_factors: Dict[str, float] = None
    ) -> Dict[str, Any]:
        weather_factors = weather_factors or {"combined_absorption_factor": 1.0}
        
        combined_factor = weather_factors.get("combined_absorption_factor", 1.0)
        
        tree_absorption_per_hour = (self.config["tree_co2_absorption_per_day"] / 24) * tree_count
        tree_absorption = tree_absorption_per_hour * combined_factor
        
        grass_absorption_per_hour = (self.config["grass_co2_absorption_per_sqm"] / 24) * grass_area_sqm
        grass_absorption = grass_absorption_per_hour * combined_factor
        
        total_absorption = tree_absorption + grass_absorption
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_absorption_kg": round(total_absorption, 3),
            "tree_absorption_kg": round(tree_absorption, 3),
            "grass_absorption_kg": round(grass_absorption, 3),
            "weather_factor": combined_factor,
            "details": {
                "tree_count": tree_count,
                "tree_absorption_per_hour_kg": round(tree_absorption_per_hour, 4),
                "grass_area_sqm": grass_area_sqm,
                "grass_absorption_per_hour_kg": round(grass_absorption_per_hour, 4),
                "weather_impact": weather_factors
            }
        }

    def calculate_carbon_emission(
        self,
        car_count: int,
        person_count: int,
        bicycle_count: int = 0,
        motorcycle_count: int = 0,
        bus_count: int = 0,
        truck_count: int = 0
    ) -> Dict[str, Any]:
        avg_speed = self.config["average_car_speed"]
        
        car_emission_per_hour = car_count * avg_speed * self.config["car_co2_emission_per_km"]
        
        person_emission_per_hour = (person_count * self.config["person_co2_emission_per_day"]) / 24
        
        bicycle_emission = bicycle_count * 0.005
        motorcycle_emission = motorcycle_count * avg_speed * 0.05
        bus_emission = bus_count * avg_speed * 0.8
        truck_emission = truck_count * avg_speed * 0.25
        
        vehicle_emission = car_emission_per_hour + motorcycle_emission + bus_emission + truck_emission + bicycle_emission
        
        total_emission = vehicle_emission + person_emission_per_hour
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_emission_kg": round(total_emission, 3),
            "vehicle_emission_kg": round(vehicle_emission, 3),
            "person_emission_kg": round(person_emission_per_hour, 3),
            "details": {
                "car_emission_kg": round(car_emission_per_hour, 3),
                "bicycle_emission_kg": round(bicycle_emission, 3),
                "motorcycle_emission_kg": round(motorcycle_emission, 3),
                "bus_emission_kg": round(bus_emission, 3),
                "truck_emission_kg": round(truck_emission, 3),
                "car_count": car_count,
                "person_count": person_count,
                "bicycle_count": bicycle_count,
                "motorcycle_count": motorcycle_count,
                "bus_count": bus_count,
                "truck_count": truck_count,
            }
        }

    def calculate_net_carbon(
        self,
        absorption_data: Dict[str, Any],
        emission_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        absorption = absorption_data.get("total_absorption_kg", 0)
        emission = emission_data.get("total_emission_kg", 0)
        
        net_carbon = absorption - emission
        
        is_positive = net_carbon >= 0
        status = "碳汇" if is_positive else "碳源"
        
        if is_positive:
            if net_carbon > 10:
                level = "优秀"
            elif net_carbon > 5:
                level = "良好"
            else:
                level = "一般"
        else:
            if net_carbon < -10:
                level = "严重"
            elif net_carbon < -5:
                level = "较差"
            else:
                level = "一般"
        
        return {
            "timestamp": datetime.now().isoformat(),
            "carbon_absorption_kg": round(absorption, 3),
            "carbon_emission_kg": round(emission, 3),
            "net_carbon_kg": round(net_carbon, 3),
            "status": status,
            "level": level,
            "is_positive": is_positive,
            "equivalent_trees": self._convert_to_equivalent_trees(absorption),
            "equivalent_cars": self._convert_to_equivalent_cars(emission),
        }

    def _convert_to_equivalent_trees(self, absorption_kg: float) -> int:
        tree_absorption_per_hour = self.config["tree_co2_absorption_per_day"] / 24
        return int(absorption_kg / tree_absorption_per_hour) if tree_absorption_per_hour > 0 else 0

    def _convert_to_equivalent_cars(self, emission_kg: float) -> int:
        avg_speed = self.config["average_car_speed"]
        car_emission_per_hour = avg_speed * self.config["car_co2_emission_per_km"]
        return int(emission_kg / car_emission_per_hour) if car_emission_per_hour > 0 else 0

    def calculate_from_detection_data(
        self,
        detection_data: Dict[str, Any],
        weather_factors: Dict[str, float] = None
    ) -> Dict[str, Any]:
        summary = detection_data.get("summary", {})
        vegetation = detection_data.get("vegetation", {})
        
        tree_count = vegetation.get("tree_count", 10)
        grass_area = vegetation.get("grass_area_sqm", 100)
        
        car_count = summary.get("car_count", 0)
        person_count = summary.get("person_count", 0)
        bicycle_count = summary.get("bicycle_count", 0)
        motorcycle_count = summary.get("motorcycle_count", 0)
        bus_count = summary.get("bus_count", 0)
        truck_count = summary.get("truck_count", 0)
        
        absorption = self.calculate_carbon_absorption(
            tree_count=tree_count,
            grass_area_sqm=grass_area,
            weather_factors=weather_factors
        )
        
        emission = self.calculate_carbon_emission(
            car_count=car_count,
            person_count=person_count,
            bicycle_count=bicycle_count,
            motorcycle_count=motorcycle_count,
            bus_count=bus_count,
            truck_count=truck_count
        )
        
        net_carbon = self.calculate_net_carbon(absorption, emission)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "absorption": absorption,
            "emission": emission,
            "net_carbon": net_carbon,
            "detection_summary": {
                "tree_count": tree_count,
                "grass_area_sqm": grass_area,
                "car_count": car_count,
                "person_count": person_count,
                "bicycle_count": bicycle_count,
                "motorcycle_count": motorcycle_count,
                "bus_count": bus_count,
                "truck_count": truck_count,
            }
        }

    def get_historical_data(self, hours: int = 24) -> List[Dict[str, Any]]:
        return self._historical_data[-hours:] if hours <= len(self._historical_data) else self._historical_data

    def get_daily_summary(self) -> Dict[str, Any]:
        historical = self.get_historical_data(hours=24)
        
        if not historical:
            return {
                "total_absorption_kg": 0,
                "total_emission_kg": 0,
                "net_carbon_kg": 0,
                "peak_absorption_hour": 0,
                "peak_emission_hour": 0,
                "status": "未知"
            }
        
        total_absorption = sum(h["carbon_absorption_kg"] for h in historical)
        total_emission = sum(h["carbon_emission_kg"] for h in historical)
        net_carbon = total_absorption - total_emission
        
        peak_absorption = max(historical, key=lambda x: x["carbon_absorption_kg"])
        peak_emission = max(historical, key=lambda x: x["carbon_emission_kg"])
        
        status = "碳汇" if net_carbon >= 0 else "碳源"
        
        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_absorption_kg": round(total_absorption, 3),
            "total_emission_kg": round(total_emission, 3),
            "net_carbon_kg": round(net_carbon, 3),
            "peak_absorption_hour": peak_absorption["hour"],
            "peak_absorption_value_kg": round(peak_absorption["carbon_absorption_kg"], 3),
            "peak_emission_hour": peak_emission["hour"],
            "peak_emission_value_kg": round(peak_emission["carbon_emission_kg"], 3),
            "status": status,
            "hours_analyzed": len(historical)
        }

    def add_real_time_data(self, net_carbon_data: Dict[str, Any]):
        hour = datetime.now().hour
        
        data_point = {
            "timestamp": datetime.now().isoformat(),
            "hour": hour,
            "carbon_absorption_kg": net_carbon_data.get("carbon_absorption_kg", 0),
            "carbon_emission_kg": net_carbon_data.get("carbon_emission_kg", 0),
            "net_carbon_kg": net_carbon_data.get("net_carbon_kg", 0),
            "source": "realtime"
        }
        
        self._historical_data.append(data_point)
        
        if len(self._historical_data) > 168:
            self._historical_data = self._historical_data[-168:]


if __name__ == "__main__":
    calculator = CarbonCalculator()
    
    print("测试碳汇计算模块...")
    
    print("\n1. 碳吸收计算:")
    absorption = calculator.calculate_carbon_absorption(
        tree_count=100,
        grass_area_sqm=5000,
        weather_factors={"combined_absorption_factor": 0.85}
    )
    print(f"  总碳吸收量: {absorption['total_absorption_kg']} kg/h")
    print(f"  树木吸收: {absorption['tree_absorption_kg']} kg/h")
    print(f"  草坪吸收: {absorption['grass_absorption_kg']} kg/h")
    print(f"  天气因子: {absorption['weather_factor']}")
    
    print("\n2. 碳排放计算:")
    emission = calculator.calculate_carbon_emission(
        car_count=50,
        person_count=200,
        bicycle_count=30,
        motorcycle_count=20,
        bus_count=5,
        truck_count=3
    )
    print(f"  总碳排放量: {emission['total_emission_kg']} kg/h")
    print(f"  车辆排放: {emission['vehicle_emission_kg']} kg/h")
    print(f"  人员排放: {emission['person_emission_kg']} kg/h")
    
    print("\n3. 净碳汇计算:")
    net = calculator.calculate_net_carbon(absorption, emission)
    print(f"  碳吸收: {net['carbon_absorption_kg']} kg/h")
    print(f"  碳排放: {net['carbon_emission_kg']} kg/h")
    print(f"  净碳汇: {net['net_carbon_kg']} kg/h")
    print(f"  状态: {net['status']} ({net['level']})")
    print(f"  相当于: {net['equivalent_trees']} 棵树 / {net['equivalent_cars']} 辆车")
    
    print("\n4. 从检测数据计算:")
    detection_data = {
        "summary": {
            "person_count": 150,
            "car_count": 40,
            "bicycle_count": 25,
            "motorcycle_count": 15,
            "bus_count": 3,
            "truck_count": 2,
            "vehicle_count": 85
        },
        "vegetation": {
            "tree_count": 80,
            "grass_area_sqm": 4000,
            "vegetation_ratio": 0.65
        }
    }
    result = calculator.calculate_from_detection_data(detection_data)
    print(f"  净碳汇: {result['net_carbon']['net_carbon_kg']} kg/h")
    print(f"  状态: {result['net_carbon']['status']}")
    
    print("\n5. 历史数据摘要:")
    daily = calculator.get_daily_summary()
    print(f"  日期: {daily['date']}")
    print(f"  总吸收: {daily['total_absorption_kg']} kg")
    print(f"  总排放: {daily['total_emission_kg']} kg")
    print(f"  净碳汇: {daily['net_carbon_kg']} kg")
    print(f"  状态: {daily['status']}")
    print(f"  峰值吸收时段: {daily['peak_absorption_hour']}:00 ({daily['peak_absorption_value_kg']} kg)")
    print(f"  峰值排放时段: {daily['peak_emission_hour']}:00 ({daily['peak_emission_value_kg']} kg)")
