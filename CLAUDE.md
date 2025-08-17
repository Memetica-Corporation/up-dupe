# Video Upscaling Project with BasicVSR++

## Project Overview
This project implements video upscaling using BasicVSR++, a state-of-the-art video super-resolution model. Videos are processed from the `incoming/` directory and output to `completed/` directory at original resolution after upscaling.

## Project Structure
```
up-dupe/
├── incoming/       # Input videos to be processed
├── completed/      # Processed videos (upscaled then downscaled to original size)
├── src/           # Source code
├── venv/          # Python virtual environment
├── requirements.txt
├── README.md
└── CLAUDE.md      # This file
```

## Workflow
1. Place video files in `incoming/` directory
2. Run the upscaling script
3. BasicVSR++ upscales the video (e.g., 2x or 4x)
4. Video is downscaled back to original resolution
5. Processed video is saved to `completed/` directory

## Key Technologies
- **BasicVSR++**: Advanced video super-resolution model
- **Python**: Primary programming language
- **PyTorch**: Deep learning framework
- **OpenCV/FFmpeg**: Video processing

## Setup Instructions
1. Activate virtual environment: `source venv/bin/activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Download BasicVSR++ pretrained models
4. Configure processing parameters in config file

## Processing Pipeline
1. **Input**: Low-quality video from `incoming/`
2. **Upscaling**: BasicVSR++ enhances video quality (2x/4x resolution)
3. **Downscaling**: Resize back to original dimensions
4. **Output**: Enhanced video at original size in `completed/`

## Why Upscale then Downscale?
This approach improves video quality by:
- Reducing noise and artifacts
- Enhancing details and sharpness
- Improving temporal consistency
- Creating cleaner frames even at original resolution

## Important Notes
- Ensure sufficient GPU memory for video processing
- Processing time depends on video length and resolution
- Supports common video formats (mp4, avi, mov, mkv)
- Maintains original aspect ratio and frame rate

## Development Commands
```bash
# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt

# Run the upscaling script
python src/upscale.py

# Process specific video
python src/upscale.py --input incoming/video.mp4

# Run tests
pytest tests/

# Deactivate virtual environment
deactivate
```

## Model Configuration
BasicVSR++ supports different configurations:
- **REDS**: Trained on REDS dataset (good for general use)
- **Vimeo-90K**: Trained on Vimeo dataset (good for natural videos)
- **NTIRE 2021**: Competition-winning model

## Performance Considerations
- GPU recommended (CUDA-enabled)
- Batch processing for multiple videos
- Adjustable quality/speed trade-offs
- Memory usage scales with video resolution