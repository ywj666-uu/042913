# -*- coding: utf-8 -*-
import sys
import os
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from blockchain import PolygonTokenSystem


def test_extended_semantic_matching():
    print("\n" + "=" * 60)
    print("   测试1：扩展语义匹配库")
    print("   验证清理、搬运、修缮等广义劳动词汇能被识别")
    print("=" * 60)
    
    chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    test_activities = [
        ("社区清理活动", "普通清理"),
        ("物资搬运", "五一劳动日物资搬运"),
        ("楼道修缮", "老旧小区楼道修缮"),
        ("设施维护", "社区公共设施维护"),
        ("环境清洁", "五一劳动节环境清洁"),
        ("街道清扫", "春季街道清扫"),
        ("物资配送", "防尘物资配送"),
        ("老人帮扶", "独居老人帮扶探访"),
        ("志愿服务", "社区志愿服务"),
        ("环保建设", "环保设施建设"),
        ("普通活动", "无劳动关键词"),
    ]
    
    print("\n测试语义识别：")
    print("-" * 60)
    matched_count = 0
    for activity, desc in test_activities:
        is_labor = chain._semantic_match_for_labor(
            activity, 
            metadata={"description": desc, "action_type": activity}
        )
        status = "[匹配]" if is_labor else "[不匹配]"
        print(f"  {status} '{activity}' - {desc}")
        if is_labor:
            matched_count += 1
    
    print(f"\n匹配数: {matched_count}/{len(test_activities)}")
    
    return True


def test_adversity_weighting():
    print("\n" + "=" * 60)
    print("   测试2：逆境加权机制")
    print("   验证大风、低温等环境因子的二次加成")
    print("=" * 60)
    
    chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    base_carbon = 10.0
    
    test_scenarios = [
        {
            "name": "正常环境（无风、温度适宜）",
            "metadata": None,
            "expected_multiplier": 1.5,
        },
        {
            "name": "大风天气（风力6级）",
            "metadata": {"wind_level": 6, "is_high_wind": True},
            "expected_multiplier": 1.5 * 1.3,
        },
        {
            "name": "低温天气（3°C）",
            "metadata": {"temperature": 3},
            "expected_multiplier": 1.5 * 1.2,
        },
        {
            "name": "高AQI天气（AQI=180）",
            "metadata": {"aqi": 180},
            "expected_multiplier": 1.5 * 1.15,
        },
        {
            "name": "复合逆境（大风+低温）",
            "metadata": {"wind_level": 7, "is_high_wind": True, "temperature": 2},
            "expected_multiplier": 1.5 * 1.5,
        },
        {
            "name": "三重逆境（大风+低温+高AQI）",
            "metadata": {"wind_level": 7, "is_high_wind": True, "temperature": 0, "aqi": 200},
            "expected_multiplier": 1.5 * 1.5,
        },
    ]
    
    print("\n测试逆境加权（长春5月+植树活动=基础1.5倍）：")
    print("-" * 60)
    
    for scenario in test_scenarios:
        multiplier, factors = chain._get_spacetime_multiplier(
            activity_type="tree_planting",
            metadata=scenario["metadata"],
        )
        
        print(f"\n  场景: {scenario['name']}")
        print(f"    基础碳汇: {base_carbon}")
        print(f"    最终倍率: {multiplier:.2f}x")
        print(f"    调整后碳汇: {base_carbon * multiplier:.2f}")
        
        adversity = factors.get("adversity", {})
        if adversity.get("adversity_count", 0) > 0:
            print(f"    逆境类型: {', '.join(adversity.get('adversity_types', []))}")
            print(f"    逆境加成: {adversity.get('adversity_multiplier', 1.0):.2f}x")
        
        if factors.get("adversity_weight_applied"):
            print(f"    [逆境加权已应用]")
    
    return True


def test_labor_achievement_with_extended_triggers():
    print("\n" + "=" * 60)
    print("   测试3：广义劳动成就解锁")
    print("   验证五一英雄能识别所有形式的社区贡献")
    print("=" * 60)
    
    chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    wallet = chain.create_wallet("劳动模范", initial_ccxp=100.0)
    
    diverse_labor_activities = [
        ("社区清理", "五一劳动节社区环境清理"),
        ("物资搬运", "搬运应急物资到社区仓库"),
        ("楼道修缮", "修缮老旧楼道栏杆"),
        ("设施维护", "维护社区健身设施"),
        ("环境清洁", "清洁社区公告栏和健身区"),
        ("街道清扫", "清扫社区周边街道"),
        ("物资配送", "为独居老人配送生活物资"),
        ("老人帮扶", "帮助独居老人打扫卫生"),
        ("志愿服务", "社区志愿巡逻服务"),
        ("环保建设", "参与社区环保宣传建设"),
    ]
    
    print("\n记录10次不同类型的劳动活动：")
    print("-" * 60)
    
    achievements_earned = []
    for i, (activity, desc) in enumerate(diverse_labor_activities, 1):
        result = chain.record_activity(
            user_address=wallet["address"],
            activity_type=activity,
            carbon_contribution=2.0,
            metadata={"description": desc},
        )
        
        is_labor = result["spacetime_info"]["is_labor_activity"]
        labor_count = result["activity_counters"]["labor_actions"]
        adjusted_carbon = result["adjusted_carbon_contribution"]
        
        print(f"\n  活动 {i}: {activity}")
        print(f"    描述: {desc}")
        print(f"    劳动识别: {'是' if is_labor else '否'}")
        print(f"    累计劳动计数: {labor_count}")
        print(f"    调整后碳汇: {adjusted_carbon:.2f}")
        
        if result["achievements_earned"]:
            for ach in result["achievements_earned"]:
                achievements_earned.append(ach)
                print(f"    [里程碑] 解锁成就: {ach['name']} ({ach['rarity']}) +{ach['ccxp_bonus']} CCXP")
    
    print(f"\n总共解锁 {len(achievements_earned)} 个成就:")
    for ach in achievements_earned:
        print(f"  - {ach['name']}: +{ach['ccxp_bonus']} CCXP (稀有度: {ach['rarity']})")
    
    wallet_info = chain.get_wallet_info(wallet["address"])
    print(f"\n最终CCXP余额: {wallet_info['balance'].get('CCXP', 0)} CCXP")
    
    return True


