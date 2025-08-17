# Up-Dupe: Social Media Video Enhancement Pipeline

AI-powered video enhancement for cross-platform social media content. Specifically designed to upscale TikTok videos (~187%) to fit perfectly in 1080x1080 format for LinkedIn and X (Twitter), while preserving and enhancing original quality despite platform compression.

## Purpose

This tool solves a specific social media workflow problem:
- **Input**: TikTok videos (typically 576x1024 or similar vertical formats)
- **Process**: Upscale ~187% using AI enhancement to fit 1080x1080
- **Output**: High-quality videos perfect for LinkedIn and X
- **Result**: Restored original quality despite social media compression

## Features

- 🎯 **Optimized for Social Media**: Specifically tuned for TikTok → LinkedIn/X workflow
- 🚀 **Real-ESRGAN AI Upscaling**: 2x or 4x modes for different quality needs
- 🎨 **Automatic Brightness Correction**: Fixes common darkness issues
- 🔊 **Audio Preservation**: Maintains original audio track
- ⚡ **Metal GPU Acceleration**: Optimized for Apple Silicon (M1/M2)
- 📊 **Real-time Progress**: Track processing frame-by-frame

## How It Works

1. **Extract**: Video frames are extracted at original quality
2. **Upscale**: Real-ESRGAN upscales each frame (2x or 4x) using AI
3. **Enhance**: Apply gamma correction and light filtering
4. **Resize**: Scale to 1080x1080 for cross-platform compatibility
5. **Export**: Reassemble with original audio into H.264 video

## Quick Start

```bash
# Activate virtual environment
source venv/bin/activate

# Place your TikTok video in incoming directory
cp your_tiktok.mp4 incoming/

# Run upscaling pipeline (2x default for TikTok → 1080x1080)
python upscale_production.py

# Or use 4x for heavily compressed content
python upscale_production.py --scale 4

# Find enhanced video in completed/
# Output: enhanced_2x_[timestamp].mp4
```

## Installation

### Prerequisites
- macOS (optimized for Apple Silicon)
- Python 3.8+
- FFmpeg installed (`brew install ffmpeg`)

### Setup from GitHub

```bash
# 1. Clone repository
git clone https://github.com/yourusername/up-dupe.git
cd up-dupe

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download Real-ESRGAN
git clone https://github.com/xinntao/Real-ESRGAN.git real_esrgan_repo
cd real_esrgan_repo

# 5. Download model weights
mkdir weights
wget -P weights https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth

# 6. Return and create directories
cd ..
mkdir -p incoming completed temp models
```

## Usage Examples

```bash
# Default 2x upscaling (recommended for TikTok → 1080x1080)
python upscale_production.py

# 4x upscaling (for heavily compressed content)
python upscale_production.py --scale 4

# Test mode (processes only 10 seconds)
python upscale_production.py --test

# Custom input file
python upscale_production.py --input incoming/myvideo.mp4

# Combine options
python upscale_production.py --scale 2 --test
```

## Typical Workflow

1. Export video from TikTok (usually 576x1024)
2. Place in `incoming/` folder
3. Run `python upscale_production.py`
4. Find enhanced 1080x1080 video in `completed/`
5. Post to LinkedIn and X with improved quality

## Performance

On Apple Silicon (M1/M2) with MPS acceleration:
- **2x mode**: ~2-3 fps (faster, recommended)
- **4x mode**: ~1.5-2 fps (higher quality)
- **10-second video**: ~3-5 minutes
- **60-second TikTok**: ~15-20 minutes

## System Requirements

- **OS**: macOS 12.3+ (for Metal support)
- **Python**: 3.8+
- **RAM**: 8GB minimum, 16GB recommended
- **GPU**: Apple Silicon (M1/M2) or AMD GPU with Metal support
- **Storage**: ~10GB free for processing temp files
- **FFmpeg**: Required for video processing

## Project Structure

```
up-dupe/
├── incoming/              # Input videos (TikTok exports)
├── completed/             # Enhanced 1080x1080 outputs
├── temp/                  # Temporary processing files
├── models/                # Optional model storage
├── real_esrgan_repo/      # Real-ESRGAN (git ignored)
│   └── weights/           # Model weights
├── upscale_production.py  # Main processing script
├── requirements.txt       # Python dependencies
├── venv/                  # Virtual environment
└── README.md             # This file
```

## Technical Details

### Why Upscale Then Downscale?
- Social media compression artifacts are removed
- Details are enhanced through AI reconstruction
- Final output at 1080x1080 is cleaner than original
- Net result: Better quality despite platform compression

### Processing Pipeline
1. Extract frames from input video
2. AI upscale each frame (2x or 4x)
3. Apply gamma correction (1.1) for brightness
4. Light Gaussian blur to smooth artifacts
5. Downscale to 1080x1080 using Lanczos
6. Reassemble with original audio

## Supported Input Formats

- MOV (ProRes, H.264, HEVC)
- MP4
- AVI
- MKV
- Most formats supported by FFmpeg

## Tips for Best Results

- **2x upscaling** is usually sufficient for TikTok → LinkedIn/X
- **4x upscaling** helps with heavily compressed sources
- **Test mode** (`--test`) processes 10 seconds for quick checks
- Keep sufficient storage space (5-10GB during processing)
- Close other GPU-intensive apps for faster processing

## Troubleshooting

**Dark output videos**: Already fixed with gamma correction (1.1)

**Out of memory**: Reduce tile size in script (default: 400)

**Slow processing**: Normal for AI upscaling, use 2x for faster results

**Missing FFmpeg**: Install with `brew install ffmpeg`

**Import errors**: Ensure all requirements installed:
```bash
pip install -r requirements.txt
```

## Why This Tool?

Social media platforms compress videos heavily:
- TikTok exports are often low quality
- Direct uploads to LinkedIn/X further degrade quality
- Aspect ratio changes can introduce artifacts

Up-Dupe solves this by:
- Using AI to reconstruct lost details
- Optimizing specifically for 1080x1080 output
- Preserving quality through the cross-platform workflow

## License

This project uses Real-ESRGAN which is under BSD-3-Clause license.

## Acknowledgments

- Real-ESRGAN by xinntao for the incredible upscaling models
- Optimized for social media creators and content managers
- Built for cross-platform content distribution workflows