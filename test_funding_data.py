#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试get_funding_data函数
"""

from crypto_monitor import get_funding_data
import json


def test_get_funding_data():
    """
    测试get_funding_data函数，获取BTCUSDT数据并打印结果
    """
    print("🧪 测试get_funding_data函数")
    print("="*50)
    
    # 调用函数获取BTCUSDT数据
    symbol = 'BTCUSDT'
    print(f"正在获取 {symbol} 的数据...")
    
    result = get_funding_data(symbol)
    
    print(f"\n📋 返回的字典数据:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    print(f"\n📊 数据摘要:")
    print(f"交易对: {result['symbol']}")
    print(f"标记价格: ${result['markPrice']:,.2f}")
    print(f"指数价格: ${result['indexPrice']:,.2f}")
    print(f"资金费率: {result['lastFundingRate']:.6f}")
    print(f"持仓量: {result['openInterest']:,.2f} BTC")
    
    if 'error' in result:
        print(f"⚠️  出现错误: {result['error']}")
    else:
        print("✅ 数据获取成功！")


if __name__ == "__main__":
    test_get_funding_data()
