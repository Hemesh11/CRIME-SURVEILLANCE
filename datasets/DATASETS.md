# Datasets for Training and Testing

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
