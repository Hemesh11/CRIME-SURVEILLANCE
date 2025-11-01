# Pre-trained Models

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
python models/yolo/train.py \
    --data datasets/weapons/data.yaml \
    --model yolov8n.pt \
    --epochs 50 \
    --batch 16
```

### Train Violence Detector

```bash
python models/violence_detection/train.py \
    --data datasets/UCF-Crime \
    --epochs 50 \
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
