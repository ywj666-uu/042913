# -*- coding: utf-8 -*-
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_rl_engine():
    print("\n[1] 测试强化学习引擎 (RL Engine)")
    from rl_engine import ChangchunSpringSimulator, ClimateResilienceGym, ResilienceAgent
    
    print("   初始化天气模拟器...")
    simulator = ChangchunSpringSimulator()
    weather = simulator.generate_hourly_weather()
    print(f"   模拟天气: 风力={weather['wind_level']}级, AQI={weather['aqi']}")
    
    print("   初始化 ClimateResilienceGym 环境...")
    gym_env = ClimateResilienceGym()
    state = gym_env.reset()
    print(f"   环境状态维度: {len(state)}")
    print(f"   动作空间: {ClimateResilienceGym.ACTION_DIM} 个动作")
    
    print("   初始化 ResilienceAgent 智能体...")
    agent = ResilienceAgent(state_dim=ClimateResilienceGym.OBSERVATION_DIM, action_dim=ClimateResilienceGym.ACTION_DIM)
    
    print("   快速训练 50 回合...")
    agent.train_on_environment(gym_env, num_episodes=50, verbose=False)
    stats = agent.get_statistics()
    print(f"   训练完成: {stats['episodes_completed']} 回合, 平均奖励={stats['average_reward']:.2f}")
    
    print("   测试 AI 预测...")
    prediction = agent.predict_aid_demand(weather)
    print(f"   AI 推荐: {prediction['action_meaning']} (置信度: {prediction['confidence']:.1%})")
    
    return True

def test_satellite_layer():
    print("\n[2] 测试 Starlink 卫星通信层")
    from satellite import StarlinkCommLayer, NetworkStatus
    
    print("   初始化通信层...")
    comm = StarlinkCommLayer(community_name="长春社区")
    
    print("   更新网络状态...")
    status = comm.update_network_status()
    print(f"   地面网络: {status['ground_network']['status']}")
    print(f"   卫星网络: {status['satellite_network']['status']}")
    
    print("   获取卫星信息...")
    sat_info = comm.get_satellite_info()
    visible = len([s for s in sat_info['visible_satellites']])
    print(f"   可见卫星数: {visible}/{sat_info['total_satellites']}")
    
    print("   发送测试消息...")
    result = comm.send_message(
        message_type="weather_alert",
        content={"alert": "test", "severity": "high"},
        source_block="central",
        priority="high",
    )
    print(f"   消息状态: {result['status']}, 使用网络: {result.get('network_used', 'N/A')}")
    if result.get('latency_ms'):
        print(f"   延迟: {result['latency_ms']:.1f}ms")
    
    return True

def test_blockchain_system():
    print("\n[3] 测试 Polygon 区块链碳汇通证系统")
    from blockchain import PolygonTokenSystem
    
    print("   初始化区块链系统...")
    chain = PolygonTokenSystem(chain_name="长春碳汇链")
    
    print("   创建用户钱包...")
    wallet1 = chain.create_wallet("用户A", initial_ccxp=100.0)
    wallet2 = chain.create_wallet("用户B", initial_ccxp=50.0)
    print(f"   用户A地址: {wallet1['address'][:20]}...")
    print(f"   用户B地址: {wallet2['address'][:20]}...")
    
    print("   铸造碳汇通证...")
    credit = chain.mint_carbon_credit(
        owner_address=wallet1['address'],
        amount=25.5,
        source_type="wind_planting",
    )
    print(f"   碳汇额度: {credit['amount']} 单位")
    print(f"   CCXP奖励: +{credit['ccxp_reward']} CCXP")
    
    print("   CCXP 转账...")
    transfer = chain.transfer_ccxp(
        from_address=wallet1['address'],
        to_address=wallet2['address'],
        amount=30.0,
        reason="互助奖励",
    )
    print(f"   转账状态: {'成功' if transfer['success'] else '失败'}")
    if transfer.get('tx_hash'):
        print(f"   交易哈希: {transfer['tx_hash'][:20]}...")
    
    print("   记录活动并检查NFT成就...")
    for i in range(15):
        chain.record_activity(
            user_address=wallet1['address'],
            activity_type="dust_delivery",
            carbon_contribution=1.0,
        )
    
    nft_result = chain.mint_achievement_nft(wallet1['address'], "dust_defender")
    if nft_result['success']:
        print(f"   解锁NFT成就: {nft_result['name']} ({nft_result['rarity']})")
        print(f"   奖励: +{nft_result['ccxp_bonus']} CCXP")
    
    print("   获取链信息...")
    chain_info = chain.get_chain_info()
    print(f"   区块高度: {chain_info['block_height']}")
    print(f"   总钱包数: {chain_info['statistics']['total_wallets']}")
    print(f"   总交易数: {chain_info['statistics']['total_transactions']}")
    print(f"   总NFT数: {chain_info['statistics']['total_nfts']}")
    
    return True

def test_metaverse_integration():
    print("\n[4] 测试元宇宙生态集成")
    from metaverse import MetaverseEcosystem
    
    print("   初始化 MetaverseEcosystem...")
    ecosystem = MetaverseEcosystem(
        community_name="长春气候韧性元宇宙",
        community_lat=43.88,
        community_lon=125.35,
    )
    
    print(f"   社区名称: {ecosystem.community_name}")
    print(f"   系统用户数: {len(ecosystem.users)}")
    
    print("   获取系统概览...")
    overview = ecosystem.get_system_overview()
    
    print("\n   --- 核心组件 ---")
    for comp in overview['architecture']['core_components']:
        print(f"   - {comp['name']}: {comp['description']}")
    
    print("\n   --- 演进路径 ---")
    print(f"   从: {overview['evolution_path']['from']}")
    print(f"   到: {overview['evolution_path']['to']}")
    print("\n   关键升级:")
    for upgrade in overview['evolution_path']['key_upgrades']:
        print(f"   - {upgrade}")
    
    return True

def main():
    print("=" * 60)
    print("   城市绿肺 元宇宙生态系统 模块测试")
    print("=" * 60)
    
    try:
        test_rl_engine()
        print("   [OK] 强化学习引擎测试通过")
    except Exception as e:
        print(f"   [FAIL] 强化学习引擎错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    try:
        test_satellite_layer()
        print("   [OK] 卫星通信层测试通过")
    except Exception as e:
        print(f"   [FAIL] 卫星通信层错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    try:
        test_blockchain_system()
        print("   [OK] 区块链系统测试通过")
    except Exception as e:
        print(f"   [FAIL] 区块链系统错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    try:
        test_metaverse_integration()
        print("   [OK] 元宇宙集成测试通过")
    except Exception as e:
        print(f"   [FAIL] 元宇宙集成错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("   所有测试通过!")
    print("=" * 60)
    print("\n系统已成功升级为具备以下能力的元宇宙生态:")
    print("  1. 强化学习动态博弈引擎 - ClimateResilienceGym + ResilienceAgent")
    print("  2. Starlink低轨卫星应急通信冗余层")
    print("  3. Polygon区块链碳汇通证体系 (CCXP + NFT)")
    print("  4. 完整的元宇宙生态整合架构")
    
    return True

if __name__ == "__main__":
    main()
