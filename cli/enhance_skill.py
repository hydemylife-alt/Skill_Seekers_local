#!/usr/bin/env python3
"""
SKILL.md Enhancement Script
Uses LLM API to improve SKILL.md by analyzing reference documentation.

Usage:
<<<<<<< Updated upstream:cli/enhance_skill.py
    python3 cli/enhance_skill.py output/steam-inventory/
    python3 cli/enhance_skill.py output/react/
    python3 cli/enhance_skill.py output/godot/ --api-key YOUR_API_KEY
=======
    python3 enhance_skill.py output/steam-inventory/
    python3 enhance_skill.py output/react/
    python3 enhance_skill.py output/godot/ --api-key YOUR_API_KEY
    python3 enhance_skill.py output/react/ --provider zhipu
>>>>>>> Stashed changes:enhance_skill.py
"""

import os
import sys
import json
import argparse
from pathlib import Path

# 导入通用LLM客户端
try:
    from llm_client import LLMClientManager
except ImportError:
    print("Error: llm_client module not found")
    print("Make sure llm_client.py is in the same directory")
    sys.exit(1)


class SkillEnhancer:
    def __init__(self, skill_dir, api_key=None, provider=None, config_path="api_config.json"):
        self.skill_dir = Path(skill_dir)
        self.references_dir = self.skill_dir / "references"
        self.skill_md_path = self.skill_dir / "SKILL.md"
        
        # 初始化LLM客户端管理器
        try:
            self.llm_manager = LLMClientManager(config_path)
            self.provider = provider or self.llm_manager.default_provider
            self.api_key = api_key
        except Exception as e:
            raise ValueError(f"Failed to initialize LLM client: {e}")

    def read_reference_files(self, max_chars=100000):
        """Read reference files with size limit"""
        references = {}

        if not self.references_dir.exists():
            print(f"No references directory found at {self.references_dir}")
            return references

        total_chars = 0
        for ref_file in sorted(self.references_dir.glob("*.md")):
            if ref_file.name == "index.md":
                continue

            content = ref_file.read_text(encoding='utf-8')

            # Limit size per file
            if len(content) > 40000:
                content = content[:40000] + "\n\n[Content truncated...]"

            references[ref_file.name] = content
            total_chars += len(content)

            # Stop if we've read enough
            if total_chars > max_chars:
                print(f"  Limiting input to {max_chars:,} characters")
                break

        return references

    def read_current_skill_md(self):
        """Read existing SKILL.md"""
        if not self.skill_md_path.exists():
            return None
        return self.skill_md_path.read_text(encoding='utf-8')

    def enhance_skill_md(self, references, current_skill_md):
        """Use LLM to enhance SKILL.md"""

        # Build prompt
        prompt = self._build_enhancement_prompt(references, current_skill_md)

        provider_info = self.llm_manager.get_provider_info(self.provider)
        print(f"\nAsking {provider_info['name']} to enhance SKILL.md...")
        print(f"   Model: {provider_info['model']}")
        print(f"   Input: {len(prompt):,} characters")

        try:
            enhanced_content = self.llm_manager.enhance_with_provider(
                provider_name=self.provider,
                api_key=self.api_key,
                prompt=prompt
            )
            return enhanced_content

        except Exception as e:
            print(f"Error calling {provider_info['name']} API: {e}")
            return None

    def _build_enhancement_prompt(self, references, current_skill_md):
        """Build the prompt for LLM"""

        # Extract skill name and description
        skill_name = self.skill_dir.name

        prompt = f"""You are enhancing a skill's SKILL.md file. This skill is about: {skill_name}

I've scraped documentation and organized it into reference files. Your job is to create an EXCELLENT SKILL.md that will help use this documentation effectively.

CURRENT SKILL.MD:
{'```markdown' if current_skill_md else '(none - create from scratch)'}
{current_skill_md or 'No existing SKILL.md'}
{'```' if current_skill_md else ''}

REFERENCE DOCUMENTATION:
"""

        for filename, content in references.items():
            prompt += f"\n\n## {filename}\n```markdown\n{content[:30000]}\n```\n"

        prompt += """

YOUR TASK:
Create an enhanced SKILL.md that includes:

1. **Clear "When to Use This Skill" section** - Be specific about trigger conditions
2. **Excellent Quick Reference section** - Extract 5-10 of the BEST, most practical code examples from the reference docs
   - Choose SHORT, clear examples that demonstrate common tasks
   - Include both simple and intermediate examples
   - Annotate examples with clear descriptions
   - Use proper language tags (cpp, python, javascript, json, etc.)
3. **Detailed Reference Files description** - Explain what's in each reference file
4. **Practical "Working with This Skill" section** - Give users clear guidance on how to navigate the skill
5. **Key Concepts section** (if applicable) - Explain core concepts
6. **Keep the frontmatter** (---\nname: ...\n---) intact

IMPORTANT:
- Extract REAL examples from the reference docs, don't make them up
- Prioritize SHORT, clear examples (5-20 lines max)
- Make it actionable and practical
- Don't be too verbose - be concise but useful
- Maintain the markdown structure for skills
- Keep code examples properly formatted with language tags

OUTPUT:
Return ONLY the complete SKILL.md content, starting with the frontmatter (---).
"""

        return prompt

    def save_enhanced_skill_md(self, content):
        """Save the enhanced SKILL.md"""
        # Backup original
        if self.skill_md_path.exists():
            backup_path = self.skill_md_path.with_suffix('.md.backup')
            if backup_path.exists():
                backup_path.unlink()  # Remove existing backup
            self.skill_md_path.rename(backup_path)
            print(f"  Backed up original to: {backup_path.name}")

        # Save enhanced version
        self.skill_md_path.write_text(content, encoding='utf-8')
        print(f"  Saved enhanced SKILL.md")

    def run(self):
        """Main enhancement workflow"""
        provider_info = self.llm_manager.get_provider_info(self.provider)
        print(f"\n{'='*60}")
        print(f"ENHANCING SKILL: {self.skill_dir.name}")
        print(f"Provider: {provider_info['name']} ({provider_info['model']})")
        print(f"{'='*60}\n")

        # Read reference files
        print("Reading reference documentation...")
        references = self.read_reference_files()

        if not references:
            print("No reference files found to analyze")
            return False

        print(f"  Read {len(references)} reference files")
        total_size = sum(len(c) for c in references.values())
        print(f"  Total size: {total_size:,} characters\n")

        # Read current SKILL.md
        current_skill_md = self.read_current_skill_md()
        if current_skill_md:
            print(f"  Found existing SKILL.md ({len(current_skill_md)} chars)")
        else:
            print(f"  No existing SKILL.md, will create new one")

        # Enhance with Claude
        enhanced = self.enhance_skill_md(references, current_skill_md)

        if not enhanced:
            print("Enhancement failed")
            return False

        print(f"  Generated enhanced SKILL.md ({len(enhanced)} chars)\n")

        # Save
        print("Saving enhanced SKILL.md...")
        self.save_enhanced_skill_md(enhanced)

        print(f"\nEnhancement complete!")
        print(f"\nNext steps:")
        print(f"  1. Review: {self.skill_md_path}")
        print(f"  2. If you don't like it, restore backup: {self.skill_md_path.with_suffix('.md.backup')}")
        print(f"  3. Package your skill:")
        print(f"     python3 cli/package_skill.py {self.skill_dir}/")

        return True


