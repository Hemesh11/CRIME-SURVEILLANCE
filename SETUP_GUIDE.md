# 🚀 Complete Setup Guide

## Table of Contents
- [Prerequisites](#prerequisites)
- [Hardware Setup](#hardware-setup)
- [Software Installation](#software-installation)
- [Configuration](#configuration)
- [Running the System](#running-the-system)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### What You Need

#### 1. **Hardware (for actual deployment)**
- **Edge Device**: Raspberry Pi 4 (4GB+ RAM) or Jetson Nano
- **Camera**: USB Webcam or IP Camera
- **IoT Sensors** (optional for full functionality):
  - PIR Motion Sensor (HC-SR501)
  - Sound Sensor (KY-038)
  - Vibration Sensor (SW-420)
  - RFID Module (RC522)
  - Buzzer module
  - LEDs (Red and Green)
  - Breadboard and jumper wires

#### 2. **Software**
- Python 3.8 or higher
- pip (Python package manager)
- Git
- 8GB+ available disk space (for models and datasets)

#### 3. **Accounts** (for alerts and cloud)
- Email account (Gmail recommended) with App Password
- Cloud account: AWS/GCP/Azure (optional)
- Twilio account (optional, for SMS)

---

## Hardware Setup

### Raspberry Pi / Jetson Nano Wiring

```
Pin Connections:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Component         │ GPIO Pin  │ Physical Pin
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PIR Sensor (OUT)  │ GPIO 17   │ Pin 11
Sound Sensor (DO) │ GPIO 27   │ Pin 13
Vibration (DO)    │ GPIO 22   │ Pin 15
Buzzer (+)        │ GPIO 23   │ Pin 16
LED Green (+)     │ GPIO 25   │ Pin 22
LED Red (+)       │ GPIO 24   │ Pin 18
All GND           │ GND       │ Pin 6, 9, 14...
All VCC           │ 5V/3.3V   │ Pin 2, 4 (5V)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Camera Connection
- **USB Webcam**: Plug into USB port
- **Raspberry Pi Camera**: Connect to CSI port
- **IP Camera**: Note down RTSP URL

---

## Software Installation

### Step 1: Clone Repository

```powershell
cd C:\Users\hemes\Desktop\dosc
```

### Step 2: Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get execution policy error:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install Dependencies

```powershell
pip install -r requirements.txt
```

**Note**: Installation may take 10-20 minutes depending on your internet speed.

### Step 5: Download Pre-trained Models

```powershell
python datasets/download_datasets.py
```

This will download:
- YOLOv8 weights
- Sample datasets
- Pre-trained model checkpoints

---

## Configuration

### Step 1: Edit Main Configuration

Open `config/config.yaml` and update:

#### Camera Settings
```yaml
edge:
  camera:
    source: 0  # Change to your camera index or RTSP URL
    resolution: [1280, 720]
    fps: 30
```

#### Email Settings (for alerts)
```yaml
alerts:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your-email@gmail.com"
    sender_password: "your-app-password"  # Get from Gmail security settings
    recipients:
      - "recipient1@example.com"
      - "recipient2@example.com"
```

**How to get Gmail App Password:**
1. Go to Google Account → Security
2. Enable 2-Step Verification
3. Go to "App passwords"
4. Generate password for "Mail"
5. Copy and paste in config

#### Sensor Settings
```yaml
sensors:
  enabled: true  # Set false if no hardware sensors
  
  pir:
    enabled: true  # Set true if PIR sensor connected
    gpio_pin: 17
  
  sound:
    enabled: true  # Set true if sound sensor connected
    gpio_pin: 27
```

### Step 2: Test Configuration

```powershell
python -c "import yaml; print(yaml.safe_load(open('config/config.yaml')))"
```

---

## Running the System

### Option 1: Demo Mode (Webcam Only)

Run with just your webcam - no sensors needed:

```powershell
python main.py --mode demo
```

### Option 2: Full System (With Sensors)

On Raspberry Pi / Jetson Nano:

```bash
sudo python main.py --mode production
```

### Option 3: Test Individual Components

**Test Camera:**
```powershell
python edge/camera_stream.py
```

**Test Object Detection:**
```powershell
python models/yolo/detect_objects.py
```

**Test Sensors:**
```powershell
python edge/sensor_reader.py
```

**Test Privacy Filter:**
```powershell
python edge/privacy_filter.py
```

**Test Alert System:**
```powershell
python alerts/alert_manager.py
```

---

## System Controls

While the system is running:

- **'q'**: Quit the system
- **'s'**: Take screenshot
- **'r'**: Reset statistics
- **'p'**: Pause/Resume

---

## Expected Output

When you run the system, you should see:

```
============================================================
🧠 Smart Surveillance System Initializing...
============================================================
2025-10-25 10:30:15 - INFO - Configuration loaded from config/config.yaml
2025-10-25 10:30:15 - INFO - Initializing video stream from source: 0
2025-10-25 10:30:16 - INFO - Initializing privacy filter (face blurring)
2025-10-25 10:30:16 - INFO - Initializing edge processor with AI models...
2025-10-25 10:30:18 - INFO - ✓ Object detector loaded
2025-10-25 10:30:19 - INFO - ✓ All components initialized successfully
2025-10-25 10:30:20 - INFO - 🚀 Starting Smart Surveillance System...
2025-10-25 10:30:21 - INFO - ✓ System running. Press 'q' to quit.
```

---

## Troubleshooting

### Issue 1: Camera not detected

**Error**: `Failed to open video source`

**Solution**:
```powershell
# Test camera index
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"
```

Try different indices: 0, 1, 2...

### Issue 2: CUDA/GPU errors

**Error**: `CUDA not available`

**Solution**: The system will automatically fall back to CPU. To use GPU:
1. Install CUDA Toolkit
2. Install PyTorch with CUDA:
```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue 3: Import errors

**Error**: `ModuleNotFoundError: No module named 'xyz'`

**Solution**:
```powershell
pip install xyz
```

Or reinstall all:
```powershell
pip install -r requirements.txt --force-reinstall
```

### Issue 4: Permission denied (Raspberry Pi)

**Error**: `Permission denied: /dev/gpiomem`

**Solution**:
```bash
sudo usermod -a -G gpio $USER
sudo reboot
```

### Issue 5: Email not sending

**Checklist**:
- ✓ Gmail App Password generated (not regular password)
- ✓ 2-Step Verification enabled
- ✓ Correct SMTP settings
- ✓ Firewall not blocking port 587

### Issue 6: Low FPS

**Solutions**:
1. Use smaller YOLO model: Change `yolov8n` in config
2. Reduce resolution: `[640, 480]`
3. Increase frame_skip: `frame_skip: 2`
4. Disable some models

---

## Performance Optimization

### For Raspberry Pi

Edit `config/config.yaml`:

```yaml
models:
  object_detection:
    model: "yolov8n"  # Use nano model
    device: "cpu"

performance:
  frame_skip: 2  # Process every 2nd frame
  max_concurrent_streams: 1
  enable_gpu: false
```

### For Desktop/Laptop

```yaml
models:
  object_detection:
    model: "yolov8s"  # Use small/medium model
    device: "cuda"  # If GPU available

performance:
  frame_skip: 1  # Process every frame
  enable_gpu: true
```

---

## Next Steps

After successful installation:

1. **Test all components** individually
2. **Run demo mode** with webcam
3. **Configure alerts** (email/SMS)
4. **Connect sensors** (if available)
5. **Run full system**
6. **Access dashboard** at `http://localhost:5000`

---

## Additional Resources

- **YOLOv8 Documentation**: https://docs.ultralytics.com/
- **OpenCV Tutorials**: https://docs.opencv.org/
- **Raspberry Pi GPIO**: https://pinout.xyz/
- **Project Issues**: [GitHub Issues](https://github.com/yourusername/smart-surveillance/issues)

---

## Support

If you encounter issues:

1. Check logs in `logs/system.log`
2. Run individual component tests
3. Check hardware connections
4. Verify configuration file
5. Create an issue on GitHub

---

**Happy Monitoring! 🚀**
