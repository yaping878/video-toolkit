#!/usr/bin/env python3
"""
AI Video Generation Script
支持多个AI视频生成平台的统一接口
"""

import argparse
import os
import sys
import json
import requests
import time
from pathlib import Path
from typing import Optional, Dict, Any

# 配置文件路径
CONFIG_DIR = Path.home() / ".openclaw" / "video-toolkit"
CONFIG_FILE = CONFIG_DIR / ".env"

class VideoGenerator:
    """AI视频生成器"""
    
    def __init__(self, platform: str):
        self.platform = platform
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, str]:
        """加载配置文件"""
        if not CONFIG_FILE.exists():
            raise FileNotFoundError(
                f"配置文件不存在: {CONFIG_FILE}\n"
                f"请创建配置文件并添加API密钥"
            )
        
        config = {}
        with open(CONFIG_FILE, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
        return config
    
    def generate(
        self,
        prompt: str,
        output: str,
        quality: str = "standard",
        duration: int = 5,
        **kwargs
    ) -> bool:
        """
        生成视频
        
        Args:
            prompt: 视频描述
            output: 输出文件路径
            quality: 视频质量 (standard/high/ultra)
            duration: 视频时长（秒）
            **kwargs: 其他平台特定参数
        
        Returns:
            成功返回True，失败返回False
        """
        if self.platform == "kling":
            return self._generate_kling(prompt, output, quality, duration, **kwargs)
        elif self.platform == "runway":
            return self._generate_runway(prompt, output, quality, duration, **kwargs)
        elif self.platform == "heygen":
            return self._generate_heygen(output, **kwargs)
        elif self.platform == "pika":
            return self._generate_pika(prompt, output, quality, duration, **kwargs)
        else:
            raise ValueError(f"不支持的平台: {self.platform}")
    
    def _generate_kling(
        self,
        prompt: str,
        output: str,
        quality: str,
        duration: int,
        **kwargs
    ) -> bool:
        """可灵AI视频生成"""
        api_key = self.config.get("KLING_API_KEY")
        api_url = self.config.get("KLING_API_URL", "https://api.klingai.com/v1/videos")
        
        if not api_key:
            raise ValueError("缺少 KLING_API_KEY 配置")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "prompt": prompt,
            "duration": duration,
            "quality": quality,
            "aspect_ratio": kwargs.get("aspect_ratio", "16:9")
        }
        
        # 创建生成任务
        response = requests.post(api_url, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"❌ 创建任务失败: {response.text}")
            return False
        
        task_id = response.json().get("task_id")
        print(f"✅ 任务已创建: {task_id}")
        
        # 轮询等待完成
        return self._poll_and_download(api_url, task_id, output, headers)
    
    def _generate_runway(
        self,
        prompt: str,
        output: str,
        quality: str,
        duration: int,
        **kwargs
    ) -> bool:
        """Runway视频生成"""
        api_key = self.config.get("RUNWAY_API_KEY")
        api_url = "https://api.runwayml.com/v1/generate"
        
        if not api_key:
            raise ValueError("缺少 RUNWAY_API_KEY 配置")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gen3",
            "prompt": prompt,
            "duration": duration,
            "resolution": "1080p" if quality == "high" else "720p"
        }
        
        response = requests.post(api_url, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"❌ 创建任务失败: {response.text}")
            return False
        
        task_id = response.json().get("id")
        print(f"✅ 任务已创建: {task_id}")
        
        return self._poll_and_download(api_url, task_id, output, headers)
    
    def _generate_heygen(self, output: str, **kwargs) -> bool:
        """HeyGen数字人视频生成"""
        api_key = self.config.get("HEYGEN_API_KEY")
        api_url = "https://api.heygen.com/v2/video/generate"
        
        if not api_key:
            raise ValueError("缺少 HEYGEN_API_KEY 配置")
        
        avatar = kwargs.get("avatar", "Anna_public_2_20240108")
        text = kwargs.get("text", "")
        
        if not text:
            raise ValueError("HeyGen需要提供text参数")
        
        headers = {
            "X-Api-Key": api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar,
                    "avatar_style": "normal"
                },
                "voice": {
                    "type": "text",
                    "input_text": text,
                    "voice_id": "2a2f7dfe-6d4b-4b4d-8b4d-6d4b4d8b4d6d"
                }
            }]
        }
        
        response = requests.post(api_url, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"❌ 创建任务失败: {response.text}")
            return False
        
        video_id = response.json().get("video_id")
        print(f"✅ 任务已创建: {video_id}")
        
        # HeyGen的下载逻辑略有不同
        return self._poll_heygen(video_id, output, headers)
    
    def _generate_pika(
        self,
        prompt: str,
        output: str,
        quality: str,
        duration: int,
        **kwargs
    ) -> bool:
        """Pika Labs视频生成"""
        # 实现类似可灵的逻辑
        print("⚠️ Pika Labs API暂未完全集成，请联系开发者")
        return False
    
    def _poll_and_download(
        self,
        api_url: str,
        task_id: str,
        output: str,
        headers: Dict[str, str],
        max_wait: int = 600
    ) -> bool:
        """轮询任务状态并下载视频"""
        status_url = f"{api_url}/{task_id}"
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                response = requests.get(status_url, headers=headers)
                data = response.json()
                status = data.get("status")
                
                if status == "completed":
                    video_url = data.get("video_url") or data.get("url")
                    if video_url:
                        return self._download_video(video_url, output)
                    else:
                        print("❌ 响应中未找到视频URL")
                        return False
                
                elif status == "failed":
                    print(f"❌ 生成失败: {data.get('error', '未知错误')}")
                    return False
                
                else:
                    print(f"⏳ 生成中... ({status})")
                    time.sleep(10)
            
            except Exception as e:
                print(f"❌ 轮询失败: {e}")
                return False
        
        print("❌ 超时：生成时间过长")
        return False
    
    def _poll_heygen(self, video_id: str, output: str, headers: Dict[str, str]) -> bool:
        """轮询HeyGen任务状态"""
        status_url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"
        
        for _ in range(60):  # 最多等待10分钟
            response = requests.get(status_url, headers=headers)
            data = response.json()
            
            if data.get("status") == "completed":
                video_url = data.get("video_url")
                if video_url:
                    return self._download_video(video_url, output)
            
            time.sleep(10)
        
        return False
    
    def _download_video(self, url: str, output: str) -> bool:
        """下载视频文件"""
        try:
            print(f"⬇️ 正在下载: {url}")
            response = requests.get(url, stream=True)
            
            if response.status_code == 200:
                os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
                with open(output, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"✅ 下载完成: {output}")
                return True
            else:
                print(f"❌ 下载失败: HTTP {response.status_code}")
                return False
        
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return False


