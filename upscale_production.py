#!/Users/memetica-studio/dev/up-dupe/venv/bin/python
"""
Real-ESRGAN Production Script with 2x/4x toggle
Fixed brightness, clean implementation
"""

import os
import sys
import subprocess
import time
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
import argparse

# Parse arguments
parser = argparse.ArgumentParser(description='Upscale video with Real-ESRGAN')
parser.add_argument('--scale', type=int, choices=[2, 4], default=2,
                    help='Upscaling factor (2 or 4, default: 2)')
parser.add_argument('--input', type=str, default='incoming/test.mov',
                    help='Input video path (default: incoming/test.mov)')
parser.add_argument('--test', action='store_true',
                    help='Test mode - only process 10 seconds')
args = parser.parse_args()

# Setup paths
PROJECT_DIR = Path("/Users/memetica-studio/dev/up-dupe")
INPUT_VIDEO = PROJECT_DIR / args.input
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
scale_str = f"{args.scale}x"
OUTPUT_VIDEO = PROJECT_DIR / "completed" / f"enhanced_{scale_str}_{timestamp}.mp4"

print("=" * 60)
print(f"REAL-ESRGAN {scale_str.upper()} PRODUCTION")
print("=" * 60)
print(f"Timestamp: {timestamp}")
print(f"Scale: {args.scale}x")
print(f"Input: {INPUT_VIDEO}")

# Change to Real-ESRGAN directory for imports
os.chdir(str(PROJECT_DIR / "real_esrgan_repo"))
sys.path.insert(0, str(PROJECT_DIR / "real_esrgan_repo"))

import torch
from realesrgan import RealESRGANer
from realesrgan.archs.srvgg_arch import SRVGGNetCompact

# Initialize Real-ESRGAN
print("\nInitializing Real-ESRGAN...")
model = SRVGGNetCompact(num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=16, upscale=4, act_type='prelu')
device = 'mps' if torch.backends.mps.is_available() else 'cpu'
print(f"Using device: {device}")

upsampler = RealESRGANer(
    scale=4,  # Model is always 4x internally
    model_path=str(PROJECT_DIR / "real_esrgan_repo" / "weights" / "realesr-animevideov3.pth"),
    model=model,
    tile=0,  # Process whole frame at once (no tiling)
    tile_pad=10,
    pre_pad=0,
    half=False,
    device=device
)

# Create directories
os.chdir(str(PROJECT_DIR))
temp_in = PROJECT_DIR / "temp" / f"frames_in_{timestamp}"
temp_out = PROJECT_DIR / "temp" / f"frames_out_{timestamp}"
temp_in.mkdir(parents=True, exist_ok=True)
temp_out.mkdir(parents=True, exist_ok=True)
(PROJECT_DIR / "completed").mkdir(exist_ok=True)

# Get video info
print("\nAnalyzing video...")
cmd = ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
       '-show_entries', 'stream=r_frame_rate,width,height,nb_frames',
       '-of', 'csv=p=0', str(INPUT_VIDEO)]
output = subprocess.check_output(cmd).decode().strip()
parts = output.split(',')
width, height = int(parts[0]), int(parts[1])
fps_parts = parts[2].split('/')
fps = float(fps_parts[0]) / float(fps_parts[1]) if len(fps_parts) == 2 else float(fps_parts[0])

# Get duration for progress tracking
duration_cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                '-of', 'csv=p=0', str(INPUT_VIDEO)]
duration = float(subprocess.check_output(duration_cmd).decode().strip())
total_frames = int(fps * duration)

print(f"Input: {width}x{height} @ {fps:.2f} fps")
print(f"Duration: {duration:.1f} seconds")
print(f"Estimated frames: {total_frames}")

# Check for audio
check_audio = subprocess.run([
    'ffprobe', '-v', 'error',
    '-select_streams', 'a:0',
    '-show_entries', 'stream=codec_name',
    '-of', 'csv=p=0',
    str(INPUT_VIDEO)
], capture_output=True, text=True)

has_audio = bool(check_audio.stdout.strip())
print(f"Audio track: {'Yes' if has_audio else 'No'}")

# Extract frames
if args.test:
    print(f"\n1. TEST MODE: Extracting frames for 10 seconds...")
    subprocess.run([
        'ffmpeg', '-i', str(INPUT_VIDEO),
        '-t', '10',  # Limit to 10 seconds
        '-qscale:v', '1',
        str(temp_in / 'frame_%06d.png'),
        '-y'
    ], capture_output=True)
else:
    print(f"\n1. Extracting {total_frames} frames...")
    subprocess.run([
        'ffmpeg', '-i', str(INPUT_VIDEO),
        '-qscale:v', '1',
        str(temp_in / 'frame_%06d.png'),
        '-y'
    ], capture_output=True)

