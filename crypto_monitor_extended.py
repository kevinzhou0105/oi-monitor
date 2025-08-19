#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扩展版加密货币市场监控脚本
使用币安API获取所有USDT本位永续合约的关键指标并保存到CSV文件
"""

import requests
import json
from typing import Dict, List, Optional
import time
import urllib3
import csv
import os
from datetime import datetime
import pandas as pd

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_funding_data(symbol: str) -> Dict:
    """
    获取币安USDT本位永续合约的关键指标
    
    Args:
        symbol (str): 交易对名称，例如 'BTCUSDT'
        
    Returns:
        Dict: 包含以下关键指标的字典：
            - symbol: 交易对名称
            - markPrice: 标记价格
            - indexPrice: 指数价格
            - lastFundingRate: 最新资金费率
            - openInterest: 持仓量（单位为基础资产）
    """
    
    # 币安API基础URL
    base_url = "https://fapi.binance.com"
    
    try:
        # 配置请求会话
        session = requests.Session()
        session.verify = False  # 禁用SSL验证
        
        # 设置请求头
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
        })
        
        # 获取标记价格和指数价格
        mark_price_url = f"{base_url}/fapi/v1/premiumIndex"
        mark_price_params = {"symbol": symbol}
        
        mark_price_response = session.get(mark_price_url, params=mark_price_params, timeout=15)
        mark_price_response.raise_for_status()
        mark_price_data = mark_price_response.json()
        
        # 获取资金费率
        funding_rate_url = f"{base_url}/fapi/v1/fundingRate"
        funding_rate_params = {"symbol": symbol, "limit": 1}
        
        funding_rate_response = session.get(funding_rate_url, params=funding_rate_params, timeout=15)
        funding_rate_response.raise_for_status()
        funding_rate_data = funding_rate_response.json()
        
        # 获取持仓量
        open_interest_url = f"{base_url}/fapi/v1/openInterest"
        open_interest_params = {"symbol": symbol}
        
        open_interest_response = session.get(open_interest_url, params=open_interest_params, timeout=15)
        open_interest_response.raise_for_status()
        open_interest_data = open_interest_response.json()
        
        # 构建返回结果
        result = {
            "symbol": symbol,
            "markPrice": float(mark_price_data.get("markPrice", 0)),
            "indexPrice": float(mark_price_data.get("indexPrice", 0)),
            "lastFundingRate": float(funding_rate_data[0].get("fundingRate", 0)) if funding_rate_data else 0,
            "openInterest": float(open_interest_data.get("openInterest", 0))
        }
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"API请求错误 ({symbol}): {e}")
        return {
            "symbol": symbol,
            "markPrice": 0,
            "indexPrice": 0,
            "lastFundingRate": 0,
            "openInterest": 0,
            "error": str(e)
        }
    except (KeyError, IndexError, ValueError) as e:
        print(f"数据解析错误 ({symbol}): {e}")
        return {
            "symbol": symbol,
            "markPrice": 0,
            "indexPrice": 0,
            "lastFundingRate": 0,
            "openInterest": 0,
            "error": str(e)
        }


def get_all_usdt_futures_symbols() -> List[str]:
    """
    获取所有USDT本位永续合约交易对列表
    
    Returns:
        List[str]: 交易对名称列表
    """
    
    base_url = "https://fapi.binance.com"
    
    try:
        # 配置请求会话
        session = requests.Session()
        session.verify = False
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
        })
        
        # 获取交易所信息
        exchange_info_url = f"{base_url}/fapi/v1/exchangeInfo"
        response = session.get(exchange_info_url, timeout=15)
        response.raise_for_status()
        exchange_info = response.json()
        
        # 筛选USDT本位永续合约
        usdt_symbols = []
        for symbol_info in exchange_info.get("symbols", []):
            symbol = symbol_info.get("symbol", "")
            quote_asset = symbol_info.get("quoteAsset", "")
            contract_type = symbol_info.get("contractType", "")
            status = symbol_info.get("status", "")
            
            # 筛选条件：USDT计价、永续合约、交易中
            if (quote_asset == "USDT" and 
                contract_type == "PERPETUAL" and 
                status == "TRADING"):
                usdt_symbols.append(symbol)
        
        print(f"✅ 成功获取 {len(usdt_symbols)} 个USDT本位永续合约交易对")
        return usdt_symbols
        
    except Exception as e:
        print(f"❌ 获取交易对列表失败: {e}")
        # 返回一些常见的交易对作为备用
        return ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT', 'DOTUSDT', 'LINKUSDT', 'MATICUSDT']


def ensure_data_directory():
    """
    确保data目录存在，如果不存在则创建
    """
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"📁 创建数据目录: {data_dir}")
    return data_dir


def save_data_to_csv(data: Dict, data_dir: str):
    """
    将数据保存到对应的CSV文件
    
    Args:
        data (Dict): 市场数据字典
        data_dir (str): 数据目录路径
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