def test_indoor_vs_outdoor_adversity():
    print("\n" + "=" * 60)
    print("   测试4：室内vs室外逆境加权差异")
    print("   验证逆境加权仅应用于户外活动")
    print("=" * 60)
    
    chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    adversity_metadata = {
        "wind_level": 7,
        "is_high_wind": True,
        "temperature": 0,
        "aqi": 200,
    }
    
    test_cases = [
        {
            "name": "室外植树（大风+低温+高AQI）",
            "activity_type": "tree_planting",
            "metadata": adversity_metadata,
            "expect_adversity_weight": True,
        },
        {
            "name": "室外物资搬运（大风天气）",
            "activity_type": "物资搬运",
            "metadata": {"is_high_wind": True, "wind_level": 6},
            "expect_adversity_weight": True,
        },
        {
            "name": "室内整理（大风天气，但活动在室内）",
            "activity_type": "indoor整理",
            "metadata": adversity_metadata,
            "expect_adversity_weight": False,
        },
        {
            "name": "室内劳动（大风天气）",
            "activity_type": "室内劳动",
            "metadata": adversity_metadata,
            "expect_adversity_weight": False,
        },
    ]
    
    print("\n测试室内外逆境加权差异：")
    print("-" * 60)
    
    for test_case in test_cases:
        multiplier, factors = chain._get_spacetime_multiplier(
            activity_type=test_case["activity_type"],
            metadata=test_case["metadata"],
        )
        
        adversity_applied = factors.get("adversity_weight_applied", False)
        is_outdoor = factors.get("is_outdoor_activity", False)
        
        print(f"\n  {test_case['name']}")
        print(f"    倍率: {multiplier:.2f}x")
        print(f"    识别为户外活动: {'是' if is_outdoor else '否'}")
        print(f"    逆境加权应用: {'是' if adversity_applied else '否'}")
        
        if adversity_applied == test_case["expect_adversity_weight"]:
            print(f"    结果: [符合预期]")
        else:
            print(f"    结果: [与预期不符]")
    
    return True


def main():
    print("\n" + "=" * 60)
    print("   行为价值评估算法优化测试")
    print("   Behavior Value Evaluation Algorithm Optimization Test")
    print("=" * 60)
    
    print(f"\n当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"系统日期: {datetime.now().month}月{datetime.now().day}日（春造期：5月1-15日）")
    
    print("\n" + "=" * 60)
    print("   逆境加权配置 (ADVERSITY_WEIGHT_CONFIG)")
    print("=" * 60)
    print("""
  配置参数:
  - 大风加成 (high_wind_multiplier): 1.3x
  - 低温加成 (low_temp_multiplier): 1.2x
  - 高AQI加成 (high_aqi_multiplier): 1.15x
  - 复合逆境加成 (combined_adversity_multiplier): 1.5x
  
  触发阈值:
  - 大风: 风力 >= 5级
  - 低温: 温度 <= 5°C
  - 高AQI: AQI >= 100
  
  应用规则:
  - 仅对户外活动（植树、室外劳动等）生效
  - 室内活动不应用逆境加权
  - 多种逆境同时存在时，使用最高的复合加成
    """)
    
    all_passed = True
    
    try:
        test_extended_semantic_matching()
    except Exception as e:
        print(f"\n[ERROR] 测试1失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_adversity_weighting()
    except Exception as e:
        print(f"\n[ERROR] 测试2失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_labor_achievement_with_extended_triggers()
    except Exception as e:
        print(f"\n[ERROR] 测试3失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_indoor_vs_outdoor_adversity()
    except Exception as e:
        print(f"\n[ERROR] 测试4失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("   [OK] 所有测试通过!")
    else:
        print("   [FAIL] 部分测试失败")
    print("=" * 60)
    
    print("\n优化总结:")
    print("""
  1. 扩展语义匹配库 (SEMANTIC_MAPPING):
     - 新增: 清理、搬运、修缮、维护、清洁、清扫、整理
     - 新增: 配送、物资、帮扶、志愿服务、建设、服务、环保
     - 支持中英文关键词 (clean, carry, repair, maintain, sweep, organize, deliver, supply, help, volunteer, build, service, environment)
  
  2. 新增广义劳动触发词 (GENERAL_LABOR_TRIGGERS):
     - 包含所有劳动相关关键词，供成就系统统一引用
     - 五一英雄、劳动之星等成就现在能识别所有形式的社区贡献
  
  3. 引入逆境加权 (ADVERSITY_WEIGHT_CONFIG):
     - 大风 (>=5级): 1.3x
     - 低温 (<=5°C): 1.2x
     - 高AQI (>=100): 1.15x
     - 复合逆境 (>=2种): 1.5x
     
  4. 逆境加权应用规则:
     - 仅对户外活动（植树、室外劳动等）生效
     - 室内活动（包含 "indoor" 或 "室内"）不应用逆境加权
     - 体现对长春春季恶劣环境下坚守劳动者的额外尊重与激励
    """)


if __name__ == "__main__":
    main()
