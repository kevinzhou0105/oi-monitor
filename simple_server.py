#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版Web服务器
使用Python内置的http.server模块提供基本的Web界面
"""

import http.server
import socketserver
import json
import os
import threading
import time
from datetime import datetime
from urllib.parse import urlparse, parse_qs
import urllib3
import ssl

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 全局变量存储警报数据
alerts_data = []
latest_scan_time = None

class CryptoMonitorHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        """处理GET请求"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            # 返回主页
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            html_content = self.generate_html()
            self.wfile.write(html_content.encode('utf-8'))
            
        elif path == '/api/alerts':
            # 返回警报数据API
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                'alerts': alerts_data,
                'timestamp': datetime.now().isoformat(),
                'scan_time': latest_scan_time
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        elif path == '/api/scan':
            # 触发扫描
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # 在新线程中执行扫描
            threading.Thread(target=self.perform_scan).start()
            
            response = {
                'success': True,
                'message': '扫描已开始，请稍后刷新页面查看结果',
                'timestamp': datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        elif path == '/api/status':
            # 返回系统状态
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # 检查data目录中的CSV文件
            data_dir = "data"
            csv_files = []
            if os.path.exists(data_dir):
                csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
            
            response = {
                'status': 'running',
                'csv_files_count': len(csv_files),
                'alerts_count': len(alerts_data),
                'timestamp': datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            
        else:
            # 其他路径返回404
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')
    
    def perform_scan(self):
        """执行异常检测扫描"""
        global alerts_data, latest_scan_time
        
        try:
            print("🔍 开始扫描异常信号...")
            
            # 导入异常检测模块
            from anomaly_detector import scan_all_symbols
            
            # 执行扫描
            results = scan_all_symbols()
            
            # 更新全局数据
            alerts_data = results
            latest_scan_time = datetime.now().isoformat()
            
            print(f"✅ 扫描完成，发现 {len(results)} 个异常信号")
            
        except Exception as e:
            print(f"❌ 扫描失败: {e}")
            alerts_data = []
    
    def generate_html(self):
        """生成HTML页面"""
        return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>加密货币异常信号监控面板</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5rem;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1rem;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .status-bar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        
        .controls {{
            display: flex;
            gap: 15px;
        }}
        
        .btn {{
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }}
        
        .btn-primary {{
            background: #667eea;
            color: white;
        }}
        
        .btn-primary:hover {{
            background: #5a6fd8;
            transform: translateY(-2px);
        }}
        
        .btn-secondary {{
            background: #6c757d;
            color: white;
        }}
        
        .btn-secondary:hover {{
            background: #5a6268;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 2rem;
            font-weight: bold;
            color: #667eea;
        }}
        
        .stat-label {{
            color: #6c757d;
            margin-top: 5px;
        }}
        
        .table-container {{
            overflow-x: auto;
        }}
        
        .alert-table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }}
        
        .alert-table th {{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: bold;
        }}
        
        .alert-table td {{
            padding: 15px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .alert-table tr:hover {{
            background: #f8f9fa;
        }}
        
        .funding-rate {{
            font-weight: bold;
        }}
        
        .funding-rate.positive {{
            color: #28a745;
        }}
        
        .funding-rate.negative {{
            color: #dc3545;
        }}
        
        .oi-ratio {{
            font-weight: bold;
            color: #dc3545;
        }}
        
        .oi-ratio.normal {{
            color: #28a745;
        }}
        
        .empty-state {{
            text-align: center;
            padding: 60px 20px;
            color: #6c757d;
        }}
        
        .empty-state i {{
            font-size: 4rem;
            margin-bottom: 20px;
            opacity: 0.5;
        }}
        
        .loading {{
            text-align: center;
            padding: 40px;
            color: #6c757d;
        }}
        
        .spinner {{
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }}
        
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        
        .last-update {{
            text-align: center;
            color: #6c757d;
            margin-top: 20px;
            font-size: 0.9rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- 头部 -->
        <div class="header">
            <h1>🚨 加密货币异常信号监控面板</h1>
            <p>实时监控市场异常信号，及时获取警报通知</p>
        </div>
        
        <!-- 内容区域 -->
        <div class="content">
            <!-- 状态栏 -->
            <div class="status-bar">
                <div>
                    <span id="statusText">系统运行中</span>
                </div>
                <div class="controls">
                    <button id="scanBtn" class="btn btn-primary">🔍 扫描异常信号</button>
                    <button id="refreshBtn" class="btn btn-secondary">🔄 刷新数据</button>
                </div>
            </div>
            
            <!-- 统计信息 -->
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value" id="totalAlerts">0</div>
                    <div class="stat-label">总警报数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="csvFilesCount">0</div>
                    <div class="stat-label">CSV文件数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" id="lastScanTime">-</div>
                    <div class="stat-label">最后扫描</div>
                </div>
            </div>
            
            <!-- 警报表格 -->
            <div class="table-container">
                <table class="alert-table">
                    <thead>
                        <tr>
                            <th>时间</th>
                            <th>交易对</th>
                            <th>资金费率</th>
                            <th>OI增长倍数</th>
                            <th>标记价格</th>
                            <th>状态</th>
                        </tr>
                    </thead>
                    <tbody id="alertsTableBody">
                        <tr>
                            <td colspan="6">
                                <div class="empty-state">
                                    <i>📊</i>
                                    <h3>暂无异常信号</h3>
                                    <p>点击"扫描异常信号"按钮开始监控</p>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
            
            <div class="last-update">
                最后更新: <span id="lastUpdate">-</span>
            </div>
        </div>
    </div>

    <script>
        // DOM元素
        const scanBtn = document.getElementById('scanBtn');
        const refreshBtn = document.getElementById('refreshBtn');
        const alertsTableBody = document.getElementById('alertsTableBody');
        const totalAlerts = document.getElementById('totalAlerts');
        const csvFilesCount = document.getElementById('csvFilesCount');
        const lastScanTime = document.getElementById('lastScanTime');
        const lastUpdate = document.getElementById('lastUpdate');
        const statusText = document.getElementById('statusText');
        
        // 扫描按钮事件
        scanBtn.addEventListener('click', function() {{
            scanBtn.disabled = true;
            scanBtn.textContent = '🔍 扫描中...';
            statusText.textContent = '正在扫描异常信号...';
            
            // 显示加载状态
            alertsTableBody.innerHTML = `
                <tr>
                    <td colspan="6">
                        <div class="loading">
                            <div class="spinner"></div>
                            <p>正在扫描异常信号，请稍候...</p>
                        </div>
                    </td>
                </tr>
            `;
            
            // 发送扫描请求
            fetch('/api/scan')
                .then(response => response.json())
                .then(data => {{
                    console.log('扫描请求已发送:', data.message);
                    // 5秒后自动刷新数据
                    setTimeout(loadData, 5000);
                }})
                .catch(error => {{
                    console.error('扫描请求失败:', error);
                    alert('扫描请求失败: ' + error.message);
                    scanBtn.disabled = false;
                    scanBtn.textContent = '🔍 扫描异常信号';
                    statusText.textContent = '扫描失败';
                }});
        }});
        
        // 刷新按钮事件
        refreshBtn.addEventListener('click', function() {{
            loadData();
        }});
        
        // 加载数据
        function loadData() {{
            // 加载警报数据
            fetch('/api/alerts')
                .then(response => response.json())
                .then(data => {{
                    displayAlerts(data.alerts);
                    updateStats();
                    lastUpdate.textContent = new Date().toLocaleString('zh-CN');
                    statusText.textContent = '数据已更新';
                }})
                .catch(error => {{
                    console.error('加载警报数据失败:', error);
                    statusText.textContent = '数据加载失败';
                }});
            
            // 加载系统状态
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {{
                    csvFilesCount.textContent = data.csv_files_count;
                }})
                .catch(error => {{
                    console.error('加载系统状态失败:', error);
                }});
        }}
        
        // 显示警报列表
        function displayAlerts(alerts) {{
            if (!alerts || alerts.length === 0) {{
                alertsTableBody.innerHTML = `
                    <tr>
                        <td colspan="6">
                            <div class="empty-state">
                                <i>📊</i>
                                <h3>暂无异常信号</h3>
                                <p>当前市场状态正常，未检测到异常信号</p>
                            </div>
                        </td>
                    </tr>
                `;
                return;
            }}
            
            let html = '';
            alerts.forEach(alert => {{
                const time = new Date(alert.latest_timestamp).toLocaleString('zh-CN');
                const fundingRateClass = alert.last_funding_rate_percent > 0.1 ? 'positive' : 'negative';
                const oiRatioClass = alert.oi_ratio >= 2.0 ? '' : 'normal';
                
                html += `
                    <tr>
                        <td>${{time}}</td>
                        <td><strong>${{alert.symbol}}</strong></td>
                        <td class="funding-rate ${{fundingRateClass}}">
                            ${{alert.last_funding_rate_percent > 0 ? '+' : ''}}${{alert.last_funding_rate_percent.toFixed(4)}}%
                        </td>
                        <td class="oi-ratio ${{oiRatioClass}}">${{alert.oi_ratio.toFixed(2)}}x</td>
                        <td>$${{alert.latest_mark_price.toLocaleString()}}</td>
                        <td>
                            <span style="background: #dc3545; color: white; padding: 5px 10px; border-radius: 15px;">
                                🚨 异常
                            </span>
                        </td>
                    </tr>
                `;
            }});
            
            alertsTableBody.innerHTML = html;
        }}
        
        // 更新统计信息
        function updateStats() {{
            fetch('/api/alerts')
                .then(response => response.json())
                .then(data => {{
                    totalAlerts.textContent = data.alerts ? data.alerts.length : 0;
                    if (data.scan_time) {{
                        const scanDate = new Date(data.scan_time);
                        lastScanTime.textContent = scanDate.toLocaleString('zh-CN');
                    }}
                }})
                .catch(error => {{
                    console.error('更新统计信息失败:', error);
                }});
        }}
        
        // 页面加载完成后初始化
        document.addEventListener('DOMContentLoaded', function() {{
            console.log('监控面板已加载');
            loadData();
            
            // 每30秒自动刷新一次
            setInterval(loadData, 30000);
        }});
    </script>
</body>
</html>
        """

def main():
    """主函数"""
    PORT = 8080
    
    # 创建服务器
    with socketserver.TCPServer(("", PORT), CryptoMonitorHandler) as httpd:
        print("🚀 启动简化版Web服务器...")
        print("📊 加密货币异常信号监控面板")
        print("="*50)
        print(f"🌐 访问地址: http://localhost:{PORT}")
        print("📡 支持基本的数据展示和扫描功能")
        print("="*50)
        print("按 Ctrl+C 停止服务器")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 服务器已停止")

if __name__ == '__main__':
    main()
