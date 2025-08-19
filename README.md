# 加密货币市场监控脚本

这是一个用于监控币安（Binance）USDT本位永续合约市场数据的Python脚本。

## 🆕 新功能

- **批量数据获取**: 自动获取所有USDT本位永续合约交易对数据
- **CSV数据存储**: 将数据自动保存到CSV文件，支持历史数据追踪
- **智能文件管理**: 自动创建数据目录和CSV文件，包含时间戳
- **异常信号检测**: 基于资金费率和持仓量变化检测市场异常
- **错误处理**: 完善的错误处理和重试机制

## 功能特性

- **实时数据获取**: 从币安期货API获取最新的市场数据
- **多交易对支持**: 支持所有USDT本位永续合约交易对
- **CSV数据存储**: 将数据自动保存到CSV文件，支持历史数据追踪
- **智能文件管理**: 自动创建数据目录和CSV文件，包含时间戳
- **异常信号检测**: 基于资金费率和持仓量变化检测市场异常
- **Web监控面板**: 实时Web界面，支持Socket.IO实时更新
- **Telegram通知**: 支持Telegram Bot发送警报消息
- **错误处理**: 完善的错误处理和重试机制

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 运行扩展版监控脚本（推荐）

```bash
python crypto_monitor_extended.py
```

这将启动交互式菜单，您可以选择：
- 获取单个交易对数据
- 获取所有USDT本位永续合约数据并保存到CSV
- 获取所有数据（不保存到CSV）

### 2. 运行演示脚本

```bash
python demo_extended.py
```

这将演示所有功能，使用模拟数据验证代码逻辑。

### 3. 运行原始监控脚本

```bash
python crypto_monitor.py
```

这将获取BTCUSDT、ETHUSDT和BNBUSDT的市场数据。

### 4. 运行异常检测器

```bash
python anomaly_detector.py
```

这将启动异常信号检测器，可以检测单个交易对或扫描所有交易对的异常信号。

### 5. 测试异常检测功能

```bash
python test_anomaly_detector.py
```

这将测试异常检测功能，使用模拟数据验证检测逻辑。

### 6. 测试Telegram通知功能

```bash
python telegram_notifier_simple.py
```

这将测试Telegram通知功能（需要先配置Bot Token和Chat ID）。

### 7. 启动Web监控面板

```bash
python server.py
```

这将启动Flask Web服务器，提供实时监控界面。
访问地址：http://localhost:5001

### 8. 测试特定函数

```bash
python test_funding_data.py
```

这将专门测试 `get_funding_data` 函数，获取BTCUSDT数据并打印结果。

### 3. 在代码中使用

```python
from crypto_monitor import get_funding_data

# 获取BTCUSDT数据
btc_data = get_funding_data('BTCUSDT')
print(btc_data)

# 获取其他交易对数据
eth_data = get_funding_data('ETHUSDT')
print(eth_data)
```

## API说明

### get_funding_data(symbol)

获取指定交易对的永续合约关键指标。

### get_all_usdt_futures_symbols()

获取所有USDT本位永续合约交易对列表。

### fetch_all_symbols_data()

获取所有USDT本位永续合约数据并保存到CSV文件。

### save_data_to_csv(data, data_dir)

将市场数据保存到对应的CSV文件，自动添加时间戳。

### check_for_anomaly(symbol)

检测指定交易对的异常信号，基于资金费率和持仓量变化。

### get_anomaly_details(symbol)

获取异常检测的详细信息，包括所有计算指标和触发条件。

### send_telegram_alert(message)

发送Telegram警报消息。

### send_anomaly_alert(symbol, details)

发送异常信号警报，包含详细的市场数据。

### send_summary_alert(results)

发送异常检测总结报告。

**参数:**
- `symbol` (str): 交易对名称，例如 'BTCUSDT'

**返回值:**
包含以下字段的字典：
- `symbol`: 交易对名称
- `markPrice`: 标记价格
- `indexPrice`: 指数价格
- `lastFundingRate`: 最新资金费率
- `openInterest`: 持仓量（单位为基础资产）

**示例:**
```python
{
  "symbol": "BTCUSDT",
  "markPrice": 43250.50,
  "indexPrice": 43245.30,
  "lastFundingRate": 0.0001,
  "openInterest": 123456.78
}
```

## 注意事项

1. 本脚本使用币安公共API，无需API密钥
2. 请遵守币安的API使用限制
3. 建议在请求之间添加适当的延迟以避免触发频率限制
4. 所有价格数据以USDT计价
5. 持仓量单位为基础资产（如BTC、ETH等）

## 错误处理

脚本包含完善的错误处理机制：
- 网络请求异常
- 数据解析错误
- API响应错误

当出现错误时，函数会返回包含错误信息的字典，而不会导致程序崩溃。

## 数据存储

脚本会自动创建 `data/` 目录，并为每个交易对创建对应的CSV文件：

```
data/
├── BTCUSDT.csv
├── ETHUSDT.csv
├── BNBUSDT.csv
└── ...
```

每个CSV文件包含以下字段：
- `timestamp`: 数据获取时间
- `symbol`: 交易对名称
- `markPrice`: 标记价格
- `indexPrice`: 指数价格
- `lastFundingRate`: 最新资金费率
- `openInterest`: 持仓量

## 异常检测逻辑

### 触发条件

异常信号检测基于以下两个条件：

1. **资金费率条件**: 资金费率的绝对值 > 0.001 (即 >0.1% 或 <-0.1%)
2. **持仓量条件**: 最近3次的OI均值 ≥ 最近10次的OI均值的2倍

同时满足两个条件时，触发异常警报。

### 数据要求

- CSV文件中至少需要10条数据记录
- 数据按时间戳排序（最新的在前）
- 包含资金费率和持仓量数据

## Telegram通知

### 配置步骤

1. **创建Telegram Bot**：
   - 访问 @BotFather 创建机器人
   - 获取Bot Token

2. **获取Chat ID**：
   - 使用 @userinfobot 获取您的Chat ID

3. **配置代码**：
   - 更新 `telegram_notifier_simple.py` 中的 `BOT_TOKEN` 和 `CHAT_ID`

详细配置说明请参考：`Telegram配置说明.md`

### 消息格式

系统支持HTML格式的消息，包括：
- 粗体、斜体、代码格式
- 表情符号和换行
- 结构化的异常警报信息

## 技术栈

- Python 3.7+
- requests库（用于HTTP请求）
- pandas库（用于数据处理）
- numpy库（用于数值计算）
- 币安期货API
- Telegram Bot API
