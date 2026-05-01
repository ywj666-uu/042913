# -*- coding: utf-8 -*-
import sys
import os
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from blockchain import PolygonTokenSystem
from metaverse import MetaverseEcosystem


def test_spacetime_multiplier():
    print("\n" + "=" * 60)
    print("   测试时空权重算法 (Spacetime Weight Algorithm)")
    print("=" * 60)
    
    print("\n[测试1] 非长春地区的普通活动")
    non_changchun_chain = PolygonTokenSystem(
        chain_name="BeijingChain",
        community_lat=39.9,
        community_lon=116.4,
    )
    
    wallet1 = non_changchun_chain.create_wallet("测试用户1", initial_ccxp=50.0)
    result1 = non_changchun_chain.mint_carbon_credit(
        owner_address=wallet1["address"],
        amount=10.0,
        source_type="tree_planting",
    )
    print(f"    基础碳汇: 10.0")
    print(f"    调整后碳汇: {result1['amount']}")
    print(f"    时空倍率: {result1['spacetime_multiplier']}")
    print(f"    位置匹配: {result1['spacetime_factors']['location_match']}")
    print(f"    时间匹配: {result1['spacetime_factors']['time_match']}")
    print(f"    活动类型匹配: {result1['spacetime_factors']['activity_match']}")
    
    print("\n[测试2] 长春地区 + 5月1-15日 + 植树活动 (春造倍率激活)")
    changchun_chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    today = datetime.now()
    current_month = today.month
    current_day = today.day
    
    is_spring_period = (
        (current_month == 5 and 1 <= current_day <= 15)
    )
    
    print(f"    当前日期: {current_month}月{current_day}日")
    print(f"    春造期(5/1-5/15): {'是' if is_spring_period else '否'}")
    
    wallet2 = changchun_chain.create_wallet("测试用户2", initial_ccxp=50.0)
    result2 = changchun_chain.mint_carbon_credit(
        owner_address=wallet2["address"],
        amount=10.0,
        source_type="tree_planting",
    )
    print(f"    基础碳汇: 10.0")
    print(f"    调整后碳汇: {result2['amount']}")
    print(f"    时空倍率: {result2['spacetime_multiplier']}")
    print(f"    位置匹配: {result2['spacetime_factors']['location_match']}")
    print(f"    时间匹配: {result2['spacetime_factors']['time_match']}")
    print(f"    活动类型匹配: {result2['spacetime_factors']['activity_match']}")
    
    if result2['spacetime_factors']['spring_reforestation_active']:
        print("    [OK] 春造倍率已激活: 1.5x")
    elif (result2['spacetime_factors']['location_match'] and 
          result2['spacetime_factors']['activity_match'] and
          not result2['spacetime_factors']['time_match']):
        print("    [INFO] 位置和活动类型匹配，但当前不在春造期(5/1-5/15)")
    else:
        print("    [INFO] 条件未完全满足")
    
    return True


