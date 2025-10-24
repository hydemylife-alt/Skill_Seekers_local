#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用LLM客户端管理器
支持多种LLM服务的统一接口
"""

import os
import json
import sys
from typing import Dict, Any, Optional
from pathlib import Path

try:
    import openai
except ImportError:
    print("❌ Error: openai package not installed")
    print("Install with: pip3 install openai")
    sys.exit(1)


class LLMClientManager:
    """LLM客户端管理器，支持多种LLM服务"""
    
    def __init__(self, config_path: str = "api_config.json"):
        """
        初始化LLM客户端管理器
        
        Args:
            config_path: API配置文件路径
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        # 支持简化的配置格式
        if "providers" in self.config:
            # 旧格式：使用 providers 结构
            self.default_provider = self.config.get("default_provider", "zhipu")
            self.providers = self.config.get("providers", {})
        else:
            # 新格式：直接使用配置
            self.default_provider = "default"
            self.providers = {"default": self.config}
        
    def _load_config(self) -> Dict[str, Any]:
        """加载API配置文件"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"API配置文件不存在: {self.config_path}")
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"API配置文件格式错误: {e}")
    
    def get_provider_info(self, provider_name: Optional[str] = None) -> Dict[str, Any]:
        """
        获取指定提供商的配置信息
        
        Args:
            provider_name: 提供商名称，如果为None则使用默认提供商
            
        Returns:
            提供商配置信息
        """
        if provider_name is None:
            provider_name = self.default_provider
            
        if provider_name not in self.providers:
            raise ValueError(f"不支持的提供商: {provider_name}")
            
        provider_info = self.providers[provider_name]
        
        # 确保有必需的字段
        if "name" not in provider_info:
            provider_info["name"] = provider_name
        if "api_key_env" not in provider_info:
            provider_info["api_key_env"] = "API_KEY"
            
        return provider_info
    
    def get_client(self, provider_name: Optional[str] = None, api_key: Optional[str] = None):
        """
        获取指定提供商的客户端
        
        Args:
            provider_name: 提供商名称，如果为None则使用默认提供商
            api_key: API密钥，如果为None则从环境变量获取
            
        Returns:
            LLM客户端实例
        """
        provider_info = self.get_provider_info(provider_name)
        api_base = provider_info["api_base"]
        model = provider_info["model"]
        
        # 获取API密钥
        if api_key is None:
            # 首先尝试从配置文件中获取
            if "api_key" in provider_info:
                api_key = provider_info["api_key"]
            
            # 如果配置文件中没有，尝试从环境变量获取
            if not api_key and "api_key_env" in provider_info:
                api_key_env = provider_info["api_key_env"]
                api_key = os.environ.get(api_key_env)
            
        if not api_key:
            raise ValueError(
                f"未找到API密钥。请设置环境变量 {provider_info.get('api_key_env', 'N/A')} "
                f"或在配置文件中设置 api_key 字段 "
                f"或使用 --api-key 参数提供"
            )
        
        # 创建客户端
        if provider_name == "anthropic":
            # Anthropic使用专门的客户端
            try:
                import anthropic
                return anthropic.Anthropic(api_key=api_key)
            except ImportError:
                raise ImportError("使用Anthropic需要安装anthropic包: pip3 install anthropic")
        else:
            # 其他提供商使用OpenAI兼容接口
            return openai.OpenAI(
                api_key=api_key,
                base_url=api_base
            )
    
    def enhance_with_provider(self, provider_name: Optional[str] = None, api_key: Optional[str] = None,
                            prompt: str = "", **kwargs) -> str:
        """
        使用指定提供商增强文本
        
        Args:
            provider_name: 提供商名称
            api_key: API密钥
            prompt: 提示文本
            **kwargs: 其他参数
            
        Returns:
            增强后的文本
        """
        provider_info = self.get_provider_info(provider_name)
        client = self.get_client(provider_name, api_key)
        model = provider_info["model"]
        
        # 使用官方默认值，不从配置文件读取
        max_tokens = kwargs.get("max_tokens", 4096)
        temperature = kwargs.get("temperature", 0.3)
        
        try:
            if provider_name == "anthropic":
                # Anthropic API调用
                message = client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.content[0].text
            else:
                # OpenAI兼容API调用
                message = client.chat.completions.create(
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.choices[0].message.content
        except Exception as e:
            provider_name = provider_name or self.default_provider
            raise RuntimeError(f"调用 {provider_name} API 时出错: {e}")
    
    def list_providers(self) -> Dict[str, str]:
        """
        列出所有可用的提供商
        
        Returns:
            提供商名称和描述的字典
        """
        return {
            name: info.get("description", info.get("name", name))
            for name, info in self.providers.items()
        }
    
    def validate_provider(self, provider_name: str) -> bool:
        """
        验证提供商是否可用
        
        Args:
            provider_name: 提供商名称
            
        Returns:
            是否可用
        """
        return provider_name in self.providers


def create_llm_client(provider_name: Optional[str] = None, api_key: Optional[str] = None,
                     config_path: str = "api_config.json"):
    """
    创建LLM客户端的便捷函数
    
    Args:
        provider_name: 提供商名称
        api_key: API密钥
        config_path: 配置文件路径
        
    Returns:
        LLM客户端实例
    """
    manager = LLMClientManager(config_path)
    return manager.get_client(provider_name, api_key)


def enhance_text_with_llm(prompt: str, provider_name: Optional[str] = None, 
                          api_key: Optional[str] = None, config_path: str = "api_config.json",
                          **kwargs) -> str:
    """
    使用LLM增强文本的便捷函数
    
    Args:
        prompt: 提示文本
        provider_name: 提供商名称
        api_key: API密钥
        config_path: 配置文件路径
        **kwargs: 其他参数
        
    Returns:
        增强后的文本
    """
    manager = LLMClientManager(config_path)
    return manager.enhance_with_provider(provider_name, api_key, prompt, **kwargs)


if __name__ == "__main__":
    # 测试代码
    try:
        manager = LLMClientManager()
        print("可用的LLM提供商:")
        for name, desc in manager.list_providers().items():
            print(f"  - {name}: {desc}")
        
        print(f"\n默认提供商: {manager.default_provider}")
        default_info = manager.get_provider_info()
        print(f"默认模型: {default_info['model']}")
        print(f"默认API端点: {default_info['api_base']}")
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)