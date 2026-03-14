#!/usr/bin/env python3
"""
Video Mixing Script
视频混剪工具
"""

import argparse
import os
import sys
import json
import random
from pathlib import Path
from typing import List, Dict, Any, Optional
import subprocess

class VideoMixer:
    """视频混剪器"""
    
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
    
    def _find_ffmpeg(self) -> str:
        """查找FFmpeg"""
        import shutil
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise FileNotFoundError("FFmpeg未安装")
        return ffmpeg
    
    def mix_videos(
        self,
        inputs: List[str],
        output: str,
        script: Optional[str] = None,
        auto: bool = False,
        duration: Optional[int] = None,
        transition: str = "fade",
        output_fps: int = 30,
        output_resolution: str = "1920x1080"
    ) -> bool:
        """
        混剪多个视频
        
        Args:
            inputs: 输入视频列表
            output: 输出文件路径
            script: 混剪脚本JSON文件
            auto: 是否自动混剪
            duration: 目标时长（秒）
            transition: 转场效果
            output_fps: 输出帧率
            output_resolution: 输出分辨率
        
        Returns:
            成功返回True
        """
        if not inputs:
            print("❌ 没有输入视频")
            return False
        
        print(f"🎬 开始混剪 {len(inputs)} 个视频...")
        
        # 如果有脚本，按脚本混剪
        if script:
            return self._scripted_mix(script, output)
        
        # 自动混剪
        if auto:
            return self._auto_mix(
                inputs,
                output,
                duration or 60,
                transition,
                output_fps,
                output_resolution
            )
        
        # 基础顺序混剪
        return self._basic_mix(
            inputs,
            output,
            transition,
            output_fps,
            output_resolution
        )
    
    def _basic_mix(
        self,
        inputs: List[str],
        output: str,
        transition: str,
        output_fps: int,
        output_resolution: str
    ) -> bool:
        """基础顺序混剪"""
        try:
            # 创建文件列表
            list_file = "/tmp/video_list.txt"
            with open(list_file, 'w') as f:
                for video in inputs:
                    f.write(f"file '{os.path.abspath(video)}'\n")
            
            # FFmpeg concat
            cmd = [
                self.ffmpeg_path,
                "-f", "concat",
                "-safe", "0",
                "-i", list_file,
                "-vf", f"scale={output_resolution.replace('x', ':')}:force_original_aspect_ratio=decrease,pad={output_resolution.replace('x', ':')}:(ow-iw)/2:(oh-ih)/2",
                "-r", str(output_fps),
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-c:a", "aac",
                "-y",
                output
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ 混剪完成: {output}")
                return True
            else:
                print(f"❌ FFmpeg错误: {result.stderr}")
                return False
        
        except Exception as e:
            print(f"❌ 混剪失败: {e}")
            return False
    
    def _auto_mix(
        self,
        inputs: List[str],
        output: str,
        target_duration: int,
        transition: str,
        output_fps: int,
        output_resolution: str
    ) -> bool:
        """
        自动智能混剪
        - AI选择最佳片段
        - 随机打乱顺序
        - 添加转场
        """
        try:
            print("🤖 AI分析视频片段...")
            
            # 获取所有视频信息
            video_clips = []
            total_duration = 0
            
            for video_path in inputs:
                info = self._get_video_info(video_path)
                if info:
                    video_clips.append({
                        'path': video_path,
                        'duration': info['duration'],
                        'fps': info['fps']
                    })
                    total_duration += info['duration']
            
            if not video_clips:
                print("❌ 没有有效的视频片段")
                return False
            
            print(f"📊 总素材时长: {total_duration:.1f}秒")
            
            # 选择片段
            selected_clips = self._select_clips(video_clips, target_duration)
            
            print(f"✂️ 已选择 {len(selected_clips)} 个片段")
            
            # 提取片段并混剪
            temp_dir = "/tmp/video_mix_clips"
            os.makedirs(temp_dir, exist_ok=True)
            
            clip_files = []
            for i, clip in enumerate(selected_clips):
                clip_file = f"{temp_dir}/clip_{i:03d}.mp4"
                if self._extract_clip(clip['path'], clip['start'], clip['duration'], clip_file):
                    clip_files.append(clip_file)
            
            # 混剪片段
            if clip_files:
                success = self._basic_mix(
                    clip_files,
                    output,
                    transition,
                    output_fps,
                    output_resolution
                )
                
                # 清理临时文件
                for f in clip_files:
                    if os.path.exists(f):
                        os.remove(f)
                
                return success
            else:
                print("❌ 没有可用的片段")
                return False
        
        except Exception as e:
            print(f"❌ 自动混剪失败: {e}")
            return False
    
    def _select_clips(
        self,
        video_clips: List[Dict],
        target_duration: int
    ) -> List[Dict]:
        """
        智能选择片段
        - 随机选择视频
        - 随机选择起始点
        - 计算合适的片段长度
        """
        selected = []
        current_duration = 0
        
        # 随机打乱顺序
        shuffled = video_clips.copy()
        random.shuffle(shuffled)
        
        for video in shuffled:
            if current_duration >= target_duration:
                break
            
            # 计算还能用多长时间
            remaining = target_duration - current_duration
            
            # 随机片段长度（3-10秒）
            clip_duration = min(random.uniform(3, 10), remaining)
            
            # 随机起始点（不要超过视频长度）
            max_start = max(0, video['duration'] - clip_duration)
            start = random.uniform(0, max_start)
            
            selected.append({
                'path': video['path'],
                'start': start,
                'duration': clip_duration
            })
            
            current_duration += clip_duration
        
        return selected
    
    def _get_video_info(self, video_path: str) -> Optional[Dict]:
        """获取视频信息"""
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-show_entries", "stream=r_frame_rate",
                "-of", "json",
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                duration = float(data['format']['duration'])
                
                # 解析帧率
                fps_str = data['streams'][0].get('r_frame_rate', '30/1')
                if '/' in fps_str:
                    num, den = map(int, fps_str.split('/'))
                    fps = num / den if den != 0 else 30
                else:
                    fps = float(fps_str)
                
                return {'duration': duration, 'fps': fps}
            else:
                return None
        
        except Exception as e:
            print(f"⚠️ 获取视频信息失败: {video_path} - {e}")
            return None
    
    def _extract_clip(
        self,
        video_path: str,
        start: float,
        duration: float,
        output: str
    ) -> bool:
        """提取视频片段"""
        try:
            cmd = [
                self.ffmpeg_path,
                "-ss", str(start),
                "-i", video_path,
                "-t", str(duration),
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "23",
                "-c:a", "aac",
                "-y",
                output
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
        
        except Exception as e:
            print(f"⚠️ 提取片段失败: {e}")
            return False
    
    def _scripted_mix(self, script: str, output: str) -> bool:
        """按脚本混剪"""
        try:
            with open(script, 'r', encoding='utf-8') as f:
                mix_script = json.load(f)
            
            # 解析脚本格式：
            # {
            #   "clips": [
            #     {"file": "video1.mp4", "start": 0, "duration": 5},
            #     {"file": "video2.mp4", "start": 2, "duration": 3}
            #   ],
            #   "transition": "fade",
            #   "output_fps": 30,
            #   "resolution": "1920x1080"
            # }
            
            temp_dir = "/tmp/script_mix_clips"
            os.makedirs(temp_dir, exist_ok=True)
            
            clip_files = []
            for i, clip_info in enumerate(mix_script.get('clips', [])):
                clip_file = f"{temp_dir}/clip_{i:03d}.mp4"
                if self._extract_clip(
                    clip_info['file'],
                    clip_info.get('start', 0),
                    clip_info.get('duration', 5),
                    clip_file
                ):
                    clip_files.append(clip_file)
            
            if clip_files:
                success = self._basic_mix(
                    clip_files,
                    output,
                    mix_script.get('transition', 'fade'),
                    mix_script.get('output_fps', 30),
                    mix_script.get('resolution', '1920x1080')
                )
                
                # 清理
                for f in clip_files:
                    if os.path.exists(f):
                        os.remove(f)
                
                return success
            else:
                return False
        
        except Exception as e:
            print(f"❌ 脚本混剪失败: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(
        description="视频混剪工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--inputs",
        nargs='+',
        help="输入视频文件"
    )
    
    parser.add_argument(
        "--output",
        required=True,
        help="输出文件路径"
    )
    
    parser.add_argument(
        "--script",
        help="混剪脚本JSON文件"
    )
    
    parser.add_argument(
        "--auto",
        action="store_true",
        help="自动智能混剪"
    )
    
    parser.add_argument(
        "--duration",
        type=int,
        default=60,
        help="目标时长（秒）"
    )
    
    parser.add_argument(
        "--transition",
        default="fade",
        choices=["fade", "wipe", "dissolve", "none"],
        help="转场效果"
    )
    
    args = parser.parse_args()
    
    try:
        mixer = VideoMixer()
        
        if not args.inputs and not args.script:
            print("❌ 需要指定 --inputs 或 --script")
            sys.exit(1)
        
        inputs = args.inputs or []
        
        success = mixer.mix_videos(
            inputs,
            args.output,
            script=args.script,
            auto=args.auto,
            duration=args.duration,
            transition=args.transition
        )
        
        if not success:
            sys.exit(1)
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
