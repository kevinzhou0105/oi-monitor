#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask Web服务器
用于展示加密货币异常信号警报
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import json
import os
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional

# 导入我们的模块
from anomaly_detector import get_anomaly_details, scan_all_symbols
from telegram_notifier_simple import send_anomaly_alert, send_summary_alert

# 全局SocketIO实例
socketio = SocketIO(cors_allowed_origins="*")

def create_app():
    """
    工厂函数，创建Flask应用实例
    """
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'crypto-monitor-secret-key-2024'
    
    # 初始化SocketIO
    socketio.init_app(app)
    
    return app

# 创建应用实例
app = create_app()

# 全局变量存储最新的警报数据
latest_alerts = []
alert_history = []


def load_all_alerts() -> List[Dict]:
    """
    扫描data/目录下的所有CSV文件，读取内容并整合成列表
    """
    all_alerts = []
    data_dir = "data"
    
    if not os.path.exists(data_dir):
        return all_alerts
    
    try:
        # 获取所有CSV文件
        csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
        
        for csv_file in csv_files:
            file_path = os.path.join(data_dir, csv_file)
            try:
                # 读取CSV文件
                df = pd.read_csv(file_path)
                
                # 检查是否有数据
                if df.empty:
                    continue
                
                # 将DataFrame转换为字典列表
                for _, row in df.iterrows():
                    alert_data = {
                        'symbol': row.get('symbol', ''),
                        'timestamp': row.get('timestamp', ''),
                        'markPrice': row.get('markPrice', 0),
                        'indexPrice': row.get('indexPrice', 0),
                        'lastFundingRate': row.get('lastFundingRate', 0),
                        'openInterest': row.get('openInterest', 0),
                        'last_funding_rate_percent': row.get('lastFundingRate', 0) * 100,
                        'oi_ratio': row.get('oi_ratio', 1.0),
                        'condition_1': row.get('condition_1', False),
                        'condition_2': row.get('condition_2', False),
                        'latest_mark_price': row.get('markPrice', 0),
                        'latest_timestamp': row.get('timestamp', '')
                    }
                    all_alerts.append(alert_data)
                    
            except Exception as e:
                print(f"读取文件 {csv_file} 时出错: {e}")
                continue
        
        # 按时间倒序排序
        all_alerts.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return all_alerts
        
    except Exception as e:
        print(f"加载警报数据时出错: {e}")
        return all_alerts


@app.route('/')
def index():
    """
    根路由 - 渲染主页
    """
    return render_template('index.html')


@app.route('/api/alerts')
def get_alerts():
    """
    API端点 - 获取所有警报
    """
    return jsonify({
        'alerts': latest_alerts,
        'history': alert_history,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/scan')
def scan_anomalies():
    """
    API端点 - 手动触发异常扫描
    """
    try:
        results = scan_all_symbols()
        
        # 更新全局变量
        global latest_alerts, alert_history
        latest_alerts = results
        
        # 添加到历史记录
        if results:
            alert_history.extend(results)
            # 保持历史记录在合理范围内
            if len(alert_history) > 100:
                alert_history = alert_history[-100:]
        
        # 通过SocketIO发送实时更新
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


@app.route('/api/symbol/<symbol>')
def get_symbol_details(symbol):
    """
    API端点 - 获取特定交易对的详细信息
    """
    try:
        details = get_anomaly_details(symbol)
        return jsonify({
            'success': True,
            'symbol': symbol,
            'details': details,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/api/telegram/test')
def test_telegram():
    """
    API端点 - 测试Telegram连接
    """
    try:
        from telegram_notifier_simple import test_telegram_connection
        success = test_telegram_connection()
        return jsonify({
            'success': success,
            'message': 'Telegram连接测试完成',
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
    """
    API端点 - 获取系统状态
    """
    try:
        # 检查data目录中的CSV文件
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
    """
    SocketIO连接事件 - 当有新的客户端连接时，加载历史数据并发送
    """
    print(f"🌐 客户端已连接: {request.sid}")
    
    # 加载所有历史警报数据
    all_alerts = load_all_alerts()
    
    # 发送初始数据给新连接的客户端
    emit('initial_data', {
        'alerts': all_alerts,
        'count': len(all_alerts),
        'timestamp': datetime.now().isoformat()
    })
    
    print(f"📊 已发送 {len(all_alerts)} 条历史警报数据")


@socketio.on('disconnect')
def handle_disconnect():
    """
    SocketIO断开连接事件
    """
    print(f"🌐 客户端已断开连接: {request.sid}")


@socketio.on('request_scan')
def handle_scan_request():
    """
    处理客户端扫描请求
    """
    try:
        results = scan_all_symbols()
        
        # 更新全局变量
        global latest_alerts, alert_history
        latest_alerts = results
        
        # 添加到历史记录
        if results:
            alert_history.extend(results)
            if len(alert_history) > 100:
                alert_history = alert_history[-100:]
        
        # 发送结果给客户端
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


def broadcast_alert(alert_data):
    """
    广播警报到所有连接的客户端
    """
    socketio.emit('new_alert', {
        'alert': alert_data,
        'timestamp': datetime.now().isoformat()
    })


def broadcast_summary(summary_data):
    """
    广播总结报告到所有连接的客户端
    """
    socketio.emit('summary_report', {
        'summary': summary_data,
        'timestamp': datetime.now().isoformat()
    })


if __name__ == '__main__':
    print("🚀 启动Flask Web服务器...")
    print("📊 异常信号监控系统Web界面")
    print("="*50)
    print("🌐 访问地址: http://localhost:5001")
    print("📡 WebSocket已启用，支持实时更新")
    print("="*50)
    
    # 启动服务器
    socketio.run(
        app,
        host='0.0.0.0',
        port=5001,
        debug=True,
        allow_unsafe_werkzeug=True
    )