def test_labor_achievement_semantic_match():
    print("\n" + "=" * 60)
    print("   测试节日成就语义识别 (Semantic Matching for NFT)")
    print("=" * 60)
    
    print("\n[测试1] 检测劳动相关活动")
    chain = PolygonTokenSystem(
        chain_name="ChangchunChain",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    wallet = chain.create_wallet("劳动模范", initial_ccxp=100.0)
    
    test_activities = [
        ("labor_activity", "普通劳动活动"),
        ("五一劳动日活动", "包含'五一'关键词"),
        ("worker_community_service", "英文worker"),
        ("植树劳动", "植树+劳动"),
        ("普通活动", "无劳动关键词"),
    ]
    
    for activity_type, desc in test_activities:
        is_labor = chain._semantic_match_for_labor(activity_type)
        print(f"    活动类型: {activity_type} ({desc})")
        print(f"    语义匹配(劳动相关): {'是' if is_labor else '否'}")
        print()
    
    print("\n[测试2] 记录多次劳动活动，解锁'劳动之星'成就")
    print("    需要完成 5 次劳动相关活动...")
    
    labor_activities = [
        ("五一劳动日_社区清扫", "五一劳动节社区清洁活动"),
        ("worker_volunteer", "工人志愿者服务"),
        ("劳动实践_植树活动", "劳动实践课植树"),
        ("五一助老活动", "五一节探访独居老人"),
        ("labour_day_service", "劳动节社区服务"),
    ]
    
    achievements = []
    for i, (activity, desc) in enumerate(labor_activities):
        result = chain.record_activity(
            user_address=wallet["address"],
            activity_type=activity,
            carbon_contribution=5.0,
            metadata={"description": desc},
        )
        
        print(f"    活动 {i+1}: {activity}")
        print(f"      劳动活动计数: {result['activity_counters']['labor_actions']}")
        print(f"      调整后碳汇: {result['adjusted_carbon_contribution']}")
        
        if result['achievements_earned']:
            for ach in result['achievements_earned']:
                print(f"      [里程碑] 解锁成就: {ach['name']} ({ach['rarity']})")
                achievements.append(ach)
    
    if achievements:
        print(f"\n    [OK] 共解锁 {len(achievements)} 个成就!")
        for ach in achievements:
            print(f"      - {ach['name']}: +{ach['ccxp_bonus']} CCXP")
    else:
        print("\n    [INFO] 当前未达成成就条件")
    
    return True


def test_metaverse_integration():
    print("\n" + "=" * 60)
    print("   测试 MetaverseEcosystem 集成")
    print("=" * 60)
    
    print("\n[初始化] 长春气候韧性元宇宙...")
    ecosystem = MetaverseEcosystem(
        community_name="长春气候韧性元宇宙",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    print("    社区名称:", ecosystem.community_name)
    print("    地理位置:", ecosystem.community_lat, ecosystem.community_lon)
    print("    系统用户数:", len(ecosystem.users))
    
    print("\n[测试1] 张三进行植树活动 (春造期时空权重)")
    result = ecosystem.record_eco_action(
        user_id="user_001",
        action_type="tree_planting",
        carbon_amount=20.0,
        description="春季防风固沙植树活动",
    )
    
    print(f"    用户: {result['user_name']}")
    print(f"    动作类型: {result['action_type']}")
    print(f"    基础碳汇: {result['carbon_contribution']}")
    
    if result.get('carbon_credit'):
        cc = result['carbon_credit']
        print(f"    调整后碳汇: {cc.get('amount')}")
        print(f"    时空倍率: {cc.get('spacetime_multiplier')}")
        print(f"    CCXP奖励: +{cc.get('ccxp_reward')}")
    
    print(f"    声望分数: {result['user_stats']['reputation']:.1f}")
    
    print("\n[测试2] 李四进行多次五一劳动活动")
    for i in range(6):
        act_type = "五一劳动服务" if i < 3 else f"labor_activity_{i}"
        result = ecosystem.record_eco_action(
            user_id="user_002",
            action_type=act_type,
            carbon_amount=3.0,
            description=f"第 {i+1} 次劳动服务",
        )
        
        if result.get('achievements_earned'):
            for ach in result['achievements_earned']:
                print(f"    [里程碑] 李四解锁成就: {ach['name']} (+{ach['ccxp_bonus']} CCXP)")
    
    print("\n[系统概览]")
    overview = ecosystem.get_system_overview()
    print(f"    系统版本: {overview['system_version']}")
    print(f"    总碳汇铸造: {overview['system_metrics']['total_carbon_minted']}")
    print(f"    总NFT数量: {overview['system_metrics']['total_nfts_minted']}")
    
    return True


def main():
    print("\n" + "=" * 60)
    print("   时空权重算法与节日成就测试")
    print("   Spacetime Weight Algorithm & Seasonal NFT Test")
    print("=" * 60)
    
    print(f"\n当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"当前系统日期: {datetime.now().month}月{datetime.now().day}日")
    print(f"春造期: 5月1日 - 5月15日")
    
    all_passed = True
    
    try:
        test_spacetime_multiplier()
    except Exception as e:
        print(f"[ERROR] 时空权重测试失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_labor_achievement_semantic_match()
    except Exception as e:
        print(f"[ERROR] 节日成就测试失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    try:
        test_metaverse_integration()
    except Exception as e:
        print(f"[ERROR] 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("   [OK] 所有测试通过!")
    else:
        print("   [FAIL] 部分测试失败")
    print("=" * 60)
    
    print("\n重构总结:")
    print("  1. 时空权重算法:")
    print("     - 位置检测: 长春经纬度范围 (43.5-44.5°N, 125-126°E)")
    print("     - 时间检测: 5月1日-5月15日 春造期")
    print("     - 活动类型: 植树类 (wind_planting, tree_planting 等)")
    print("     - 倍率: 1.5x (三者同时满足)")
    print("\n  2. 节日成就语义识别:")
    print("     - 新增成就: 劳动之星(rare), 春造先锋(rare), 五一英雄(epic)")
    print("     - 语义触发词: 劳动, worker, labour, 五一, 植树, planting 等")
    print("     - 优先匹配: 节日限定成就优先于普通成就")
    print("\n  3. 新增活动计数器:")
    print("     - labor_actions: 劳动活动计数")
    print("     - spring_planting_actions: 春季植树计数")


if __name__ == "__main__":
    main()
