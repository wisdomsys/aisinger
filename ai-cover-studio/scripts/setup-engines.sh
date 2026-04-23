# ===========================
# AI Cover Studio - 引擎初始化脚本
# ===========================
# 使用方法: bash scripts/setup-engines.sh
# 此脚本会自动克隆三个 AI 引擎项目到 engines/ 目录

#!/bin/bash
set -e

ENGINES_DIR="$(dirname "$0")/../engines"
mkdir -p "$ENGINES_DIR"

echo "🚀 开始初始化 AI 翻唱引擎..."
echo ""

# ==================== AICoverGen ====================
if [ ! -d "$ENGINES_DIR/AICoverGen" ]; then
    echo "📥 克隆 AICoverGen..."
    git clone https://github.com/SociallyIneptWeeb/AICoverGen.git "$ENGINES_DIR/AICoverGen"
    echo "✅ AICoverGen 克隆完成"
else
    echo "✅ AICoverGen 已存在，跳过"
fi

# ==================== RVC ====================
if [ ! -d "$ENGINES_DIR/RVC" ]; then
    echo "📥 克隆 RVC (Retrieval-based-Voice-Conversion-WebUI)..."
    git clone https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI.git "$ENGINES_DIR/RVC"
    echo "✅ RVC 克隆完成"
else
    echo "✅ RVC 已存在，跳过"
fi

# ==================== OpenVoice ====================
if [ ! -d "$ENGINES_DIR/OpenVoice" ]; then
    echo "📥 克隆 OpenVoice..."
    git clone https://github.com/myshell-ai/OpenVoice.git "$ENGINES_DIR/OpenVoice"
    echo "✅ OpenVoice 克隆完成"
else
    echo "✅ OpenVoice 已存在，跳过"
fi

echo ""
echo "🎉 所有引擎初始化完成！"
echo ""
echo "⚠️  后续步骤："
echo "1. 下载模型权重到 models/ 目录"
echo "   - AICoverGen: 将 RVC 模型放入 models/rvc_models/"
echo "   - RVC: 将训练好的 .pth 和 .index 文件放入 models/rvc/"
echo "   - OpenVoice: 下载 checkpoints_v2 到 models/openvoice/"
echo ""
echo "2. 启动服务: docker-compose up -d"
