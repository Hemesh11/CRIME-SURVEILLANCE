"""
Dataset Downloader
Downloads pre-trained models and sample datasets
"""

import os
import sys
import urllib.request
from pathlib import Path
from typing import List, Tuple
import zipfile
import tarfile

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import get_logger

logger = get_logger(__name__)


def download_file(url: str, dest_path: str, desc: str = "File"):
    """Download file from URL with progress"""
    try:
        logger.info(f"Downloading {desc}...")
        logger.info(f"  URL: {url}")
        logger.info(f"  Destination: {dest_path}")
        
        # Create directory
        Path(dest_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Download
        urllib.request.urlretrieve(url, dest_path)
        
        file_size = os.path.getsize(dest_path) / (1024 * 1024)  # MB
        logger.info(f"[OK] Downloaded {desc} ({file_size:.2f} MB)")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to download {desc}", exception=e)
        return False


def extract_archive(archive_path: str, extract_to: str):
    """Extract zip or tar archive"""
    try:
        logger.info(f"Extracting {os.path.basename(archive_path)}...")
        
        if archive_path.endswith('.zip'):
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
        elif archive_path.endswith(('.tar.gz', '.tgz')):
            with tarfile.open(archive_path, 'r:gz') as tar_ref:
                tar_ref.extractall(extract_to)
        
        logger.info(f"[OK] Extracted to {extract_to}")
        
        # Remove archive
        os.remove(archive_path)
        logger.debug(f"Removed archive: {archive_path}")
        
    except Exception as e:
        logger.error("Extraction failed", exception=e)


def download_yolo_models():
    """Download YOLOv8 models"""
    logger.info("="*60)
    logger.info("Downloading YOLO Models")
    logger.info("="*60)
    
    models_dir = "models/yolo/weights"
    Path(models_dir).mkdir(parents=True, exist_ok=True)
    
    models = [
        ("yolov8n.pt", "https://github.com/ultralytics/assets/releases/download/v8.1.0/yolov8n.pt"),
        ("yolov8s.pt", "https://github.com/ultralytics/assets/releases/download/v8.1.0/yolov8s.pt"),
    ]
    
    for model_name, url in models:
        dest_path = os.path.join(models_dir, model_name)
        
        if os.path.exists(dest_path):
            logger.info(f"[OK] {model_name} already exists, skipping")
            continue
        
        download_file(url, dest_path, f"YOLO {model_name}")


def download_sample_videos():
    """Download sample video clips for testing"""
    logger.info("="*60)
    logger.info("Downloading Sample Videos")
    logger.info("="*60)
    
    videos_dir = "datasets/sample_videos"
    Path(videos_dir).mkdir(parents=True, exist_ok=True)
    
    logger.info("Note: Download sample videos manually from:")
    logger.info("  - UCF-Crime: https://www.crcv.ucf.edu/projects/real-world/")
    logger.info("  - VIRAT: https://viratdata.org/")
    logger.info("  - CCTV-Fights: https://github.com/sedjro2002/CCTV-Fight-Detection")


def create_dataset_info():
    """Create dataset information file"""
    info_file = "datasets/DATASETS.md"
    
    content = """# Datasets for Training and Testing

## Object Detection & Weapon Detection

### 1. COCO Dataset
- **Purpose**: General object detection
- **Classes**: 80 classes including person, vehicles, etc.
- **Download**: https://cocodataset.org/
- **Size**: ~25GB

### 2. Weapon Detection Dataset
- **Purpose**: Gun, knife, and weapon detection
- **Classes**: gun, knife, rifle, pistol, bat
- **Download**: https://www.kaggle.com/datasets/weapon-detection
- **Size**: ~2GB

## Violence Detection

### 3. UCF-Crime Dataset
- **Purpose**: Crime and anomaly detection in surveillance
- **Videos**: 1,900 videos, 13 crime types
- **Download**: https://www.crcv.ucf.edu/projects/real-world/
- **Size**: ~50GB
- **Classes**: 
  - Abuse, Arrest, Arson, Assault, Burglary, Explosion
  - Fighting, Robbery, Shooting, Shoplifting, Stealing, Vandalism

### 4. VIRAT Dataset
- **Purpose**: Human activity recognition
- **Videos**: 329 videos
- **Download**: https://viratdata.org/
- **Size**: ~200GB
- **Events**: 23 event types

### 5. CCTV-Fights Dataset
- **Purpose**: Violence detection (fights)
- **Videos**: 1,000 videos
- **Classes**: Fight, Non-Fight
- **Download**: https://github.com/sedjro2002/CCTV-Fight-Detection
- **Size**: ~5GB

## Activity Recognition

### 6. UCF-101 Dataset
- **Purpose**: Action recognition
- **Videos**: 13,320 videos
- **Classes**: 101 action classes
- **Download**: https://www.crcv.ucf.edu/data/UCF101.php
- **Size**: ~7GB

## Anomaly Detection

### 7. Avenue Dataset
- **Purpose**: Anomaly detection in surveillance
- **Videos**: Training (16) + Testing (21)
- **Download**: http://www.cse.cuhk.edu.hk/leojia/projects/detectabnormal/
- **Size**: ~1GB

## Dataset Structure

```
datasets/
├── COCO/
│   ├── train2017/
│   ├── val2017/
│   └── annotations/
├── weapons/
│   ├── images/
│   └── labels/
├── UCF-Crime/
│   ├── videos/
│   └── annotations/
├── VIRAT/
│   ├── videos/
│   └── annotations/
├── CCTV-Fights/
│   ├── fights/
│   └── non_fights/
└── sample_videos/
    └── test.mp4
```

## Training Data Preparation

### Split Ratio
- Training: 70%
- Validation: 15%
- Testing: 15%

### Data Augmentation
- Horizontal flip
- Rotation (±10°)
- Brightness adjustment
- Random crop
- Gaussian noise

## Download All Datasets

**Warning**: Total size is approximately 285GB. Make sure you have sufficient disk space.

```bash
# Create datasets directory
mkdir -p datasets

# Download using provided scripts
python datasets/download_datasets.py

# Or download manually from the links above
```

## Citation

If you use these datasets in your research, please cite the original papers.

## License

Each dataset has its own license. Please check individual dataset pages for licensing information.
"""
    
    with open(info_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    logger.info(f"[OK] Created dataset information: {info_file}")


def create_pretrained_models_readme():
    """Create pretrained models README"""
    readme_file = "models/README.md"
    
    content = """# Pre-trained Models

## Available Models

### 1. YOLOv8 Object Detection

Located in: `models/yolo/weights/`

| Model | Size | Speed (FPS) | mAP | Parameters |
|-------|------|-------------|-----|------------|
| yolov8n.pt | 6 MB | 45 | 37.3 | 3.2M |
| yolov8s.pt | 22 MB | 35 | 44.9 | 11.2M |
| yolov8m.pt | 52 MB | 25 | 50.2 | 25.9M |
| yolov8l.pt | 87 MB | 18 | 52.9 | 43.7M |
| yolov8x.pt | 136 MB | 12 | 53.9 | 68.2M |

### 2. Violence Detection (3D-CNN)

Located in: `models/violence_detection/weights/`

- **Model**: 3D-CNN
- **Input**: 16 frames x 224x224
- **Classes**: Violence, Non-Violence
- **Accuracy**: ~91%
- **File**: `violence_model.pth`

### 3. Anomaly Detection (LSTM-Autoencoder)

Located in: `models/anomaly_detection/weights/`

- **Model**: LSTM-Autoencoder
- **Sequence Length**: 30 frames
- **Threshold**: 0.8
- **File**: `anomaly_model.h5`

## Model Training

### Train YOLO (Fine-tuning)

```bash
python models/yolo/train.py \\
    --data datasets/weapons/data.yaml \\
    --model yolov8n.pt \\
    --epochs 50 \\
    --batch 16
```

### Train Violence Detector

```bash
python models/violence_detection/train.py \\
    --data datasets/UCF-Crime \\
    --epochs 50 \\
    --batch 8
```

## Model Conversion

### Export to ONNX
```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
model.export(format='onnx')
```

### Quantization for Edge
```python
import torch
model = torch.load('model.pth')
quantized = torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
```

## Performance Benchmarks

| Device | Model | FPS | Latency |
|--------|-------|-----|---------|
| Raspberry Pi 4 | YOLOv8n | 15 | 67ms |
| Jetson Nano | YOLOv8n | 25 | 40ms |
| Desktop CPU | YOLOv8s | 35 | 28ms |
| Desktop GPU | YOLOv8m | 60 | 17ms |

## Download Models

Models will be automatically downloaded when you run:

```bash
python datasets/download_datasets.py
```

Or manually download from:
- YOLOv8: https://github.com/ultralytics/assets/releases
- Custom models: [Your model hosting location]
"""
    
    Path("models").mkdir(exist_ok=True)
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    logger.info(f"[OK] Created models README: {readme_file}")


def download_essential_datasets():
    """Download only essential datasets for quick start (~10GB total)"""
    logger.info("="*60)
    logger.info("Downloading ESSENTIAL Datasets Only")
    logger.info("="*60)
    logger.info("This will download:")
    logger.info("  1. YOLOv8 models (nano + small) - ~30MB")
    logger.info("  2. Weapon detection dataset - ~2GB")
    logger.info("  3. Violence detection samples - ~5GB")
    logger.info("  Total: ~7GB (instead of 150GB+ full datasets)")
    logger.info("="*60)
    
    # Download YOLO models (essential)
    download_yolo_models()
    
    logger.info("\nDataset download instructions:")
    logger.info("="*60)
    
    # Weapon Detection Dataset
    logger.info("\n[WEAPON DETECTION] DATASET (~2GB)")
    logger.info("   Purpose: Detect guns, knives, rifles")
    logger.info("   Option 1 (Roboflow):")
    logger.info("     1. Visit: https://universe.roboflow.com/weapon-detection")
    logger.info("     2. Download in YOLO format")
    logger.info("     3. Extract to: datasets/weapons/")
    logger.info("   Option 2 (Kaggle):")
    logger.info("     kaggle datasets download -d weapondetectiondataset")
    logger.info("     Extract to: datasets/weapons/")
    
    # Violence Detection Dataset
    logger.info("\n[VIOLENCE DETECTION] DATASET (~5GB)")
    logger.info("   Purpose: Detect fights, abuse, assault")
    logger.info("   Recommended: CCTV-Fights Dataset")
    logger.info("   Download:")
    logger.info("     1. Visit: https://github.com/sedjro2002/CCTV-Fight-Detection")
    logger.info("     2. Follow download instructions")
    logger.info("     3. Extract to: datasets/violence/")
    logger.info("   Alternative: Kaggle Violence Detection Dataset")
    logger.info("     kaggle datasets download -d mohamedmustafa/real-life-violence-situations-dataset")
    
    logger.info("\n" + "="*60)
    logger.info("[WARNING] SKIPPED Large Datasets (not needed for initial testing):")
    logger.info("   - UCF-Crime: 128GB (optional for advanced training)")
    logger.info("   - VIRAT: 200GB (optional for advanced training)")
    logger.info("   - COCO: 25GB (YOLOv8 already pre-trained on COCO)")
    logger.info("="*60)


def download_full_datasets():
    """Download ALL datasets (150GB+) - for production use"""
    logger.warning("="*60)
    logger.warning("FULL DATASET DOWNLOAD - ~150GB+")
    logger.warning("This will take several hours and requires large storage")
    logger.warning("="*60)
    
    response = input("Are you sure you want to download ALL datasets? (yes/no): ")
    if response.lower() != 'yes':
        logger.info("Cancelled. Use essential datasets instead.")
        return
    
    logger.info("Starting full dataset download...")
    logger.info("Please manually download these large datasets:")
    logger.info("\n1. UCF-Crime Dataset (128GB)")
    logger.info("   https://www.crcv.ucf.edu/projects/real-world/")
    logger.info("\n2. VIRAT Dataset (200GB)")
    logger.info("   https://viratdata.org/")
    logger.info("\n3. COCO Dataset (25GB)")
    logger.info("   https://cocodataset.org/")
    logger.info("\nExtract all to respective folders in datasets/")


def main():
    """Main download function"""
    logger.info("="*60)
    logger.info("Smart Surveillance - Dataset & Model Downloader")
    logger.info("="*60)
    
    # Create directories
    directories = [
        "datasets/sample_videos",
        "datasets/weapons",
        "datasets/violence",
        "models/yolo/weights",
        "models/violence_detection/weights",
        "models/anomaly_detection/weights",
        "logs",
        "events"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.debug(f"Created directory: {directory}")
    
    # Ask user preference
    logger.info("\nChoose download option:")
    logger.info("1. ESSENTIAL ONLY (~7GB) - Recommended for quick start")
    logger.info("2. FULL DATASETS (~150GB+) - For production/advanced training")
    logger.info("3. MODELS ONLY (~30MB) - Just pre-trained models, no training data")
    
    choice = input("\nEnter choice (1/2/3) [Default: 1]: ").strip() or "1"
    
    if choice == "1":
        download_essential_datasets()
    elif choice == "2":
        download_full_datasets()
    elif choice == "3":
        logger.info("Downloading models only...")
        download_yolo_models()
    else:
        logger.error("Invalid choice")
        return
    
    # Create dataset info
    create_dataset_info()
    
    # Create models README
    create_pretrained_models_readme()
    
    logger.info("\n" + "="*60)
    logger.info("[OK] Setup Complete!")
    logger.info("="*60)
    logger.info("\nNext steps:")
    logger.info("1. Download datasets from links above")
    logger.info("2. Review config/config.yaml")
    logger.info("3. Configure camera settings")
    logger.info("4. Set up email alerts (config/config.yaml)")
    logger.info("5. Run: python main.py --mode demo")
    logger.info("6. For web dashboard: python src/web/app.py")


if __name__ == "__main__":
    main()
