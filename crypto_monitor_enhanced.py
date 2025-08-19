#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版加密货币市场监控脚本
使用币安API获取USDT本位永续合约的关键指标
"""

import requests
import json
from typing import Dict, Optional
import time
import ssl
import urllib3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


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
        # 配置请求会话，处理SSL和网络问题
        session = requests.Session()
        
        # 配置重试策略
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        # 配置适配器
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # 设置请求头
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
        })
        
        # 尝试不同的SSL配置
        try:
            # 方法1：使用默认SSL配置
            session.verify = True
        except:
            try:
                # 方法2：禁用SSL验证
                session.verify = False
            except:
                # 方法3：使用自定义SSL上下文
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE
                session.verify = False
        
        # 获取标记价格和指数价格
        mark_price_url = f"{base_url}/fapi/v1/premiumIndex"
        mark_price_params = {"symbol": symbol}
        
        print(f"正在请求: {mark_price_url}")
        mark_price_response = session.get(mark_price_url, params=mark_price_params, timeout=15)
        mark_price_response.raise_for_status()
        mark_price_data = mark_price_response.json()
        
        # 获取资金费率
        funding_rate_url = f"{base_url}/fapi/v1/fundingRate"
        funding_rate_params = {"symbol": symbol, "limit": 1}
        
        print(f"正在请求: {funding_rate_url}")
        funding_rate_response = session.get(funding_rate_url, params=funding_rate_params, timeout=15)
        funding_rate_response.raise_for_status()
        funding_rate_data = funding_rate_response.json()
        
        # 获取持仓量
        open_interest_url = f"{base_url}/fapi/v1/openInterest"
        open_interest_params = {"symbol": symbol}
        
        print(f"正在请求: {open_interest_url}")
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


def get_funding_data_simple(symbol: str) -> Dict:
    """
    简化版获取函数，使用更简单的配置
    """
    try:
        # 使用最简单的配置
        response = requests.get(
            f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={symbol}",
            timeout=10,
            verify=False
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                "symbol": symbol,
                "markPrice": float(data.get("markPrice", 0)),
                "indexPrice": float(data.get("indexPrice", 0)),
                "lastFundingRate": 0,  # 简化版本不获取资金费率
                "openInterest": 0      # 简化版本不获取持仓量
            }
        else:
            return {
                "symbol": symbol,
                "markPrice": 0,
                "indexPrice": 0,
                "lastFundingRate": 0,
                "openInterest": 0,
                "error": f"HTTP {response.status_code}"
            }
    except Exception as e:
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
    主函数 - 测试不同版本的函数
    """
    print("🚀 增强版加密货币市场监控脚本启动")
    
    symbol = 'BTCUSDT'
    
    # 测试简化版本
    print(f"\n🔧 测试简化版本 - 获取 {symbol} 数据...")
    simple_data = get_funding_data_simple(symbol)
    print_market_data(simple_data)
    
    # 测试完整版本
    print(f"\n🔧 测试完整版本 - 获取 {symbol} 数据...")
    full_data = get_funding_data(symbol)
    print_market_data(full_data)


if __name__ == "__main__":
    main()
