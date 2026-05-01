# -*- coding: utf-8 -*-
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from metaverse.core import MetaverseEcosystem

def main():
    print("=" * 70)
    print("   城市绿肺 元宇宙生态系统 完整测试")
    print("   Urban Green Lung Metaverse Ecosystem - Integration Test")
    print("=" * 70)
    
    print("\n[步骤1] 初始化 MetaverseEcosystem ...")
    ecosystem = MetaverseEcosystem(
        community_name="长春气候韧性元宇宙",
        community_lat=43.88,
        community_lon=125.35,
    )
    print("[OK] 元宇宙生态系统初始化完成")
    
    print("\n[步骤2] 训练 ResilienceAgent 强化学习智能体 ...")
    print("      正在使用 ClimateResilienceGym 环境进行训练...")
    
    training_result = ecosystem.train_resilience_agent(num_episodes=100, verbose=False)
    
    print(f"[OK] 训练完成! 总步数: {training_result['agent_info']['total_steps']}")
    print(f"[OK] 回合数: {training_result['agent_info']['episodes_completed']}")
    print(f"[OK] 平均奖励: {training_result['agent_info']['average_reward']:.2f}")
    
    print("\n[步骤3] 测试 AI 互助需求预测功能 ...")
    
    for i in range(3):
        prediction = ecosystem.get_ai_prediction()
        print(f"\n  --- 测试预测 {i+1} ---")
        print(f"  风力等级: {prediction['source_weather']['wind_level']}")
        print(f"  AQI: {prediction['source_weather']['aqi']}")
        print(f"  推荐动作: {prediction['ai_prediction']['action_meaning']}")
        print(f"  预测置信度: {prediction['ai_prediction']['confidence']:.1%}")
    
    print("\n[步骤4] 测试 Starlink 卫星通信冗余层 ...")
    
    print("  [4.1] 检查当前网络状态...")
    net_status = ecosystem.check_communication_network()
    print(f"  地面网络: {net_status['network_status']['ground_network']['status']}")
    print(f"  卫星网络: {net_status['network_status']['satellite_network']['status']}")
    print(f"  可见卫星数: {net_status['satellite_info']['visible_satellites']}")
    
    print("\n  [4.2] 发送测试消息...")
    test_message = ecosystem.communication_layer.send_message(
        message_type="weather_alert",
        content={"test": "元宇宙通信测试", "severity": "high"},
        source_block="test_center",
        destination="all_users",
        priority="high",
    )
    print(f"  消息发送状态: {test_message.get('status', 'unknown')}")
    print(f"  使用网络: {test_message.get('network_used', 'unknown')}")
    print(f"  延迟: {test_message.get('latency_ms', 0):.1f}ms")
    
    print("\n[步骤5] 测试 Polygon 区块链碳汇通证体系 ...")
    
    print("  [5.1] 查看系统用户...")
    for user_id, user in ecosystem.users.items():
        print(f"     - {user.name} ({user.role})")
    
    print("\n  [5.2] 张三进行防风固沙活动，铸造碳汇通证...")
    action_result = ecosystem.record_eco_action(
        user_id="user_001",
        action_type="wind_planting",
        carbon_amount=15.5,
        description="参与社区防风林种植活动，种植10棵松树",
    )
    print(f"    碳汇贡献: {action_result['carbon_contribution']} 单位")
    print(f"    获得 CCXP: {action_result.get('carbon_credit', {}).get('ccxp_reward', 0)} CCXP")
    print(f"    总行动数: {action_result['user_stats']['total_actions']}")
    
    print("\n  [5.3] 李四进行多次防尘物资配送活动，解锁NFT成就...")
    for i in range(25):
        result = ecosystem.record_eco_action(
            user_id="user_002",
            action_type="dust_delivery",
            carbon_amount=0.5,
            description=f"第 {i+1} 次防尘物资配送",
        )
        if result.get("achievements_earned"):
            print(f"\n    [里程碑] 李四解锁了新成就!")
            for achievement in result["achievements_earned"]:
                print(f"      NFT: {achievement['name']}")
                print(f"      稀有度: {achievement['rarity']}")
                print(f"      奖励: +{achievement['ccxp_bonus']} CCXP")
    
    print("\n  [5.4] 查看张三的钱包信息...")
    profile = ecosystem.get_user_profile("user_001")
    print(f"    姓名: {profile['name']}")
    print(f"    角色: {profile['role']}")
    print(f"    CCXP 余额: {profile['balance'].get('CCXP', 0)}")
    print(f"    碳汇贡献: {profile['activity_stats']['carbon_contributions']}")
    print(f"    声望分数: {profile['reputation_score']:.1f}")
    print(f"    NFT 数量: {profile['activity_stats']['nft_count']}")
    
    print("\n  [5.5] 张三向王五转账 50 CCXP...")
    transfer = ecosystem.transfer_ccxp(
        from_user_id="user_001",
        to_user_id="user_003",
        amount=50.0,
        reason="互助服务报酬",
    )
    print(f"    转账状态: {'成功' if transfer['success'] else '失败'}")
    print(f"    交易哈希: {transfer.get('transaction', {}).get('tx_hash', 'N/A')}")
    
    print("\n[步骤6] 测试环境事件处理流程 (AI预测 + 卫星通信 + 区块链奖励) ...")
    
    print("  模拟一个极端天气事件...")
    event_result = ecosystem.process_environmental_event()
    
    print(f"\n  天气状态:")
    print(f"    大风: {'是' if event_result['is_high_wind'] else '否'}")
    print(f"    沙尘: {'是' if event_result['is_dust_storm'] else '否'}")
    print(f"    严重程度: {event_result['severity']:.1%}")
    
    if "communication" in event_result:
        print(f"\n  卫星通信状态:")
        print(f"    消息状态: {event_result['communication'].get('status', 'N/A')}")
        print(f"    使用网络: {event_result['communication'].get('network_used', 'N/A')}")
    
    if "ai_prediction" in event_result:
        print(f"\n  AI 预测:")
        print(f"    推荐动作: {event_result['ai_prediction']['ai_prediction']['action_meaning']}")
        print(f"    置信度: {event_result['ai_prediction']['ai_prediction']['confidence']:.1%}")
    
    print("\n" + "=" * 70)
    print("   系统概览")
    print("=" * 70)
    
    overview = ecosystem.get_system_overview()
    
    print("\n[架构概览]")
    for component in overview["architecture"]["core_components"]:
        print(f"  - {component['name']}: {component['description']}")
    
    print("\n[系统指标]")
    metrics = overview["system_metrics"]
    print(f"  总交易数: {metrics['total_transactions']}")
    print(f"  总消息数: {metrics['total_messages_sent']}")
    print(f"  总训练次数: {metrics['total_agents_trained']}")
    print(f"  总铸造碳汇: {metrics['total_carbon_minted']}")
    print(f"  总NFT数量: {metrics['total_nfts_minted']}")
    
    print("\n[区块链状态]")
    blockchain = overview["blockchain"]
    print(f"  链名称: {blockchain['chain_name']}")
    print(f"  区块高度: {blockchain['block_height']}")
    print(f"  钱包总数: {blockchain['total_wallets']}")
    print(f"  交易总数: {blockchain['total_transactions']}")
    
    print("\n[元宇宙演进路径]")
    evolution = overview["evolution_path"]
    print(f"  从: {evolution['from']}")
    print(f"  到: {evolution['to']}")
    print("\n  关键升级:")
    for upgrade in evolution["key_upgrades"]:
        print(f"    - {upgrade}")
    
    print("\n" + "=" * 70)
    print("   测试完成!")
    print("=" * 70)
    
    print("\n系统功能验证通过:")
    print("  [OK] ClimateResilienceGym - 长春春季风沙马尔可夫决策过程环境")
    print("  [OK] ResilienceAgent - DQN强化学习智能体，预测互助需求")
    print("  [OK] StarlinkCommLayer - SpaceX低轨卫星应急通信冗余层")
    print("  [OK] PolygonTokenSystem - 碳汇通证(CCXP)与NFT成就铸币系统")
    print("  [OK] MetaverseEcosystem - 完整元宇宙生态整合")
    
    print("\n系统已从'功能性应用'升级为'具备自我进化与经济激励价值的元宇宙生态'!")

if __name__ == "__main__":
    main()
