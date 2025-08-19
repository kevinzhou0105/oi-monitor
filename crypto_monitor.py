#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加密货币市场监控脚本
使用币安API获取USDT本位永续合约的关键指标
"""

import requests
import json
from typing import Dict, Optional
import time
import ssl
import urllib3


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
    
    # 禁用SSL警告
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # 币安API基础URL
    base_url = "https://fapi.binance.com"
    
    try:
        # 获取标记价格和指数价格
        mark_price_url = f"{base_url}/fapi/v1/premiumIndex"
        mark_price_params = {"symbol": symbol}
        
        # 配置请求会话，处理SSL问题
        session = requests.Session()
        session.verify = False  # 禁用SSL验证
        
        # 设置请求头
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
        })
        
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
        print(f"API请求错误: {e}")
        return {
            "symbol": symbol,
            "markPrice": 0,
            "indexPrice": 0,
            "lastFundingRate": 0,
            "openInterest": 0,
            "error": str(e)
        }
    except (KeyError, IndexError, ValueError) as e:
        print(f"数据解析错误: {e}")
        return {
            "symbol": symbol,
            "markPrice": 0,
            "indexPrice": 0,
            "lastFundingRate": 0,
            "openInterest": 0,
            "error": str(e)
        }


def format_funding_rate(rate: float) -> str:
    """
    格式化资金费率显示
    
    Args:
        rate (float): 资金费率
        
    Returns:
        str: 格式化后的资金费率字符串
    """
    return f"{rate * 100:.4f}%"


def print_market_data(data: Dict) -> None:
    """
    打印市场数据
    
    Args:
        data (Dict): 市场数据字典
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
    price_diff = data['markPrice'] - data['indexPrice']
    price_diff_percent = (price_diff / data['indexPrice']) * 100 if data['indexPrice'] > 0 else 0
    
    print(f"📊 价格差异: ${price_diff:,.2f} ({price_diff_percent:+.4f}%)")
    print("="*50)


def main():
    """
    主函数 - 测试get_funding_data函数
    """
    print("🚀 加密货币市场监控脚本启动")
    print("正在获取BTCUSDT的市场数据...")
    
    # 测试获取BTCUSDT数据
    btc_data = get_funding_data('BTCUSDT')
    print_market_data(btc_data)
    
    # 可选：获取其他交易对数据
    other_symbols = ['ETHUSDT', 'BNBUSDT']
    
    for symbol in other_symbols:
        print(f"\n正在获取{symbol}的市场数据...")
        data = get_funding_data(symbol)
        print_market_data(data)
        time.sleep(1)  # 避免API限制


if __name__ == "__main__":
    main()