frames = sorted(temp_in.glob('*.png'))
actual_frames = len(frames)
print(f"   ✓ Extracted {actual_frames} frames")

# Process frames with Real-ESRGAN
print(f"\n2. Processing with Real-ESRGAN {args.scale}x...")
print("   Enhancements: gamma correction, minimal filtering")
start_process = time.time()
fps_history = []

for i, frame_path in enumerate(frames, 1):
    frame_start = time.time()
    
    # Read frame (OpenCV loads as BGR)
    img_bgr = cv2.imread(str(frame_path), cv2.IMREAD_COLOR)
    
    # Real-ESRGAN enhance expects BGR and returns BGR
    # Use outscale parameter to control final output size
    output, _ = upsampler.enhance(img_bgr, outscale=args.scale)
    
    # Apply gamma correction for brightness
    gamma = 1.1
    output = output.astype(np.float32) / 255.0
    output = np.power(output, 1.0 / gamma)
    output = (output * 255).astype(np.uint8)
    
    # Very light Gaussian blur to smooth artifacts
    output = cv2.GaussianBlur(output, (3, 3), 0.3)
    
    # Downscale back to original resolution
    output = cv2.resize(output, (width, height), interpolation=cv2.INTER_LANCZOS4)
    
    # Light denoising only
    output = cv2.fastNlMeansDenoisingColored(output, None, 2, 2, 5, 15)
    
    # Save enhanced frame
    cv2.imwrite(str(temp_out / frame_path.name), output)
    
    # Progress tracking
    frame_time = time.time() - frame_start
    fps_history.append(1.0 / frame_time)
    if len(fps_history) > 30:
        fps_history.pop(0)
    
    if i % 10 == 0 or i == actual_frames:
        elapsed = time.time() - start_process
        avg_fps = sum(fps_history) / len(fps_history)
        eta = (actual_frames - i) / avg_fps if avg_fps > 0 else 0
        percent = (i / actual_frames) * 100
        
        print(f"   Frame {i}/{actual_frames} ({percent:.1f}%) | "
              f"FPS: {avg_fps:.1f} | ETA: {eta/60:.1f} min", end='\r')

process_time = time.time() - start_process
print(f"\n   ✓ Processed {actual_frames} frames in {process_time/60:.1f} minutes")
print(f"   Average speed: {actual_frames/process_time:.1f} fps")

# Create video with audio
print("\n3. Creating final video...")

# H.264 version
h264_cmd = [
    'ffmpeg',
    '-framerate', str(fps),
    '-i', str(temp_out / 'frame_%06d.png'),
]
if has_audio:
    h264_cmd.extend(['-i', str(INPUT_VIDEO)])
h264_cmd.extend([
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
    '-pix_fmt', 'yuv420p',
])
if has_audio:
    h264_cmd.extend([
        '-c:a', 'aac', '-b:a', '192k',
        '-map', '0:v',
        '-map', '1:a',
        '-shortest'
    ])
h264_cmd.extend([str(OUTPUT_VIDEO), '-y'])
subprocess.run(h264_cmd, capture_output=True)
print(f"   ✓ Created: {OUTPUT_VIDEO.name}")

# Get file size
output_size = OUTPUT_VIDEO.stat().st_size / (1024*1024)

# Cleanup temp frames
print("\n4. Cleaning up...")
import shutil
shutil.rmtree(temp_in)
shutil.rmtree(temp_out)
print("   ✓ Temporary files removed")

# Final summary
print("\n" + "=" * 60)
print("PRODUCTION RUN COMPLETE!")
print("=" * 60)
print(f"\nSettings:")
print(f"  Upscaling: {args.scale}x")
print(f"  Mode: {'Test (10 seconds)' if args.test else 'Full video'}")
print(f"\nProcessing Statistics:")
print(f"  Total frames:    {actual_frames}")
print(f"  Processing time: {process_time/60:.1f} minutes")
print(f"  Average speed:   {actual_frames/process_time:.1f} fps")
print(f"\nOutput File:")
print(f"  {OUTPUT_VIDEO.name} ({output_size:.1f} MB)")
print(f"\nEnhancements Applied:")
print(f"  ✓ Real-ESRGAN {args.scale}x AI upscaling")
print("  ✓ Gamma correction (1.1) for brightness")
print("  ✓ Light Gaussian blur")
print("  ✓ Lanczos downscaling to original")
print("  ✓ Light FastNLMeans denoising")
if has_audio:
    print("  ✓ Audio preserved")
print(f"\nFile saved in: completed/")