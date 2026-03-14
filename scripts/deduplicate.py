#!/usr/bin/env python3
"""
Video Deduplication Script
视频去重工具：通过MD5修改+参数调整实现视频去重
"""

import argparse
import os
import sys
import subprocess
import random
import hashlib
from pathlib import Path
from typing import List, Tuple, Optional
import shutil

class VideoDeduplicator:
    """视频去重处理器"""
    
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
    
    def _find_ffmpeg(self) -> str:
        """查找FFmpeg路径"""
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise FileNotFoundError(
                "FFmpeg未安装\n"
                "Ubuntu/Debian: sudo apt install ffmpeg\n"
                "macOS: brew install ffmpeg"
            )
        return ffmpeg
    
    def deduplicate(
        self,
        input_path: str,
        output_path: str,
        advanced: bool = False,
        platform_specific: bool = False
    ) -> bool:
        """
        视频去重处理
        
        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            advanced: 是否使用高级去重（更强但耗时）
            platform_specific: 是否使用平台特定策略
        
        Returns:
            成功返回True
        """
        input_file = Path(input_path)
        output_file = Path(output_path)
        
        if not input_file.exists():
            print(f"❌ 文件不存在: {input_path}")
            return False
        
        os.makedirs(output_file.parent, exist_ok=True)
        
        print(f"🔄 开始处理: {input_file.name}")
        
        if advanced:
            return self._advanced_dedup(input_path, output_path, platform_specific)
        else:
            return self._basic_dedup(input_path, output_path)
    
    def _basic_dedup(self, input_path: str, output_path: str) -> bool:
        """基础去重：MD5修改 + 简单参数调整"""
        try:
            # 随机参数
            brightness = random.uniform(0.98, 1.02)
            contrast = random.uniform(0.98, 1.02)
            saturation = random.uniform(0.98, 1.02)
            
            cmd = [
                self.ffmpeg_path,
                "-i", input_path,
                "-vf", f"eq=brightness={brightness-1}:contrast={contrast}:saturation={saturation}",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-c:a", "aac",
                "-y",
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✅ 基础去重完成: {output_path}")
                return True
            else:
                print(f"❌ FFmpeg错误: {result.stderr}")
                return False
        
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            return False
    
    def _advanced_dedup(
        self,
        input_path: str,
        output_path: str,
        platform_specific: bool
    ) -> bool:
        """
        高级去重：多重变换
        - MD5修改
        - 帧率微调
        - 亮度/对比度/饱和度调整
        - 音频变速
        - 边框裁剪/添加
        """
        try:
            temp_file = output_path + ".temp.mp4"
            
            # 第一步：获取视频信息
            info = self._get_video_info(input_path)
            if not info:
                return False
            
            # 第二步：多重变换
            filters = []
            
            # 1. 随机裁剪边框（1-3像素）
            crop_pixels = random.randint(1, 3)
            filters.append(f"crop=iw-{crop_pixels*2}:ih-{crop_pixels*2}")
            
            # 2. 添加随机边框
            border_pixels = random.randint(0, 2)
            if border_pixels > 0:
                filters.append(f"pad=iw+{border_pixels*2}:ih+{border_pixels*2}:{border_pixels}:{border_pixels}:black")
            
            # 3. 亮度/对比度/饱和度调整
            brightness = random.uniform(0.97, 1.03)
            contrast = random.uniform(0.97, 1.03)
            saturation = random.uniform(0.97, 1.03)
            filters.append(f"eq=brightness={brightness-1}:contrast={contrast}:saturation={saturation}")
            
            # 4. 轻微缩放（99%-101%）
            scale_factor = random.uniform(0.99, 1.01)
            filters.append(f"scale=iw*{scale_factor}:ih*{scale_factor}")
            
            # 5. 帧率微调（原始帧率 ±0.5）
            original_fps = info.get('fps', 30)
            new_fps = original_fps + random.uniform(-0.5, 0.5)
            
            # 构建FFmpeg命令
            filter_str = ",".join(filters)
            
            # 音频变速
            audio_speed = random.uniform(0.995, 1.005)
            
            cmd = [
                self.ffmpeg_path,
                "-i", input_path,
                "-vf", filter_str,
                "-r", str(new_fps),
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "22",
                "-af", f"atempo={audio_speed}",
                "-c:a", "aac",
                "-y",
                temp_file
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f"❌ FFmpeg错误: {result.stderr}")
                return False
            
            # 第三步：添加随机元数据（修改MD5）
            final_file = output_path
            self._add_random_metadata(temp_file, final_file)
            
            # 清理临时文件
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            # 验证MD5已改变
            original_md5 = self._calculate_md5(input_path)
            new_md5 = self._calculate_md5(final_file)
            
            if original_md5 != new_md5:
                print(f"✅ 高级去重完成: {output_path}")
                print(f"   原MD5: {original_md5[:16]}...")
                print(f"   新MD5: {new_md5[:16]}...")
                return True
            else:
                print("⚠️ MD5未改变，可能需要更强处理")
                return False
        
        except Exception as e:
            print(f"❌ 高级去重失败: {e}")
            return False
    
    def _get_video_info(self, video_path: str) -> Optional[dict]:
        """获取视频信息"""
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate",
                "-of", "json",
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                import json
                data = json.loads(result.stdout)
                stream = data['streams'][0]
                
                # 解析帧率
                fps_str = stream.get('r_frame_rate', '30/1')
                if '/' in fps_str:
                    num, den = map(int, fps_str.split('/'))
                    fps = num / den if den != 0 else 30
                else:
                    fps = float(fps_str)
                
                return {
                    'width': int(stream.get('width', 1920)),
                    'height': int(stream.get('height', 1080)),
                    'fps': fps
                }
            else:
                print(f"⚠️ 无法获取视频信息，使用默认值")
                return {'width': 1920, 'height': 1080, 'fps': 30}
        
        except Exception as e:
            print(f"⚠️ 获取视频信息失败: {e}")
            return {'width': 1920, 'height': 1080, 'fps': 30}
    
    def _add_random_metadata(self, input_path: str, output_path: str) -> bool:
        """添加随机元数据"""
        random_comment = f"Processed_{random.randint(100000, 999999)}"
        random_title = f"Video_{random.randint(100000, 999999)}"
        
        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-metadata", f"title={random_title}",
            "-metadata", f"comment={random_comment}",
            "-c", "copy",
            "-y",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
    
    def _calculate_md5(self, file_path: str) -> str:
        """计算文件MD5"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def batch_deduplicate(
        self,
        input_dir: str,
        output_dir: str,
        advanced: bool = False,
        platform_specific: bool = False
    ) -> dict:
        """
        批量去重处理
        
        Args:
            input_dir: 输入目录
            output_dir: 输出目录
            advanced: 是否使用高级去重
            platform_specific: 是否使用平台特定策略
        
        Returns:
            处理结果统计
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if not input_path.exists():
            print(f"❌ 输入目录不存在: {input_dir}")
            return {}
        
        os.makedirs(output_path, exist_ok=True)
        
        results = {
            'success': 0,
            'failed': 0,
            'total': 0,
            'files': {}
        }
        
        # 支持的视频格式
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
        
        video_files = [
            f for f in input_path.rglob('*')
            if f.suffix.lower() in video_extensions
        ]
        
        results['total'] = len(video_files)
        
        for i, video_file in enumerate(video_files, 1):
            print(f"\n[{i}/{results['total']}] 处理: {video_file.name}")
            
            relative_path = video_file.relative_to(input_path)
            output_file = output_path / relative_path
            
            success = self.deduplicate(
                str(video_file),
                str(output_file),
                advanced=advanced,
                platform_specific=platform_specific
            )
            
            if success:
                results['success'] += 1
                results['files'][str(video_file)] = str(output_file)
            else:
                results['failed'] += 1
        
        return results


def main():
    parser = argparse.ArgumentParser(
        description="视频去重工具",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--input",
        required=True,
        help="输入视频文件或目录"
    )
    
    parser.add_argument(
        "--output",
        required=True,
        help="输出视频文件或目录"
    )
    
    parser.add_argument(
        "--batch",
        action="store_true",
        help="批量处理模式"
    )
    
    parser.add_argument(
        "--advanced",
        action="store_true",
        help="使用高级去重（更强但耗时）"
    )
    
    parser.add_argument(
        "--platform-specific",
        action="store_true",
        help="使用平台特定去重策略"
    )
    
    args = parser.parse_args()
    
    try:
        deduplicator = VideoDeduplicator()
        
        if args.batch:
            results = deduplicator.batch_deduplicate(
                args.input,
                args.output,
                advanced=args.advanced,
                platform_specific=args.platform_specific
            )
            
            print(f"\n{'='*50}")
            print(f"📊 批量处理完成")
            print(f"{'='*50}")
            print(f"总计: {results['total']}")
            print(f"成功: {results['success']}")
            print(f"失败: {results['failed']}")
            
            if results['failed'] > 0:
                sys.exit(1)
        else:
            success = deduplicator.deduplicate(
                args.input,
                args.output,
                advanced=args.advanced,
                platform_specific=args.platform_specific
            )
            
            if not success:
                sys.exit(1)
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
