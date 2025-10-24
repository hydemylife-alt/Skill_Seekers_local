# LLM提供商配置指南

本指南介绍如何使用Skill Seeker的通用API配置系统，支持多种LLM服务。

## 🚀 快速开始

### 1. 查看可用的LLM提供商

```bash
python enhance_skill.py --list-providers
```

### 2. 设置API密钥

根据选择的提供商，设置相应的环境变量：

```bash
# 智谱AI
export ZHIPU_API_KEY=your-zhipu-api-key

# Anthropic Claude
export ANTHROPIC_API_KEY=sk-ant-...

# OpenAI
export OPENAI_API_KEY=sk-...

# Azure OpenAI
export AZURE_OPENAI_API_KEY=your-azure-api-key

# DeepSeek
export DEEPSEEK_API_KEY=your-deepseek-api-key

# Moonshot AI
export MOONSHOT_API_KEY=your-moonshot-api-key

# 阿里云通义千问
export DASHSCOPE_API_KEY=your-dashscope-api-key

# 自定义API
export CUSTOM_API_KEY=your-custom-api-key
```

### 3. 使用指定的LLM提供商

```bash
# 使用智谱AI（默认）
python enhance_skill.py output/react/

# 使用OpenAI
python enhance_skill.py output/react/ --provider openai

# 使用Anthropic Claude
python enhance_skill.py output/react/ --provider anthropic

# 使用DeepSeek
python enhance_skill.py output/react/ --provider deepseek
```

## 📋 支持的LLM提供商

| 提供商 | 模型 | API端点 | 环境变量 |
|--------|------|---------|----------|
| zhipu | glm-4.6 | https://open.bigmodel.cn/api/coding/paas/v4 | ZHIPU_API_KEY |
| anthropic | claude-sonnet-4-20250514 | https://api.anthropic.com | ANTHROPIC_API_KEY |
| openai | gpt-4o | https://api.openai.com/v1 | OPENAI_API_KEY |
| azure_openai | gpt-4 | https://your-resource.openai.azure.com | AZURE_OPENAI_API_KEY |
| deepseek | deepseek-chat | https://api.deepseek.com | DEEPSEEK_API_KEY |
| moonshot | moonshot-v1-8k | https://api.moonshot.cn/v1 | MOONSHOT_API_KEY |
| qwen | qwen-turbo | https://dashscope.aliyuncs.com/compatible-mode/v1 | DASHSCOPE_API_KEY |
| custom | your-model | https://your-custom-api.com/v1 | CUSTOM_API_KEY |

## 🔧 自定义配置

### 1. 修改api_config.json

编辑 `api_config.json` 文件来自定义提供商配置：

```json
{
  "default_provider": "zhipu",
  "providers": {
    "zhipu": {
      "name": "智谱AI",
      "api_base": "https://open.bigmodel.cn/api/coding/paas/v4",
      "model": "glm-4.6",
      "api_key_env": "ZHIPU_API_KEY",
      "max_tokens": 4096,
      "temperature": 0.3,
      "supports_streaming": true,
      "description": "智谱AI GLM-4.6模型"
    }
  }
}
```

### 2. 添加自定义提供商

```json
{
  "providers": {
    "my_custom_provider": {
      "name": "我的自定义API",
      "api_base": "https://my-api.com/v1",
      "model": "my-model",
      "api_key_env": "MY_API_KEY",
      "max_tokens": 4096,
      "temperature": 0.3,
      "supports_streaming": true,
      "description": "我的自定义LLM服务"
    }
  }
}
```

### 3. 使用自定义配置文件

```bash
python enhance_skill.py output/react/ --config my_api_config.json
```

## 🎯 使用示例

### 1. 基本使用

```bash
# 使用默认提供商（智谱AI）
python enhance_skill.py output/react/

# 指定提供商
python enhance_skill.py output/react/ --provider openai

# 指定API密钥
python enhance_skill.py output/react/ --provider openai --api-key sk-...

# 使用自定义配置文件
python enhance_skill.py output/react/ --config my_config.json
```

### 2. 与doc_scraper.py集成使用

```bash
# 使用智谱AI增强
python doc_scraper.py --config configs/react.json --enhance

# 使用OpenAI增强
python doc_scraper.py --config configs/react.json --enhance --provider openai

# 使用自定义API密钥
python doc_scraper.py --config configs/react.json --enhance --provider openai --api-key sk-...
```

### 3. 测试配置

```bash
# 干运行模式（不调用API）
python enhance_skill.py output/react/ --provider openai --dry-run

# 查看所有可用提供商
python enhance_skill.py --list-providers
```

## 🛠️ 配置参数说明

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| name | 字符串 | 是 | 提供商显示名称 |
| api_base | 字符串 | 是 | API基础URL |
| model | 字符串 | 是 | 模型名称 |
| api_key_env | 字符串 | 是 | API密钥环境变量名 |
| max_tokens | 整数 | 否 | 最大生成令牌数（默认4096） |
| temperature | 浮点数 | 否 | 生成温度（默认0.3） |
| supports_streaming | 布尔值 | 否 | 是否支持流式输出（默认true） |
| description | 字符串 | 否 | 提供商描述 |
| extra_params | 对象 | 否 | 额外参数（如Azure的api_version） |

## 📝 最佳实践

1. **API密钥安全**：使用环境变量存储API密钥，不要在代码中硬编码
2. **模型选择**：根据任务复杂度选择合适的模型
3. **令牌限制**：注意不同模型的令牌限制，适当调整max_tokens
4. **温度设置**：创造性任务使用较高温度（0.7-0.9），确定性任务使用较低温度（0.1-0.3）
5. **错误处理**：在使用API时添加适当的错误处理和重试机制

## 🆘 故障排除

### 常见问题

1. **API密钥错误**
   ```
   ❌ Error: 未找到API密钥
   ```
   解决方案：确保设置了正确的环境变量

2. **提供商不支持**
   ```
   ❌ Error: 不支持的提供商
   ```
   解决方案：检查提供商名称是否正确，或添加自定义配置

3. **API调用失败**
   ```
   ❌ Error: 调用API时出错
   ```
   解决方案：检查API密钥、网络连接和API端点是否正确

### 调试模式

```bash
# 启用详细日志
python enhance_skill.py output/react/ --provider openai --debug
```

## 📚 相关文档

- [README.md](README.md) - 项目总览
- [ZHIPU_AI_SETUP.md](ZHIPU_AI_SETUP.md) - 智谱AI设置指南
- [docs/ENHANCEMENT.md](docs/ENHANCEMENT.md) - 增强功能详解

享受使用多种LLM服务创建高质量技能的体验！