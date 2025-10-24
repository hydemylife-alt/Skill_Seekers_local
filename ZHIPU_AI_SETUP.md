# 智谱AI (Zhipu AI) 设置指南

本指南将帮助您将 Skill Seeker 项目从 Claude Code 迁移到智谱AI。

## 🚀 快速开始

### 1. 安装依赖

```bash
# 运行安装脚本
python3 install_requirements.py

# 或手动安装
pip3 install requests beautifulsoup4 openai
```

### 2. 设置智谱AI API密钥

```bash
# Linux/macOS
export ZHIPU_API_KEY=your-zhipu-api-key

# Windows
set ZHIPU_API_KEY=your-zhipu-api-key
```

### 3. 使用智谱AI增强功能

```bash
# API方式增强
python3 doc_scraper.py --config configs/react.json --enhance

# 本地方式增强
python3 enhance_skill_local.py output/react/
```

## 📋 配置说明

智谱AI使用OpenAI兼容的API，主要配置参数：

- **API端点**: `https://open.bigmodel.cn/api/coding/paas/v4`
- **模型**: `glm-4.6`
- **API密钥**: 从智谱AI平台获取

## 🔧 代码修改说明

### 主要变更

1. **enhance_skill.py**: 从Anthropic API改为智谱AI API
2. **enhance_skill_local.py**: 更新本地增强说明
3. **文档更新**: 所有Claude相关引用改为智谱AI

### API调用变更

```python
# 原来 (Anthropic)
client = anthropic.Anthropic(api_key=api_key)
message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=4096,
    temperature=0.3,
    messages=[{"role": "user", "content": prompt}]
)

# 现在 (智谱AI)
client = openai.OpenAI(
    api_key=api_key,
    base_url="https://open.bigmodel.cn/api/coding/paas/v4"
)
message = client.chat.completions.create(
    model="glm-4.6",
    max_tokens=131064,
    temperature=0.3,
    messages=[{"role": "user", "content": prompt}]
)
```

## 📖 使用示例

### 基本用法

```bash
# 1. 抓取文档
python3 doc_scraper.py --config configs/react.json

# 2. 使用智谱AI增强
python3 enhance_skill.py output/react/

# 3. 打包技能
python3 package_skill.py output/react/
```

### 高级用法

```bash
# 一步完成抓取和增强
python3 doc_scraper.py --config configs/react.json --enhance

# 使用自定义API密钥
python3 enhance_skill.py output/react/ --api-key your-api-key

# 本地增强（需要手动使用智谱AI工具）
python3 enhance_skill_local.py output/react/
```

## 🛠️ 故障排除

### 常见问题

1. **API密钥错误**
   ```
   ❌ Error: No API key provided
   ```
   解决方案：确保设置了正确的环境变量或使用 `--api-key` 参数

2. **网络连接问题**
   ```
   ❌ Error calling Zhipu AI API: Connection error
   ```
   解决方案：检查网络连接和API端点是否正确

3. **模型不可用**
   ```
   ❌ Error: Model glm-4.6 not found
   ```
   解决方案：确认智谱AI账户权限和模型可用性

### 调试模式

```bash
# 启用详细日志
python3 enhance_skill.py output/react/ --debug
```

## 📚 相关文档

- [README.md](README.md) - 项目总览
- [docs/ZHIPU_AI.md](docs/ZHIPU_AI.md) - 技术架构
- [docs/ENHANCEMENT.md](docs/ENHANCEMENT.md) - 增强功能详解
- [QUICKSTART.md](QUICKSTART.md) - 快速开始指南

## 🆘 获取帮助

如果遇到问题：

1. 检查智谱AI官方文档：https://open.bigmodel.cn/
2. 确认API密钥和权限
3. 查看项目GitHub Issues
4. 参考配置示例：`configs/zhipu_ai_example.json`

## 🎉 完成！

设置完成后，您就可以使用智谱AI来增强文档技能了。智谱AI提供了与Claude相当的质量，但使用更方便的API接口。

享受使用智谱AI创建高质量技能的体验！