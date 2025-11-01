# Weapon Detection Training & Integration Guide

## Current Status
✅ Weapon dataset downloaded (knife, pistol classes)
✅ Training script created
✅ Test script created
⏳ Model training pending
⏳ Integration pending

## Step 1: Train Weapon Detection Model

### Start Training
```powershell
cd c:\Users\hemes\Desktop\dosc
python train_weapon_model.py
```

### Training Options
- **Base Model**: Choose YOLOv8n (fastest, recommended for CPU)
- **Epochs**: 50 (default) - increase for better accuracy
- **Batch Size**: 16 (default) - reduce if out of memory
- **Image Size**: 640 (default)

### Training Time
- CPU: 30-60 minutes
- GPU: 5-15 minutes

### Output Location
```
models/weapon_detection/weapon_detector/weights/best.pt
```

## Step 2: Test Trained Model

### Validate on Dataset
```powershell
python test_weapon_model.py
# Choose option 1 for validation metrics
```

### Test on Webcam
```powershell
python test_weapon_model.py
# Choose option 2 for real-time testing
# Hold knife/gun toy to test detection
```

### Expected Results
- **Precision**: > 0.80 (80%)
- **Recall**: > 0.75 (75%)
- **mAP50**: > 0.85 (85%)

## Step 3: Integrate into Surveillance System

### Update EdgeProcessor Configuration

Edit `src/web/app.py` and add weapon detection config:

```python
processor_config = {
    'models': {
        'object_detection': {
            'enabled': True,
            'model': 'yolov8n',
            'confidence_threshold': 0.25,
            'device': 'cpu'
        },
        'weapon_detection': {  # ADD THIS
            'enabled': True,
            'model': 'models/weapon_detection/weapon_detector/weights/best.pt',
            'confidence_threshold': 0.40,  # Higher threshold for weapons
            'device': 'cpu',
            'classes': ['knife', 'pistol']
        },
        'violence_detection': {
            'enabled': False
        },
        'privacy_filter': {
            'enabled': False
        }
    }
}
```

### Update EdgeProcessor Class

Edit `edge/edge_processor.py` to add weapon detector:

**In `_initialize_models()` method:**
```python
# Add after object_detection initialization

# Initialize weapon detector
if weapon_config and weapon_config.get('enabled', False):
    try:
        from models.yolo.detect_objects import ObjectDetector
        model_path = weapon_config.get('model')
        self.weapon_detector = ObjectDetector(
            model_name=model_path,
            confidence_threshold=weapon_config.get('confidence_threshold', 0.4),
            device=weapon_config.get('device', 'cpu')
        )
        logger.info(f"✅ Weapon detector loaded: {model_path}")
    except Exception as e:
        logger.error(f"❌ Failed to load weapon detector: {e}")
        self.weapon_detector = None
else:
    self.weapon_detector = None
```

**In `process()` method:**
```python
# Add weapon detection after object detection
if self.weapon_detector:
    try:
        weapon_detections = self.weapon_detector.detect(frame)
        if weapon_detections:
            detections['weapons'] = weapon_detections
            # Draw weapon bounding boxes in RED
            for det in weapon_detections:
                x1, y1, x2, y2 = det['bbox']
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                label = f"WEAPON: {det['class_name']} {det['confidence']:.2f}"
                cv2.putText(frame, label, (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    except Exception as e:
        logger.error(f"Weapon detection error: {e}")
```

### Update FusionEngine Threat Assessment

Edit `fusion/fusion_engine.py` to raise threat level for weapons:

```python
def fuse(self, detections, sensor_data):
    """Assess threat level based on all inputs"""
    threat_level = 0
    threat_details = []
    
    # Check for weapons (HIGHEST PRIORITY)
    if 'weapons' in detections and detections['weapons']:
        threat_level = max(threat_level, 90)  # Critical threat
        for weapon in detections['weapons']:
            threat_details.append({
                'type': 'weapon',
                'severity': 'CRITICAL',
                'description': f"Weapon detected: {weapon['class_name']}",
                'confidence': weapon['confidence']
            })
    
    # Existing object detection logic...
    if 'objects' in detections:
        for obj in detections['objects']:
            if obj['class_name'] == 'person':
                threat_level = max(threat_level, 30)
    
    # Violence detection...
    # etc.
    
    return {
        'threat_level': threat_level,
        'threat_details': threat_details,
        'timestamp': datetime.now().isoformat()
    }
```

