# Telegram Bot 配置说明

## 📋 配置步骤

### 1. 创建Telegram Bot

1. **访问BotFather**
   - 在Telegram中搜索 `@BotFather`
   - 或者直接访问: https://t.me/botfather

2. **创建新Bot**
   - 发送 `/newbot` 命令
   - 输入Bot名称（例如：Crypto Anomaly Monitor）
   - 输入Bot用户名（必须以bot结尾，例如：crypto_anomaly_monitor_bot）

3. **获取Bot Token**
   - BotFather会返回一个Token，格式类似：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`
   - 请保存这个Token，这是您的Bot的唯一标识

### 2. 获取Chat ID

#### 方法一：使用@userinfobot
1. 在Telegram中搜索 `@userinfobot`
2. 发送任意消息给这个Bot
3. 它会返回您的Chat ID（通常是一个数字）

#### 方法二：使用@RawDataBot
1. 在Telegram中搜索 `@RawDataBot`
2. 发送任意消息
3. 查看返回的JSON数据中的 `id` 字段

#### 方法三：群组Chat ID
如果您想发送到群组：
1. 将您的Bot添加到群组
2. 在群组中发送一条消息
3. 访问：`https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. 查找 `chat` 对象中的 `id` 字段

### 3. 配置代码

1. **打开 `telegram_notifier.py` 文件**

2. **找到配置部分**：
```python
# TODO: 请替换为您的实际Bot Token和Chat ID
BOT_TOKEN = 'YOUR_BOT_TOKEN'  # 请替换为您的Bot Token
CHAT_ID = 'YOUR_CHAT_ID'      # 请替换为您的Chat ID
```

3. **替换配置**：
```python
BOT_TOKEN = '123456789:ABCdefGHIjklMNOpqrsTUVwxyz'  # 您的实际Bot Token
CHAT_ID = '987654321'  # 您的实际Chat ID
```

### 4. 测试配置

运行测试命令：
```bash
python3 telegram_notifier.py
```

如果配置正确，您应该会收到一条测试消息。

## 🔧 高级配置

### 环境变量配置（推荐）

为了安全起见，建议使用环境变量：

1. **创建 `.env` 文件**：
```bash
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

2. **修改 `telegram_notifier.py`**：
```python
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
```

3. **安装依赖**：
```bash
pip install python-dotenv
```

### 群组通知

如果您想发送到群组而不是个人：

1. 将Bot添加到群组
2. 获取群组的Chat ID（通常是负数）
3. 确保Bot有发送消息的权限

## 📱 消息格式

系统支持HTML格式的消息，包括：

- **粗体**: `<b>文本</b>`
- **斜体**: `<i>文本</i>`
- **代码**: `<code>代码</code>`
- **换行**: `\n`

### 异常警报消息示例

```
🚨 异常信号警报

📊 交易对: BTCUSDT
⏰ 时间: 2025-08-18 00:13:20
💰 标记价格: $118,156.00

📈 关键指标:
• 资金费率: 0.2000%
• 最近3次OI均值: 350,000.00
• 最近10次OI均值: 168,420.00
• OI比率: 2.08

🔍 触发条件:
• 资金费率条件: ✓
• OI比率条件: ✓

⚠️ 注意: 请谨慎分析，这可能是市场异常信号
```

## 🔒 安全注意事项

1. **保护Bot Token**：
   - 不要将Token提交到公共代码仓库
   - 使用环境变量或配置文件存储
   - 定期更换Token

2. **限制访问**：
   - 只将Bot添加到您信任的群组
   - 定期检查Bot的权限设置

3. **监控使用**：
   - 定期检查Bot的发送记录
   - 设置合理的发送频率限制

## 🚨 故障排除

### 常见问题

1. **"Bot was blocked by the user"**
   - 用户阻止了Bot
   - 需要用户重新启动Bot

2. **"Chat not found"**
   - Chat ID不正确
   - Bot没有权限访问该聊天

3. **"Unauthorized"**
   - Bot Token不正确
   - 检查Token是否完整且正确

4. **"Forbidden"**
   - Bot没有发送消息的权限
   - 检查群组权限设置

### 调试方法

1. **检查Bot状态**：
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getMe
   ```

2. **获取更新**：
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```

3. **测试发送**：
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/sendMessage?chat_id=<CHAT_ID>&text=test
   ```

## 📞 支持

如果遇到问题，请检查：

1. Bot Token是否正确
2. Chat ID是否正确
3. 网络连接是否正常
4. Bot是否有发送消息的权限

更多信息请参考：[Telegram Bot API 文档](https://core.telegram.org/bots/api)