def main():
    parser = argparse.ArgumentParser(
        description='Enhance SKILL.md using Zhipu AI API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
<<<<<<< Updated upstream:cli/enhance_skill.py
  # Using ANTHROPIC_API_KEY environment variable
  export ANTHROPIC_API_KEY=sk-ant-...
  python3 cli/enhance_skill.py output/steam-inventory/

  # Providing API key directly
  python3 cli/enhance_skill.py output/react/ --api-key sk-ant-...
=======
  # Using ZHIPU_API_KEY environment variable
  export ZHIPU_API_KEY=your-zhipu-api-key
  python3 enhance_skill.py output/steam-inventory/

  # Providing API key directly
  python3 enhance_skill.py output/react/ --api-key your-zhipu-api-key
>>>>>>> Stashed changes:enhance_skill.py

  # Show what would be done (dry run)
  python3 cli/enhance_skill.py output/godot/ --dry-run
"""
    )

    parser.add_argument('skill_dir', type=str, nargs='?',
                       help='Path to skill directory (e.g., output/steam-inventory/)')
    parser.add_argument('--provider', type=str,
                       help='LLM provider to use (zhipu, anthropic, openai, etc.)')
    parser.add_argument('--api-key', type=str,
                       help='API key (or set appropriate environment variable)')
    parser.add_argument('--config', type=str, default='api_config.json',
                       help='Path to API configuration file (default: api_config.json)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be done without calling API')
    parser.add_argument('--list-providers', action='store_true',
                       help='List all available LLM providers')

    args = parser.parse_args()

    # List providers mode
    if args.list_providers:
        try:
            manager = LLMClientManager(args.config)
            print("Available LLM providers:")
            for name, desc in manager.list_providers().items():
                default = " (default)" if name == manager.default_provider else ""
                print(f"  - {name}{default}: {desc}")
        except Exception as e:
            print(f"Error loading providers: {e}")
        return

    # Check if skill_dir is provided (required unless listing providers)
    if not args.skill_dir:
        print("Error: skill_dir is required")
        parser.print_help()
        sys.exit(1)

    # Validate skill directory
    skill_dir = Path(args.skill_dir)
    if not skill_dir.exists():
        print(f"Error: Directory not found: {skill_dir}")
        sys.exit(1)

    if not skill_dir.is_dir():
        print(f"Error: Not a directory: {skill_dir}")
        sys.exit(1)

    # Dry run mode
    if args.dry_run:
        print(f"DRY RUN MODE")
        print(f"   Would enhance: {skill_dir}")
        print(f"   References: {skill_dir / 'references'}")
        print(f"   SKILL.md: {skill_dir / 'SKILL.md'}")

        refs_dir = skill_dir / "references"
        if refs_dir.exists():
            ref_files = list(refs_dir.glob("*.md"))
            print(f"   Found {len(ref_files)} reference files:")
            for rf in ref_files:
                size = rf.stat().st_size
                print(f"     - {rf.name} ({size:,} bytes)")

        print("\nTo actually run enhancement:")
        print(f"  python3 cli/enhance_skill.py {skill_dir}")
        return

    # Create enhancer and run
    try:
        enhancer = SkillEnhancer(
            skill_dir,
            api_key=args.api_key,
            provider=args.provider,
            config_path=args.config
        )
        success = enhancer.run()
        sys.exit(0 if success else 1)

    except ValueError as e:
        print(f"Error: {e}")
        print("\nSet your API key:")
        manager = LLMClientManager(args.config)
        provider_info = manager.get_provider_info(args.provider)
        print(f"  export {provider_info['api_key_env']}=your-api-key")
        print("Or provide it directly:")
<<<<<<< Updated upstream:cli/enhance_skill.py
        print(f"  python3 cli/enhance_skill.py {skill_dir} --api-key sk-ant-...")
=======
        print(f"  python3 enhance_skill.py {skill_dir} --provider {args.provider} --api-key your-api-key")
        print("\nTo see all available providers:")
        print(f"  python3 enhance_skill.py --list-providers")
>>>>>>> Stashed changes:enhance_skill.py
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
