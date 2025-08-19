#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram通知模块
用于发送异常信号警报到Telegram
"""

import asyncio
import logging
from telegram import Bot
from telegram.error import TelegramError
from typing import Optional


# 配置日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def send_telegram_alert(message: str) -> bool:
    """
    发送Telegram警报消息
    
    Args:
        message (str): 要发送的消息内容
        
    Returns:
        bool: True表示发送成功，False表示发送失败
    """
    
    # TODO: 请替换为您的实际Bot Token和Chat ID
    BOT_TOKEN = 'YOUR_BOT_TOKEN'  # 请替换为您的Bot Token
    CHAT_ID = 'YOUR_CHAT_ID'      # 请替换为您的Chat ID
    
    # 检查是否已配置
    if BOT_TOKEN == 'YOUR_BOT_TOKEN' or CHAT_ID == 'YOUR_CHAT_ID':
        print("⚠️  请先配置BOT_TOKEN和CHAT_ID")
        print("📝 配置步骤:")
        print("1. 在 @BotFather 创建机器人并获取Token")
        print("2. 获取您的Chat ID")
        print("3. 更新telegram_notifier.py中的配置")
        return False
    
    try:
        # 创建异步函数来发送消息
        async def send_message():
            bot = Bot(token=BOT_TOKEN)
            await bot.send_message(
                chat_id=CHAT_ID,
                text=message,
                parse_mode='HTML'  # 支持HTML格式
            )
            await bot.close()
        
        # 运行异步函数
        asyncio.run(send_message())
        
        print(f"✅ Telegram消息发送成功")
        logger.info(f"Telegram消息发送成功: {message[:50]}...")
        return True
        
    except TelegramError as e:
        print(f"❌ Telegram发送失败: {e}")
        logger.error(f"Telegram发送失败: {e}")
        return False
        
    except Exception as e:
        print(f"❌ 发送消息时发生错误: {e}")
        logger.error(f"发送消息时发生错误: {e}")
        return False


def send_anomaly_alert(symbol: str, details: dict) -> bool:
    """
    发送异常信号警报
    
    Args:
        symbol (str): 交易对名称
        details (dict): 异常详情
        
    Returns:
        bool: 发送是否成功
    """
    
    # 构建警报消息
    message = f"""
🚨 <b>异常信号警报</b>

📊 <b>交易对:</b> {symbol}
⏰ <b>时间:</b> {details.get('latest_timestamp', 'N/A')}
💰 <b>标记价格:</b> ${details.get('latest_mark_price', 0):,.2f}

📈 <b>关键指标:</b>
• 资金费率: {details.get('last_funding_rate_percent', 0):.4f}%
• 最近3次OI均值: {details.get('recent_3_oi_mean', 0):,.2f}
• 最近10次OI均值: {details.get('recent_10_oi_mean', 0):,.2f}
• OI比率: {details.get('oi_ratio', 0):.2f}

🔍 <b>触发条件:</b>
• 资金费率条件: {'✓' if details.get('condition_1') else '✗'}
• OI比率条件: {'✓' if details.get('condition_2') else '✗'}

⚠️ <b>注意:</b> 请谨慎分析，这可能是市场异常信号
"""
    
    return send_telegram_alert(message.strip())


def send_summary_alert(results: list) -> bool:
    """
    发送异常检测总结报告
    
    Args:
        results (list): 异常检测结果列表
        
    Returns:
        bool: 发送是否成功
    """
    
    if not results:
        message = """
✅ <b>异常检测报告</b>

📊 <b>检测结果:</b> 未发现异常信号
🎯 <b>状态:</b> 市场正常
"""
    else:
        message = f"""
🚨 <b>异常检测报告</b>

📊 <b>检测结果:</b> 发现 {len(results)} 个异常信号

🔍 <b>异常交易对:</b>
"""
        
        for i, result in enumerate(results, 1):
            message += f"""
{i}. <b>{result['symbol']}</b>
   • 资金费率: {result['last_funding_rate_percent']:.4f}%
   • OI比率: {result['oi_ratio']:.2f}
   • 时间: {result['latest_timestamp']}
"""
        
        message += """
⚠️ <b>注意:</b> 请密切关注这些交易对的市场动态
"""
    
    return send_telegram_alert(message.strip())


def test_telegram_connection() -> bool:
    """
    测试Telegram连接
    
    Returns:
        bool: 连接是否成功
    """
    
    test_message = """
🧪 <b>Telegram连接测试</b>

✅ 如果您看到这条消息，说明Telegram通知功能配置正确！

📊 <b>测试时间:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🎉 异常信号监控系统已准备就绪！
"""
    
    return send_telegram_alert(test_message.strip())


def main():
    """
    主函数 - 测试Telegram通知功能
    """
    print("🚀 Telegram通知功能测试")
    print("="*50)
    
    # 测试基本消息发送
    print("📤 测试基本消息发送...")
    test_message = "🧪 这是一条测试消息\n\n如果您看到这条消息，说明Telegram通知功能正常工作！"
    
    success = send_telegram_alert(test_message)
    
    if success:
        print("✅ 基本消息发送测试成功")
    else:
        print("❌ 基本消息发送测试失败")
        print("\n📝 配置说明:")
        print("1. 访问 @BotFather 创建机器人")
        print("2. 获取Bot Token")
        print("3. 获取您的Chat ID (可以使用 @userinfobot)")
        print("4. 更新telegram_notifier.py中的BOT_TOKEN和CHAT_ID")


if __name__ == "__main__":
    from datetime import datetime
    main()
