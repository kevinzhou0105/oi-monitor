#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
异常信号检测脚本
基于资金费率和持仓量变化检测市场异常
"""

import pandas as pd
import os
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings
from telegram_notifier_simple import send_anomaly_alert, send_summary_alert

# 忽略pandas警告
warnings.filterwarnings('ignore')


def check_for_anomaly(symbol: str) -> bool:
    """
    检测交易对的异常信号
    
    Args:
        symbol (str): 交易对名称，例如 'BTCUSDT'
        
    Returns:
        bool: True表示检测到异常，False表示正常
    """
    
    # 构建CSV文件路径
    csv_file = f"data/{symbol}.csv"
    
    try:
        # 检查文件是否存在
        if not os.path.exists(csv_file):
            print(f"❌ 文件不存在: {csv_file}")
            return False
        
        # 读取CSV文件
        df = pd.read_csv(csv_file)
        
        # 数据有效性检查：确保至少有10条数据记录
        if len(df) < 10:
            print(f"⚠️  {symbol}: 数据记录不足10条 (当前: {len(df)}条)")
            return False
        
        print(f"📊 {symbol}: 读取到 {len(df)} 条数据记录")
        
        # 确保数据按时间排序（最新的在前）
        df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
        
        # 提取关键数据
        # 1. 获取最新的资金费率
        last_funding_rate = abs(df.iloc[0]['lastFundingRate'])
        
        # 2. 计算最近3次的持仓量（OI）均值
        recent_3_oi_mean = df.iloc[0:3]['openInterest'].mean()
        
        # 3. 计算最近10次的持仓量（OI）均值
        recent_10_oi_mean = df.iloc[0:10]['openInterest'].mean()
        
        # 打印分析结果
        print(f"💰 最新资金费率: {df.iloc[0]['lastFundingRate']*100:.4f}%")
        print(f"📊 最近3次OI均值: {recent_3_oi_mean:,.2f}")
        print(f"📊 最近10次OI均值: {recent_10_oi_mean:,.2f}")
        print(f"📈 OI比率 (3次/10次): {recent_3_oi_mean/recent_10_oi_mean:.2f}")
        
        # 实现警报触发条件
        # 条件一：资金费率的绝对值大于 0.001 (即 <-0.1% 或 >0.1%)
        condition_1 = last_funding_rate > 0.001
        
        # 条件二：最近3次的OI均值是最近10次的OI均值的2倍以上
        condition_2 = recent_10_oi_mean > 0 and (recent_3_oi_mean / recent_10_oi_mean) >= 2.0
        
        # 检查条件
        print(f"🔍 条件检查:")
        print(f"   条件1 (资金费率 > 0.1%): {condition_1} (当前: {last_funding_rate*100:.4f}%)")
        print(f"   条件2 (OI比率 >= 2.0): {condition_2} (当前: {recent_3_oi_mean/recent_10_oi_mean:.2f})")
        
        # 如果同时满足两个条件，返回True
        if condition_1 and condition_2:
            print(f"🚨 {symbol} 检测到异常信号！")
            
            # 发送Telegram警报
            details = get_anomaly_details(symbol)
            if 'error' not in details:
                send_anomaly_alert(symbol, details)
            
            return True
        else:
            print(f"✅ {symbol} 未检测到异常信号")
            return False
            
    except Exception as e:
        print(f"❌ 分析 {symbol} 时发生错误: {e}")
        return False


def get_anomaly_details(symbol: str) -> Dict:
    """
    获取异常检测的详细信息
    
    Args:
        symbol (str): 交易对名称
        
    Returns:
        Dict: 包含详细分析信息的字典
    """
    
    csv_file = f"data/{symbol}.csv"
    
    try:
        if not os.path.exists(csv_file):
            return {"error": "文件不存在"}
        
        df = pd.read_csv(csv_file)
        
        if len(df) < 10:
            return {"error": "数据记录不足10条"}
        
        # 按时间排序
        df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
        
        # 计算关键指标
        last_funding_rate = df.iloc[0]['lastFundingRate']
        recent_3_oi_mean = df.iloc[0:3]['openInterest'].mean()
        recent_10_oi_mean = df.iloc[0:10]['openInterest'].mean()
        oi_ratio = recent_3_oi_mean / recent_10_oi_mean if recent_10_oi_mean > 0 else 0
        
        # 检查条件
        condition_1 = abs(last_funding_rate) > 0.001
        condition_2 = oi_ratio >= 2.0
        
        return {
            "symbol": symbol,
            "data_count": len(df),
            "last_funding_rate": last_funding_rate,
            "last_funding_rate_percent": last_funding_rate * 100,
            "recent_3_oi_mean": recent_3_oi_mean,
            "recent_10_oi_mean": recent_10_oi_mean,
            "oi_ratio": oi_ratio,
            "condition_1": condition_1,
            "condition_2": condition_2,
            "is_anomaly": condition_1 and condition_2,
            "latest_timestamp": df.iloc[0]['timestamp'],
            "latest_mark_price": df.iloc[0]['markPrice']
        }
        
    except Exception as e:
        return {"error": str(e)}


def scan_all_symbols() -> List[Dict]:
    """
    扫描所有交易对的异常信号
    
    Returns:
        List[Dict]: 包含所有异常检测结果的列表
    """
    
    print("🔍 开始扫描所有交易对的异常信号...")
    print("="*60)
    
    # 获取data目录中的所有CSV文件
    data_dir = "data"
    if not os.path.exists(data_dir):
        print("❌ data目录不存在")
        return []
    
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    
    if not csv_files:
        print("❌ 未找到CSV文件")
        return []
    
    print(f"📁 找到 {len(csv_files)} 个CSV文件")
    
    results = []
    anomaly_count = 0
    
    for csv_file in csv_files:
        symbol = csv_file.replace('.csv', '')
        print(f"\n{'='*50}")
        
        # 检查异常
        is_anomaly = check_for_anomaly(symbol)
        
        # 获取详细信息
        details = get_anomaly_details(symbol)
        
        if is_anomaly:
            anomaly_count += 1
            results.append(details)
    
    print(f"\n{'='*60}")
    print(f"🎯 扫描完成!")
    print(f"📊 总交易对: {len(csv_files)}")
    print(f"🚨 异常信号: {anomaly_count}")
    print(f"✅ 正常信号: {len(csv_files) - anomaly_count}")
    
    if anomaly_count > 0:
        print(f"\n🚨 检测到异常的交易对:")
        for result in results:
            print(f"   • {result['symbol']}: 资金费率 {result['last_funding_rate_percent']:.4f}%, OI比率 {result['oi_ratio']:.2f}")
    
    # 发送Telegram总结报告
    send_summary_alert(results)
    
    return results


def print_anomaly_report(results: List[Dict]):
    """
    打印异常报告
    
    Args:
        results (List[Dict]): 异常检测结果列表
    """
    
    if not results:
        print("✅ 未检测到异常信号")
        return
    
    print("\n" + "="*60)
    print("🚨 异常信号报告")
    print("="*60)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['symbol']}")
        print(f"   时间: {result['latest_timestamp']}")
        print(f"   标记价格: ${result['latest_mark_price']:,.2f}")
        print(f"   资金费率: {result['last_funding_rate_percent']:.4f}%")
        print(f"   最近3次OI均值: {result['recent_3_oi_mean']:,.2f}")
        print(f"   最近10次OI均值: {result['recent_10_oi_mean']:,.2f}")
        print(f"   OI比率: {result['oi_ratio']:.2f}")
        print(f"   触发条件: 资金费率{'✓' if result['condition_1'] else '✗'} | OI比率{'✓' if result['condition_2'] else '✗'}")


def main():
    """
    主函数
    """
    print("🚀 异常信号检测器启动")
    print("="*60)
    
    print("请选择运行模式:")
    print("1. 检测单个交易对异常")
    print("2. 扫描所有交易对异常")
    print("3. 查看异常检测逻辑说明")
    
    choice = input("\n请输入选择 (1/2/3): ").strip()
    
    if choice == "1":
        symbol = input("请输入交易对名称 (例如 BTCUSDT): ").strip().upper()
        if symbol:
            print(f"\n🔍 检测 {symbol} 的异常信号...")
            is_anomaly = check_for_anomaly(symbol)
            if is_anomaly:
                print(f"🚨 {symbol} 存在异常信号！")
            else:
                print(f"✅ {symbol} 未检测到异常信号")
        else:
            print("❌ 请输入有效的交易对名称")
    
    elif choice == "2":
        results = scan_all_symbols()
        print_anomaly_report(results)
    
    elif choice == "3":
        print("\n📋 异常检测逻辑说明:")
        print("="*40)
        print("条件1: 资金费率的绝对值 > 0.001 (即 >0.1% 或 <-0.1%)")
        print("条件2: 最近3次的OI均值 ≥ 最近10次的OI均值的2倍")
        print("同时满足两个条件时，触发异常警报")
        print("\n📊 数据要求:")
        print("- CSV文件中至少需要10条数据记录")
        print("- 数据按时间戳排序（最新的在前）")
        print("- 包含资金费率和持仓量数据")
    
    else:
        print("❌ 无效选择，运行默认模式...")
        results = scan_all_symbols()
        print_anomaly_report(results)


if __name__ == "__main__":
    main()