def fetch_all_symbols_data():
    """
    获取所有USDT本位永续合约数据并保存到CSV文件
    """
    
    print("🚀 开始获取所有USDT本位永续合约数据...")
    
    # 确保数据目录存在
    data_dir = ensure_data_directory()
    
    # 获取所有交易对
    symbols = get_all_usdt_futures_symbols()
    
    if not symbols:
        print("❌ 无法获取交易对列表")
        return
    
    print(f"📊 开始处理 {len(symbols)} 个交易对...")
    
    success_count = 0
    error_count = 0
    
    for i, symbol in enumerate(symbols, 1):
        try:
            print(f"🔄 [{i}/{len(symbols)}] 正在获取 {symbol} 数据...")
            
            # 获取数据
            data = get_funding_data(symbol)
            
            # 保存到CSV
            save_data_to_csv(data, data_dir)
            
            if "error" not in data:
                success_count += 1
                print(f"✅ {symbol}: 标记价格 ${data['markPrice']:,.2f}, 资金费率 {data['lastFundingRate']*100:.4f}%")
            else:
                error_count += 1
                print(f"❌ {symbol}: 获取失败")
            
            # 添加延迟避免API限制
            time.sleep(0.5)
            
        except Exception as e:
            error_count += 1
            print(f"❌ 处理 {symbol} 时发生错误: {e}")
            continue
    
    print(f"\n🎉 数据获取完成!")
    print(f"✅ 成功: {success_count} 个交易对")
    print(f"❌ 失败: {error_count} 个交易对")
    print(f"📁 数据保存在: {data_dir}/")


def format_funding_rate(rate: float) -> str:
    """
    格式化资金费率显示
    """
    return f"{rate * 100:.4f}%"


def print_market_data(data: Dict) -> None:
    """
    打印市场数据
    """
    print("\n" + "="*50)
    print(f"📊 {data['symbol']} 市场数据")
    print("="*50)
    
    if "error" in data:
        print(f"❌ 错误: {data['error']}")
        return
    
    print(f"💰 标记价格: ${data['markPrice']:,.2f}")
    print(f"📈 指数价格: ${data['indexPrice']:,.2f}")
    print(f"💸 资金费率: {format_funding_rate(data['lastFundingRate'])}")
    print(f"📊 持仓量: {data['openInterest']:,.2f} {data['symbol'].replace('USDT', '')}")
    
    # 计算价格差异
    if data['indexPrice'] > 0:
        price_diff = data['markPrice'] - data['indexPrice']
        price_diff_percent = (price_diff / data['indexPrice']) * 100
        print(f"📊 价格差异: ${price_diff:,.2f} ({price_diff_percent:+.4f}%)")
    
    print("="*50)


def main():
    """
    主函数
    """
    print("🚀 扩展版加密货币市场监控脚本启动")
    print("="*60)
    
    # 选择运行模式
    print("请选择运行模式:")
    print("1. 获取单个交易对数据 (BTCUSDT)")
    print("2. 获取所有USDT本位永续合约数据并保存到CSV")
    print("3. 获取所有数据 (不保存到CSV)")
    
    choice = input("\n请输入选择 (1/2/3): ").strip()
    
    if choice == "1":
        print("\n🔧 获取单个交易对数据...")
        btc_data = get_funding_data('BTCUSDT')
        print_market_data(btc_data)
        
    elif choice == "2":
        print("\n🔧 获取所有数据并保存到CSV...")
        fetch_all_symbols_data()
        
    elif choice == "3":
        print("\n🔧 获取所有数据 (不保存)...")
        symbols = get_all_usdt_futures_symbols()
        for symbol in symbols[:5]:  # 只显示前5个
            data = get_funding_data(symbol)
            print_market_data(data)
            time.sleep(0.5)
            
    else:
        print("❌ 无效选择，运行默认模式...")
        fetch_all_symbols_data()


if __name__ == "__main__":
    main()