## Step 4: Restart and Test Complete System

### Restart Flask Server
```powershell
# Stop current server (Ctrl+C)
python src\web\app.py
```

### Access Dashboard
```
http://localhost:5000
```

### Test Weapon Detection
1. Open dashboard in browser
2. Hold toy knife/gun to camera
3. **Expected behavior:**
   - Red bounding box around weapon
   - Label: "WEAPON: knife" or "WEAPON: pistol"
   - Threat level spikes to 90+
   - Alert triggered: "Critical threat detected"
   - Alert panel shows weapon details

### Check Logs
```
[INFO] ✅ Object detector loaded
[INFO] ✅ Weapon detector loaded: models/weapon_detection/.../best.pt
[INFO] Processing frame...
[WARNING] Weapon detected: knife (confidence: 0.87)
[ALERT] Critical threat detected - Weapon: knife
```

## Troubleshooting

### Model Not Found
```
❌ ERROR: Model not found at models/weapon_detection/...
```
**Solution**: Complete Step 1 (training) first

### Low Detection Rate
**Symptoms**: Weapons not detected or low confidence
**Solutions**:
- Lower confidence threshold: 0.40 → 0.25
- Re-train with more epochs (100 instead of 50)
- Add more training data
- Use larger model (yolov8s instead of yolov8n)

### False Positives
**Symptoms**: Non-weapons detected as weapons
**Solutions**:
- Increase confidence threshold: 0.40 → 0.55
- Review training data quality
- Add negative examples to dataset

### Out of Memory
**Symptoms**: Training crashes with memory error
**Solutions**:
- Reduce batch size: 16 → 8 → 4
- Use smaller model: yolov8n
- Close other programs

## Performance Benchmarks

### Object Detection (YOLOv8n)
- FPS: 15-20 on CPU
- Latency: 50-70ms per frame
- Detects: 80 COCO classes

### Weapon Detection (Custom YOLOv8n)
- FPS: 15-20 on CPU
- Latency: 50-70ms per frame  
- Detects: knife, pistol

### Combined System
- FPS: 8-12 on CPU (both models running)
- Latency: ~120ms per frame
- Recommended: Run models alternating frames

## Next Steps After Integration

1. **Tune Detection Parameters**
   - Adjust confidence thresholds
   - Test with different lighting conditions
   - Test with various weapon types

2. **Add Alert Actions**
   - Configure email alerts for weapons
   - Add SMS notifications
   - Trigger buzzer/siren

3. **Improve Model**
   - Collect more training data
   - Add more weapon classes (rifle, etc.)
   - Fine-tune on real deployment environment

4. **Performance Optimization**
   - Consider GPU deployment
   - Implement frame skipping
   - Use model quantization

## Important Notes

⚠️ **Ethical Use**: This system is for security purposes only. Ensure compliance with local laws.

⚠️ **Privacy**: Weapon detection processes video locally. No data transmitted unless alerts configured.

⚠️ **Accuracy**: Model trained on dataset images. Real-world performance may vary. Always verify alerts.

⚠️ **Testing**: Test thoroughly before production deployment. Use toy weapons for testing.

## File Structure After Integration

```
dosc/
├── models/
│   └── weapon_detection/
│       └── weapon_detector/
│           └── weights/
│               ├── best.pt          # ← Trained weapon model
│               └── last.pt
├── datasets/
│   └── weapons/
│       ├── train/
│       ├── valid/
│       ├── test/
│       └── data.yaml
├── edge/
│   └── edge_processor.py            # ← Updated with weapon detector
├── fusion/
│   └── fusion_engine.py             # ← Updated threat assessment
├── src/web/
│   └── app.py                       # ← Updated config
├── train_weapon_model.py            # ← Training script
└── test_weapon_model.py             # ← Testing script
```

## Summary

✅ **Step 1**: Run `python train_weapon_model.py` (30-60 min)
✅ **Step 2**: Test with `python test_weapon_model.py`
✅ **Step 3**: Update app.py, edge_processor.py, fusion_engine.py
✅ **Step 4**: Restart server and test live detection

**Result**: Complete Smart Surveillance System with weapon detection! 🎯
