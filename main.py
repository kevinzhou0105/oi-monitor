#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加密货币异常信号监控系统 - 主程序
整合所有功能：数据获取、异常检测、Web界面、实时推送
"""

import threading
import time
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import urllib3
import ssl

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 导入我们的模块
from crypto_monitor_extended import fetch_all_symbols_data, get_all_usdt_futures_symbols
from anomaly_detector import check_for_anomaly, get_anomaly_details, scan_all_symbols
from telegram_notifier_simple import send_anomaly_alert, send_summary_alert

# 导入Flask相关模块
try:
    from flask import Flask, render_template, jsonify, request
    from flask_socketio import SocketIO, emit
    FLASK_AVAILABLE = True
except ImportError:
    print("⚠️  Flask未安装，将使用简化版服务器")
    FLASK_AVAILABLE = False

# 全局变量
latest_alerts = []
alert_history = []
is_running = True

# 初始化Flask应用（如果可用）
if FLASK_AVAILABLE:
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'crypto-monitor-secret-key-2024'
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    @app.route('/')
    def index():
        """根路由 - 渲染主页"""
        return render_template('index.html')
    
    @app.route('/api/alerts')
    def get_alerts():
        """API端点 - 获取所有警报"""
        return jsonify({
            'alerts': latest_alerts,
            'history': alert_history,
            'timestamp': datetime.now().isoformat()
        })
    
    @app.route('/api/scan')
    def scan_anomalies():
        """API端点 - 手动触发异常扫描"""
        try:
            results = scan_all_symbols()
            global latest_alerts, alert_history
            latest_alerts = results
            
            if results:
                alert_history.extend(results)
                if len(alert_history) > 100:
                    alert_history = alert_history[-100:]
            
            socketio.emit('scan_complete', {
                'alerts': results,
                'timestamp': datetime.now().isoformat()
            })
            
            return jsonify({
                'success': True,
                'alerts': results,
                'count': len(results),
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }), 500
    
    @app.route('/api/status')
    def get_status():
        """API端点 - 获取系统状态"""
        try:
            data_dir = "data"
            csv_files = []
            if os.path.exists(data_dir):
                csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
            
            return jsonify({
                'status': 'running',
                'csv_files_count': len(csv_files),
                'latest_alerts_count': len(latest_alerts),
                'alert_history_count': len(alert_history),
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }), 500
    
    @socketio.on('connect')
    def handle_connect():
        """SocketIO连接事件"""
        print(f"🌐 客户端已连接: {request.sid}")
        emit('connected', {
            'message': '已连接到异常信号监控系统',
            'timestamp': datetime.now().isoformat()
        })
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """SocketIO断开连接事件"""
        print(f"🌐 客户端已断开连接: {request.sid}")
    
    @socketio.on('request_scan')
    def handle_scan_request():
        """处理客户端扫描请求"""
        try:
            results = scan_all_symbols()
            global latest_alerts, alert_history
            latest_alerts = results
            
            if results:
                alert_history.extend(results)
                if len(alert_history) > 100:
                    alert_history = alert_history[-100:]
            
            emit('scan_results', {
                'alerts': results,
                'count': len(results),
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            emit('scan_error', {
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })


def job():
    """
    主任务函数 - 获取数据并检测异常
    """
    global latest_alerts, alert_history
    
    print(f"\n🔄 开始执行定时任务 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    try:
        # 1. 获取所有USDT本位永续合约交易对
        print("📋 获取交易对列表...")
        symbols = get_all_usdt_futures_symbols()
        print(f"✅ 找到 {len(symbols)} 个交易对")
        
        # 2. 获取所有交易对的数据并保存到CSV
        print("📊 获取市场数据...")
        fetch_all_symbols_data()
        print("✅ 数据获取完成")
        
        # 3. 检查异常信号
        print("🔍 开始异常信号检测...")
        anomaly_count = 0
        current_alerts = []
        
        for symbol in symbols:
            try:
                # 检查异常
                alert_data = check_for_anomaly(symbol)
                
                if alert_data is not None:
                    anomaly_count += 1
                    current_alerts.append(alert_data)
                    
                    print(f"🚨 检测到异常: {symbol}")
                    print(f"   资金费率: {alert_data['last_funding_rate_percent']:.4f}%")
                    print(f"   OI比率: {alert_data['oi_ratio']:.2f}")
                    
                    # 通过SocketIO推送实时警报
                    if FLASK_AVAILABLE:
                        socketio.emit('new_alert', {
                            'alert': alert_data,
                            'timestamp': datetime.now().isoformat()
                        })
                        print(f"📡 已推送警报到Web客户端")
                    
            except Exception as e:
                print(f"⚠️  检查 {symbol} 时出错: {e}")
                continue
        
        # 4. 更新全局警报数据
        latest_alerts = current_alerts
        if current_alerts:
            alert_history.extend(current_alerts)
            if len(alert_history) > 100:
                alert_history = alert_history[-100:]
        
        # 5. 发送总结报告
        if current_alerts and FLASK_AVAILABLE:
            socketio.emit('summary_report', {
                'summary': {
                    'total_symbols': len(symbols),
                    'anomaly_count': anomaly_count,
                    'alerts': current_alerts
                },
                'timestamp': datetime.now().isoformat()
            })
        
        print("="*60)
        print(f"✅ 任务完成 - 检测到 {anomaly_count} 个异常信号")
        print(f"📊 总交易对: {len(symbols)}")
        print(f"🚨 异常信号: {anomaly_count}")
        print(f"✅ 正常信号: {len(symbols) - anomaly_count}")
        
        if current_alerts:
            print("\n🚨 检测到异常的交易对:")
            for alert in current_alerts:
                print(f"   • {alert['symbol']}: 资金费率 {alert['last_funding_rate_percent']:.4f}%, OI比率 {alert['oi_ratio']:.2f}")
        
    except Exception as e:
        print(f"❌ 任务执行失败: {e}")
        import traceback
        traceback.print_exc()


def run_scheduler():
    """
    运行调度器
    """
    print("⏰ 启动调度器...")
    
    # 立即执行一次任务
    print("🚀 立即执行一次任务...")
    job()
    
    print("⏰ 调度器已启动，每5分钟执行一次任务")
    print("按 Ctrl+C 停止程序")
    
    # 调度器循环
    last_run = datetime.now()
    interval = timedelta(minutes=5)  # 5分钟间隔
    
    while is_running:
        try:
            current_time = datetime.now()
            
            # 检查是否到了执行时间
            if current_time - last_run >= interval:
                job()
                last_run = current_time
            
            time.sleep(1)  # 每秒检查一次
            
        except KeyboardInterrupt:
            print("\n🛑 收到停止信号")
            break
        except Exception as e:
            print(f"❌ 调度器错误: {e}")
            time.sleep(5)


def run_web_server():
    """
    运行Web服务器
    """
    if not FLASK_AVAILABLE:
        print("⚠️  Flask不可用，启动简化版服务器...")
        try:
            # 导入并运行简化版服务器
            from simple_server import main as run_simple_server
            run_simple_server()
        except Exception as e:
            print(f"❌ 简化版服务器启动失败: {e}")
            print("💡 提示：程序将继续运行，但无法提供Web界面")
            # 继续运行调度器，只是没有Web界面
            while is_running:
                time.sleep(1)
        return
    
    print("🌐 启动Flask Web服务器...")
    try:
        socketio.run(
            app,
            host='0.0.0.0',
            port=8080,
            debug=False,
            allow_unsafe_werkzeug=True
        )
    except Exception as e:
        print(f"❌ Web服务器启动失败: {e}")


def main():
    """
    主函数
    """
    print("🚀 加密货币异常信号监控系统")
    print("="*60)
    print("📊 功能特性:")
    print("   • 实时数据获取")
    print("   • 异常信号检测")
    print("   • Web监控界面")
    print("   • 实时警报推送")
    print("   • 定时任务调度")
    print("="*60)
    
    # 检查必要目录
    if not os.path.exists('data'):
        os.makedirs('data')
        print("📁 创建data目录")
    
    if FLASK_AVAILABLE and not os.path.exists('templates'):
        os.makedirs('templates')
        print("📁 创建templates目录")
    
    # 创建并启动调度器线程
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    print("✅ 调度器线程已启动")
    
    # 主线程运行Web服务器
    try:
        run_web_server()
    except KeyboardInterrupt:
        print("\n🛑 程序正在停止...")
    finally:
        global is_running
        is_running = False
        print("👋 程序已停止")


if __name__ == "__main__":
    main()
