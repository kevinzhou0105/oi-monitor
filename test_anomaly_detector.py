#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试异常检测功能
"""

import pandas as pd
import os
import csv
from datetime import datetime, timedelta
from anomaly_detector import check_for_anomaly, get_anomaly_details


def create_test_data():
    """
    创建测试数据
    """
    print("📊 创建测试数据...")
    
    # 确保data目录存在
    if not os.path.exists("data"):
        os.makedirs("data")
    
    # 创建正常数据（不触发异常）
    normal_data = []
    base_time = datetime.now()
    
    # 正常情况：资金费率低，OI稳定
    for i in range(15):
        timestamp = base_time - timedelta(minutes=i*5)
        normal_data.append({
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'symbol': 'BTCUSDT',
            'markPrice': 118000 + i * 10,
            'indexPrice': 118000 + i * 8,
            'lastFundingRate': 0.0001,  # 0.01% - 正常
            'openInterest': 90000 + i * 100  # 稳定增长
        })
    
    # 保存正常数据
    with open('data/BTCUSDT_normal.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['timestamp', 'symbol', 'markPrice', 'indexPrice', 'lastFundingRate', 'openInterest'])
        writer.writeheader()
        writer.writerows(normal_data)
    
    # 创建异常数据（触发异常）
    anomaly_data = []
    
    # 异常情况：高资金费率 + OI急剧增加
    for i in range(15):
        timestamp = base_time - timedelta(minutes=i*5)
        if i < 3:
            # 最近3次：OI急剧增加（确保是10次均值的2倍以上）
            oi = 300000 + i * 50000  # 高OI
        else:
            # 之前10次：正常OI
            oi = 90000 + i * 100
        
        anomaly_data.append({
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'symbol': 'ETHUSDT',
            'markPrice': 4500 + i * 5,
            'indexPrice': 4500 + i * 4,
            'lastFundingRate': 0.002,  # 0.2% - 高资金费率
            'openInterest': oi
        })
    
    # 保存异常数据
    with open('data/ETHUSDT_anomaly.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['timestamp', 'symbol', 'markPrice', 'indexPrice', 'lastFundingRate', 'openInterest'])
        writer.writeheader()
        writer.writerows(anomaly_data)
    
    print("✅ 测试数据创建完成")
    print("📁 创建的文件:")
    print("   - data/BTCUSDT_normal.csv (正常数据)")
    print("   - data/ETHUSDT_anomaly.csv (异常数据)")


def test_normal_case():
    """
    测试正常情况
    """
    print("\n🧪 测试正常情况 (BTCUSDT_normal.csv)")
    print("="*50)
    
    # 重命名文件以匹配函数期望的格式
    if os.path.exists('data/BTCUSDT_normal.csv'):
        os.rename('data/BTCUSDT_normal.csv', 'data/BTCUSDT.csv')
    
    # 测试异常检测
    is_anomaly = check_for_anomaly('BTCUSDT')
    
    print(f"\n📊 测试结果: {'异常' if is_anomaly else '正常'}")
    
    # 获取详细信息
    details = get_anomaly_details('BTCUSDT')
    if 'error' not in details:
        print(f"💰 资金费率: {details['last_funding_rate_percent']:.4f}%")
        print(f"📊 OI比率: {details['oi_ratio']:.2f}")
        print(f"🔍 条件1: {details['condition_1']}")
        print(f"🔍 条件2: {details['condition_2']}")


def test_anomaly_case():
    """
    测试异常情况
    """
    print("\n🧪 测试异常情况 (ETHUSDT_anomaly.csv)")
    print("="*50)
    
    # 重命名文件以匹配函数期望的格式
    if os.path.exists('data/ETHUSDT_anomaly.csv'):
        os.rename('data/ETHUSDT_anomaly.csv', 'data/ETHUSDT.csv')
    
    # 测试异常检测
    is_anomaly = check_for_anomaly('ETHUSDT')
    
    print(f"\n📊 测试结果: {'异常' if is_anomaly else '正常'}")
    
    # 获取详细信息
    details = get_anomaly_details('ETHUSDT')
    if 'error' not in details:
        print(f"💰 资金费率: {details['last_funding_rate_percent']:.4f}%")
        print(f"📊 OI比率: {details['oi_ratio']:.2f}")
        print(f"🔍 条件1: {details['condition_1']}")
        print(f"🔍 条件2: {details['condition_2']}")


def test_edge_cases():
    """
    测试边界情况
    """
    print("\n🧪 测试边界情况")
    print("="*50)
    
    # 测试不存在的文件
    print("1. 测试不存在的文件:")
    result = check_for_anomaly('NONEXISTENT')
    print(f"   结果: {result}")
    
    # 测试数据不足的文件
    print("\n2. 测试数据不足的文件:")
    # 创建一个只有5条记录的文件
    short_data = []
    base_time = datetime.now()
    for i in range(5):
        timestamp = base_time - timedelta(minutes=i*5)
        short_data.append({
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'symbol': 'SHORT',
            'markPrice': 100 + i,
            'indexPrice': 100 + i,
            'lastFundingRate': 0.001,
            'openInterest': 1000 + i * 100
        })
    
    with open('data/SHORT.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['timestamp', 'symbol', 'markPrice', 'indexPrice', 'lastFundingRate', 'openInterest'])
        writer.writeheader()
        writer.writerows(short_data)
    
    result = check_for_anomaly('SHORT')
    print(f"   结果: {result}")


def main():
    """
    主函数
    """
    print("🚀 异常检测功能测试")
    print("="*60)
    
    # 创建测试数据
    create_test_data()
    
    # 测试正常情况
    test_normal_case()
    
    # 测试异常情况
    test_anomaly_case()
    
    # 测试边界情况
    test_edge_cases()
    
    print("\n✅ 测试完成！")
    print("\n📋 测试总结:")
    print("- 正常情况应该返回 False")
    print("- 异常情况应该返回 True")
    print("- 边界情况应该正确处理")


if __name__ == "__main__":
    main()
