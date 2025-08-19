#!/bin/bash

# 🚀 加密货币异常信号监控系统 - 自动化部署脚本
# 此脚本将帮助您自动完成GitHub上传和Render.com部署准备

set -e  # 遇到错误时退出

echo "🚀 开始自动化部署流程..."
echo "=================================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 检查必要的工具
check_requirements() {
    echo "🔍 检查部署要求..."
    
    # 检查Git
    if ! command -v git &> /dev/null; then
        echo -e "${RED}❌ Git未安装，请先安装Git${NC}"
        exit 1
    fi
    
    # 检查Docker
    if ! command -v docker &> /dev/null; then
        echo -e "${YELLOW}⚠️  Docker未安装，但这不是必需的（Render会自动构建）${NC}"
    fi
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}❌ Python3未安装${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ 所有要求检查通过${NC}"
}

# 验证项目文件
validate_project() {
    echo "📋 验证项目文件..."
    
    required_files=(
        "requirements.txt"
        "Dockerfile"
        "run.sh"
        "main.py"
        "server.py"
        "templates/index.html"
    )
    
    missing_files=()
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            missing_files+=("$file")
        fi
    done
    
    if [ ${#missing_files[@]} -ne 0 ]; then
        echo -e "${RED}❌ 缺少以下文件:${NC}"
        for file in "${missing_files[@]}"; do
            echo "   - $file"
        done
        exit 1
    fi
    
    echo -e "${GREEN}✅ 所有必需文件都存在${NC}"
}

# 准备Git仓库
prepare_git() {
    echo "📦 准备Git仓库..."
    
    # 检查是否已经是Git仓库
    if [ ! -d ".git" ]; then
        echo "初始化Git仓库..."
        git init
    fi
    
    # 添加所有文件
    echo "添加文件到Git..."
    git add .
    
    # 检查是否有更改
    if git diff --cached --quiet; then
        echo -e "${YELLOW}⚠️  没有新的更改需要提交${NC}"
        return
    fi
    
    # 提交更改
    echo "提交更改..."
    git commit -m "🚀 加密货币异常信号监控系统 - 自动部署 $(date '+%Y-%m-%d %H:%M:%S')"
    
    echo -e "${GREEN}✅ Git仓库准备完成${NC}"
}

# 创建GitHub仓库（如果不存在）
create_github_repo() {
    echo "🌐 准备GitHub仓库..."
    
    # 检查是否已配置远程仓库
    if git remote get-url origin &> /dev/null; then
        echo -e "${GREEN}✅ 已配置GitHub远程仓库${NC}"
        return
    fi
    
    echo -e "${YELLOW}⚠️  需要手动创建GitHub仓库${NC}"
    echo "请按照以下步骤操作："
    echo "1. 访问 https://github.com/new"
    echo "2. 创建新仓库（建议名称: crypto-monitor）"
    echo "3. 确保仓库为公开（Public）"
    echo "4. 不要初始化README、.gitignore或license"
    echo ""
    echo "创建完成后，运行以下命令："
    echo "git remote add origin https://github.com/你的用户名/你的仓库名.git"
    echo "git branch -M main"
    echo "git push -u origin main"
}

# 推送代码到GitHub
push_to_github() {
    echo "📤 推送代码到GitHub..."
    
    # 检查是否有远程仓库
    if ! git remote get-url origin &> /dev/null; then
        echo -e "${RED}❌ 未配置GitHub远程仓库${NC}"
        echo "请先运行: git remote add origin https://github.com/你的用户名/你的仓库名.git"
        exit 1
    fi
    
    # 设置主分支
    git branch -M main
    
    # 推送到GitHub
    echo "推送代码..."
    if git push -u origin main; then
        echo -e "${GREEN}✅ 代码已成功推送到GitHub${NC}"
    else
        echo -e "${RED}❌ 推送失败，请检查网络连接和仓库权限${NC}"
        exit 1
    fi
}

# 生成部署指南
generate_deployment_guide() {
    echo "📖 生成部署指南..."
    
    cat > DEPLOYMENT_STEPS.md << 'EOF'
# 🚀 快速部署指南

## 步骤1: 访问Render.com
1. 打开 https://render.com
2. 使用GitHub账号登录

## 步骤2: 创建Web Service
1. 点击 "New +" 按钮
2. 选择 "Web Service"
3. 点击 "Connect" 连接到您的GitHub仓库
4. 选择刚创建的仓库

## 步骤3: 配置服务
- **名称**: crypto-monitor
- **环境**: Docker
- **地区**: 选择离您最近的地区
- **分支**: main
- **根目录**: / (留空)
- **构建命令**: (留空)
- **启动命令**: ./run.sh

## 步骤4: 高级设置
1. 点击 "Advanced"
2. 设置环境变量:
   ```
   PYTHONUNBUFFERED=1
   ```
3. Health Check Path: /

## 步骤5: 部署
1. 点击 "Create Web Service"
2. 等待构建完成（5-10分钟）
3. 获取您的应用URL

## 部署完成后
- 访问您的应用URL
- 验证Web界面是否正常显示
- 检查实时数据更新功能

## 故障排除
如果遇到问题，请检查：
1. GitHub仓库是否为公开
2. 所有必需文件是否已上传
3. Render构建日志中的错误信息
EOF

    echo -e "${GREEN}✅ 部署指南已生成: DEPLOYMENT_STEPS.md${NC}"
}

# 显示部署状态
show_deployment_status() {
    echo ""
    echo "=================================================="
    echo -e "${GREEN}🎉 自动化部署准备完成！${NC}"
    echo "=================================================="
    echo ""
    echo "📋 下一步操作："
    echo "1. 按照 DEPLOYMENT_STEPS.md 中的步骤在Render.com创建服务"
    echo "2. 等待构建完成"
    echo "3. 访问您的应用URL"
    echo ""
    echo "🔗 有用的链接："
    echo "- Render.com: https://render.com"
    echo "- GitHub: https://github.com"
    echo "- 项目文档: README.md"
    echo ""
    echo -e "${BLUE}💡 提示：如果遇到问题，请查看部署日志${NC}"
}

# 主函数
main() {
    echo -e "${BLUE}🚀 加密货币异常信号监控系统 - 自动化部署${NC}"
    echo "=================================================="
    
    check_requirements
    validate_project
    prepare_git
    create_github_repo
    push_to_github
    generate_deployment_guide
    show_deployment_status
}

# 运行主函数
main "$@"
