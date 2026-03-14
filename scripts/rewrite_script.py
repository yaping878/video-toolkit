#!/usr/bin/env python3
"""
Video Script Rewriter
视频脚本提取和改写工具
"""

import argparse
import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any

class ScriptRewriter:
    """视频脚本改写器"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
    
    def extract_from_video(
        self,
        video_path: str,
        output_path: str,
        use_asr: bool = True
    ) -> bool:
        """
        从视频中提取脚本
        
        Args:
            video_path: 视频文件路径
            output_path: 输出文本路径
            use_asr: 是否使用语音识别
        
        Returns:
            成功返回True
        """
        if not use_asr:
            print("❌ 目前仅支持ASR提取方式")
            return False
        
        try:
            # 检查视频文件
            if not Path(video_path).exists():
                print(f"❌ 视频文件不存在: {video_path}")
                return False
            
            print(f"🎤 开始提取音频和识别...")
            
            # 使用whisper提取文本
            # 这里需要先安装openai-whisper
            try:
                import whisper
            except ImportError:
                print("❌ 未安装whisper，请运行: pip install openai-whisper")
                return False
            
            # 加载模型
            model = whisper.load_model("base")
            
            # 转录
            result = model.transcribe(video_path, language="zh")
            transcript = result["text"]
            
            # 保存
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(transcript)
            
            print(f"✅ 脚本提取完成: {output_path}")
            return True
        
        except Exception as e:
            print(f"❌ 提取失败: {e}")
            return False
    
    def rewrite(
        self,
        input_path: str,
        output_path: str,
        style: str = "keep-meaning",
        custom_prompt: Optional[str] = None
    ) -> bool:
        """
        改写脚本
        
        Args:
            input_path: 输入脚本路径
            output_path: 输出脚本路径
            style: 改写风格
            custom_prompt: 自定义提示词
        
        Returns:
            成功返回True
        """
        try:
            # 读取原始脚本
            with open(input_path, 'r', encoding='utf-8') as f:
                original_text = f.read().strip()
            
            if not original_text:
                print("❌ 脚本内容为空")
                return False
            
            print(f"✍️ 开始改写 (风格: {style})...")
            
            # 构建提示词
            if custom_prompt:
                prompt = custom_prompt.replace("{text}", original_text)
            else:
                prompt = self._build_prompt(original_text, style)
            
            # 调用LLM改写
            rewritten = self._call_llm(prompt)
            
            if rewritten:
                # 保存
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(rewritten)
                
                print(f"✅ 改写完成: {output_path}")
                return True
            else:
                return False
        
        except Exception as e:
            print(f"❌ 改写失败: {e}")
            return False
    
    def _build_prompt(self, text: str, style: str) -> str:
        """构建改写提示词"""
        prompts = {
            "keep-meaning": f"""请改写以下内容，要求：
1. 保持原意和核心信息
2. 使用不同的表达方式
3. 调整句子结构和用词
4. 保持相似的长度

原文：
{text}

改写后的内容：""",
            
            "casual": f"""请将以下内容改写为口语化风格，要求：
1. 使用日常口语表达
2. 加入语气词和连接词
3. 句子更短更简单
4. 更加亲切自然

原文：
{text}

口语化改写：""",
            
            "formal": f"""请将以下内容改写为正式风格，要求：
1. 使用书面正式用语
2. 句子结构完整规范
3. 表达更加严谨
4. 适合正式场合

原文：
{text}

正式改写：""",
            
            "expand": f"""请扩展以下内容，要求：
1. 在原意基础上增加细节
2. 丰富描述和例子
3. 增加深度和广度
4. 保持逻辑连贯

原文：
{text}

扩展后的内容：""",
            
            "condense": f"""请精简以下内容，要求：
1. 保留核心信息
2. 删除冗余表达
3. 使用更简洁的句子
4. 保持原意不变

原文：
{text}

精简后的内容："""
        }
        
        return prompts.get(style, prompts["keep-meaning"])
    
    def _call_llm(self, prompt: str) -> Optional[str]:
        """调用LLM API"""
        try:
            import openai
            
            if not self.api_key:
                print("❌ 未配置OPENAI_API_KEY环境变量")
                return None
            
            client = openai.OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "你是一个专业的内容改写助手，擅长保持原意的同时创造性地改变表达方式。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
        
        except ImportError:
            print("❌ 未安装openai库，请运行: pip install openai")
            return None
        except Exception as e:
            print(f"❌ LLM调用失败: {e}")
            return None
    
    def batch_rewrite(
        self,
        input_dir: str,
        output_dir: str,
        style: str = "keep-meaning"
    ) -> Dict[str, bool]:
        """批量改写"""
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if not input_path.exists():
            print(f"❌ 输入目录不存在: {input_dir}")
            return {}
        
        os.makedirs(output_path, exist_ok=True)
        
        results = {}
        
        for script_file in input_path.glob("*.txt"):
            output_file = output_path / f"{script_file.stem}_{style}.txt"
            
            success = self.rewrite(
                str(script_file),
                str(output_file),
                style=style
            )
            
            results[script_file.name] = success
        
        return results


def main():
    parser = argparse.ArgumentParser(
        description="视频脚本改写工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--extract",
        help="从视频提取脚本（输入视频文件）"
    )
    
    parser.add_argument(
        "--input",
        help="输入脚本文件"
    )
    
    parser.add_argument(
        "--output",
        required=True,
        help="输出文件路径"
    )
    
    parser.add_argument(
        "--style",
        default="keep-meaning",
        choices=["keep-meaning", "casual", "formal", "expand", "condense"],
        help="改写风格"
    )
    
    parser.add_argument(
        "--custom-prompt",
        help="自定义提示词（使用{text}占位符）"
    )
    
    parser.add_argument(
        "--generate",
        action="store_true",
        help="改写后立即生成视频（需要额外配置）"
    )
    
    parser.add_argument(
        "--platform",
        default="kling",
        help="视频生成平台（配合--generate使用）"
    )
    
    args = parser.parse_args()
    
    try:
        rewriter = ScriptRewriter()
        
        # 提取模式
        if args.extract:
            success = rewriter.extract_from_video(
                args.extract,
                args.output
            )
            
            if not success:
                sys.exit(1)
        
        # 改写模式
        elif args.input:
            success = rewriter.rewrite(
                args.input,
                args.output,
                style=args.style,
                custom_prompt=args.custom_prompt
            )
            
            if not success:
                sys.exit(1)
            
            # 如果需要生成视频
            if args.generate:
                print(f"\n🎥 开始生成视频 (平台: {args.platform})...")
                
                import subprocess
                result = subprocess.run([
                    "python3",
                    "generate_video.py",
                    "--platform", args.platform,
                    "--prompt", f"@{args.output}",  # 读取文件内容作为提示
                    "--output", args.output.replace('.txt', '.mp4')
                ])
                
                if result.returncode != 0:
                    print("❌ 视频生成失败")
                    sys.exit(1)
        
        else:
            print("❌ 需要指定 --extract 或 --input")
            sys.exit(1)
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
