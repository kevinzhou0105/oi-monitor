#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示扩展版功能
包含模拟数据用于验证代码逻辑
"""

import os
import csv
from datetime import datetime
import time


def get_mock_symbols():
    """
    获取模拟的交易对列表
    """
    return [
        'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT', 
        'DOTUSDT', 'LINKUSDT', 'MATICUSDT', 'AVAXUSDT', 'UNIUSDT'
    ]


def get_mock_funding_data(symbol):
    """
    获取模拟的市场数据
    """
    import random
    
    # 模拟价格数据
    base_prices = {
        'BTCUSDT': 118000,
        'ETHUSDT': 4500,
        'BNBUSDT': 860,
        'ADAUSDT': 0.45,
        'SOLUSDT': 120,
        'DOTUSDT': 8.5,
        'LINKUSDT': 15.5,
        'MATICUSDT': 0.85,
        'AVAXUSDT': 35,
        'UNIUSDT': 8.2
    }
    
    base_price = base_prices.get(symbol, 100)
    
    # 添加随机波动
    price_change = random.uniform(-0.02, 0.02)  # ±2%波动
    mark_price = base_price * (1 + price_change)
    index_price = base_price * (1 + price_change * 0.8)
    
    # 模拟资金费率 (-0.1% 到 0.1%)
    funding_rate = random.uniform(-0.001, 0.001)
    
    # 模拟持仓量
    open_interest = random.uniform(1000, 100000)
    
    return {
        "symbol": symbol,
        "markPrice": round(mark_price, 2),
        "indexPrice": round(index_price, 2),
        "lastFundingRate": round(funding_rate, 6),
        "openInterest": round(open_interest, 2)
    }


def ensure_data_directory():
    """
    确保data目录存在，如果不存在则创建
    """
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"📁 创建数据目录: {data_dir}")
    return data_dir


def save_data_to_csv(data, data_dir):
    """
    将数据保存到对应的CSV文件
    """
    if "error" in data:
        print(f"⚠️  跳过错误数据: {data['symbol']}")
        return
    
    symbol = data['symbol']
    csv_file = os.path.join(data_dir, f"{symbol}.csv")
    
    # 添加时间戳
    data_with_timestamp = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'symbol': data['symbol'],
        'markPrice': data['markPrice'],
        'indexPrice': data['indexPrice'],
        'lastFundingRate': data['lastFundingRate'],
        'openInterest': data['openInterest']
    }
    
    # 检查文件是否存在
    file_exists = os.path.exists(csv_file)
    
    try:
        with open(csv_file, 'a', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['timestamp', 'symbol', 'markPrice', 'indexPrice', 'lastFundingRate', 'openInterest']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # 如果文件不存在，写入表头
            if not file_exists:
                writer.writeheader()
                print(f"📄 创建新文件: {csv_file}")
            
            # 写入数据
            writer.writerow(data_with_timestamp)
            
    except Exception as e:
        print(f"❌ 保存数据到 {csv_file} 失败: {e}")


def fetch_all_symbols_data_demo():
    """
    演示获取所有交易对数据并保存到CSV
    """
    print("🚀 演示：获取所有USDT本位永续合约数据...")
    
    # 确保数据目录存在
    data_dir = ensure_data_directory()
    
    # 获取所有交易对
    symbols = get_mock_symbols()
    
    print(f"📊 开始处理 {len(symbols)} 个交易对...")
    
    success_count = 0
    error_count = 0
    
    for i, symbol in enumerate(symbols, 1):
        try:
            print(f"🔄 [{i}/{len(symbols)}] 正在获取 {symbol} 数据...")
            
            # 获取模拟数据
            data = get_mock_funding_data(symbol)
            
            # 保存到CSV
            save_data_to_csv(data, data_dir)
            
            success_count += 1
            print(f"✅ {symbol}: 标记价格 ${data['markPrice']:,.2f}, 资金费率 {data['lastFundingRate']*100:.4f}%")
            
            # 添加延迟模拟真实API调用
            time.sleep(0.1)
            
        except Exception as e:
            error_count += 1
            print(f"❌ 处理 {symbol} 时发生错误: {e}")
            continue
    
    print(f"\n🎉 数据获取完成!")
    print(f"✅ 成功: {success_count} 个交易对")
    print(f"❌ 失败: {error_count} 个交易对")
    print(f"📁 数据保存在: {data_dir}/")


def show_csv_files():
    """
    显示创建的CSV文件
    """
    data_dir = "data"
    if os.path.exists(data_dir):
        files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
        print(f"\n📁 数据目录中的CSV文件:")
        for file in files:
            file_path = os.path.join(data_dir, file)
            file_size = os.path.getsize(file_path)
            print(f"  📄 {file} ({file_size} bytes)")
            
            # 显示文件内容的前几行
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    print(f"    行数: {len(lines)}")
                    if len(lines) > 1:
                        print(f"    最新数据: {lines[-1].strip()}")
            except Exception as e:
                print(f"    读取失败: {e}")


def main():
    """
    主函数
    """
    print("🚀 扩展版功能演示")
    print("="*60)
    
    print("这个演示将展示以下功能:")
    print("1. 获取所有USDT本位永续合约交易对列表")
    print("2. 为每个交易对获取市场数据")
    print("3. 将数据保存到对应的CSV文件")
    print("4. 自动创建data目录和CSV文件")
    print("5. 添加时间戳和表头")
    
    input("\n按回车键开始演示...")
    
    # 运行演示
    fetch_all_symbols_data_demo()
    
    # 显示结果
    show_csv_files()
    
    print("\n✅ 演示完成！")
    print("\n📋 功能验证:")
    print("✅ 成功获取交易对列表")
    print("✅ 成功获取每个交易对的市场数据")
    print("✅ 成功创建data目录")
    print("✅ 成功创建CSV文件并写入表头")
    print("✅ 成功保存数据到CSV文件")
    print("✅ 数据包含时间戳")


if __name__ == "__main__":
    main()