def batch_generate(
    platform: str,
    scripts_dir: str,
    output_dir: str,
    **kwargs
) -> Dict[str, bool]:
    """
    批量生成视频
    
    Args:
        platform: 平台名称
        scripts_dir: 脚本目录
        output_dir: 输出目录
        **kwargs: 其他参数
    
    Returns:
        生成结果字典
    """
    generator = VideoGenerator(platform)
    results = {}
    
    scripts_path = Path(scripts_dir)
    if not scripts_path.exists():
        print(f"❌ 脚本目录不存在: {scripts_dir}")
        return results
    
    for script_file in scripts_path.glob("*.txt"):
        try:
            with open(script_file, 'r', encoding='utf-8') as f:
                prompt = f.read().strip()
            
            output_file = Path(output_dir) / f"{script_file.stem}.mp4"
            success = generator.generate(prompt, str(output_file), **kwargs)
            results[script_file.name] = success
        
        except Exception as e:
            print(f"❌ 处理 {script_file} 失败: {e}")
            results[script_file.name] = False
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="AI视频生成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--platform",
        required=True,
        choices=["kling", "runway", "heygen", "pika"],
        help="视频生成平台"
    )
    
    parser.add_argument(
        "--prompt",
        help="视频描述（heygen平台不需要）"
    )
    
    parser.add_argument(
        "--output",
        required=True,
        help="输出文件路径"
    )
    
    parser.add_argument(
        "--quality",
        default="standard",
        choices=["standard", "high", "ultra"],
        help="视频质量"
    )
    
    parser.add_argument(
        "--duration",
        type=int,
        default=5,
        help="视频时长（秒）"
    )
    
    parser.add_argument(
        "--batch-scripts",
        help="批量生成：脚本目录"
    )
    
    # HeyGen特定参数
    parser.add_argument(
        "--avatar",
        default="Anna_public_2_20240108",
        help="HeyGen数字人ID"
    )
    
    parser.add_argument(
        "--text",
        help="HeyGen数字人文本"
    )
    
    args = parser.parse_args()
    
    # 批量生成模式
    if args.batch_scripts:
        output_dir = Path(args.output).parent
        results = batch_generate(
            args.platform,
            args.batch_scripts,
            str(output_dir),
            quality=args.quality,
            duration=args.duration
        )
        
        success_count = sum(1 for v in results.values() if v)
        print(f"\n📊 批量生成完成: {success_count}/{len(results)} 成功")
        return
    
    # 单个生成模式
    try:
        generator = VideoGenerator(args.platform)
        
        kwargs = {}
        if args.platform == "heygen":
            if not args.text:
                print("❌ HeyGen需要 --text 参数")
                sys.exit(1)
            kwargs["text"] = args.text
            kwargs["avatar"] = args.avatar
        else:
            if not args.prompt:
                print("❌ 需要 --prompt 参数")
                sys.exit(1)
            kwargs["prompt"] = args.prompt
        
        success = generator.generate(
            args.prompt or "",
            args.output,
            quality=args.quality,
            duration=args.duration,
            **kwargs
        )
        
        if not success:
            sys.exit(1)
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
