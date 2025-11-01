# 🌐 Web Dashboard Guide

## Overview
The web dashboard provides a **real-time monitoring interface** for the Smart Surveillance System with:
- 📹 Live camera feed with detections
- 📊 System statistics and performance metrics
- 📡 IoT sensor readings (PIR, sound, vibration, RFID)
- 🚨 Alert history with threat levels
- 📈 Detection timeline chart
- 🎛️ System controls (start/stop/reset)

## File Structure
```
src/web/
├── app.py                    # Flask server (main backend)
├── templates/
│   └── dashboard.html        # Dashboard HTML
└── static/
    ├── css/
    │   └── style.css         # Dashboard styles
    └── js/
        └── dashboard.js      # Real-time updates
```

## Installation

### 1. Install Python Dependencies
```bash
# Make sure Flask and Flask-CORS are installed
pip install flask flask-cors

# Or install all requirements
pip install -r requirements.txt
```

### 2. Verify Configuration
Check `config/config.yaml` for camera and alert settings.

## Running the Dashboard

### Option 1: Standalone Dashboard
```bash
# From project root
cd src/web
python app.py
```

Access at: **http://localhost:5000**

### Option 2: With Main Application
```bash
# From project root
python main.py --mode production --web
```

This starts both the surveillance system AND web dashboard together.

## Dashboard Features

### 1. **Live Video Feed**
- Real-time camera stream with annotations
- Bounding boxes on detected objects
- Threat level indicator bar
- **Fullscreen mode**: Click ⛶ button
- **Take Snapshot**: Click 📸 button

### 2. **Statistics Cards**
- **Total Detections**: Count of all objects detected
- **Total Alerts**: Number of threat alerts triggered
- **System Uptime**: How long system has been running
- **FPS**: Current frames per second

### 3. **Current Detections**
- Live list of detected objects
- Confidence scores with visual bars
- Auto-updates every 2 seconds

### 4. **IoT Sensors**
- **PIR Motion**: ACTIVE/Inactive
- **Sound Level**: Decibels (dB)
- **Vibration**: DETECTED/Normal
- **RFID**: Card ID or "No Card"

### 5. **Alerts History**
- Recent threat alerts (up to 100)
- Threat level percentage
- Timestamp
- Detection details
- Color-coded severity:
  - 🔴 Red: Critical (>90%)
  - 🟡 Yellow: Warning (70-90%)
  - 🔵 Blue: Info (<70%)

### 6. **Detection Timeline**
- Real-time chart showing detection trends
- Updates every 5 seconds
- Shows last 20 data points

### 7. **System Controls**
- **Start System**: Initialize camera and sensors
- **Stop System**: Shutdown surveillance
- **Reset Stats**: Clear statistics and alerts history

## API Endpoints

The dashboard communicates with these backend APIs:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard HTML page |
| `/video_feed` | GET | Live video stream (MJPEG) |
| `/api/status` | GET | System status (running/stopped) |
| `/api/stats` | GET | System statistics |
| `/api/detections` | GET | Latest detections |
| `/api/sensors` | GET | Sensor readings |
| `/api/alerts?limit=50` | GET | Alerts history |
| `/api/control/<action>` | POST | Control system (start/stop/reset) |
| `/api/camera/snapshot` | GET | Current frame snapshot (JPEG) |

### Example API Usage

#### Get Current Detections
```bash
curl http://localhost:5000/api/detections
```

Response:
```json
{
  "timestamp": "2024-01-15T10:30:45",
  "detections": [
    {
      "label": "person",
      "confidence": 0.92,
      "bbox": [100, 150, 300, 500]
    }
  ]
}
```

#### Start System
```bash
curl -X POST http://localhost:5000/api/control/start
```

## Network Access

### Local Network Access
To access from other devices on your network:

1. Find your IP address:
   ```bash
   # Windows
   ipconfig
   
   # Linux/Mac
   ifconfig
   ```

2. Open dashboard at: `http://<YOUR_IP>:5000`

### Edit Host/Port
In `src/web/app.py`, modify:
```python
if __name__ == '__main__':
    run_server(host='0.0.0.0', port=5000, debug=True)
```

- `host='0.0.0.0'`: Accept connections from any IP
- `host='127.0.0.1'`: Local only
- `port=5000`: Change port number

## Performance Tips

### 1. Adjust Update Interval
In `static/js/dashboard.js`:
```javascript
const UPDATE_INTERVAL = 2000; // 2 seconds (increase for slower updates)
```

### 2. Reduce Video Quality
In `app.py`:
```python
cv2.imencode('.jpg', processed_frame,
             [cv2.IMWRITE_JPEG_QUALITY, 85])  # Lower = smaller size
```

### 3. Limit Alerts History
```python
self.alerts_history = self.alerts_history[:50]  # Keep only 50 alerts
```

## Troubleshooting

### Issue: "No module named flask"
**Solution:**
```bash
pip install flask flask-cors
```

### Issue: "Camera not working"
**Solutions:**
1. Check camera ID in config/config.yaml
2. Test camera: `python -c "import cv2; print(cv2.VideoCapture(0).read())"`
3. On Linux, check permissions: `sudo usermod -a -G video $USER`

### Issue: "Import errors from edge/models modules"
**Solution:** Make sure you're running from project root:
```bash
cd c:\Users\hemes\Desktop\dosc
python src/web/app.py
```

### Issue: "Video feed shows black screen"
**Solutions:**
1. Check if main.py is running
2. Verify camera_id in config
3. Check console for errors

### Issue: "Sensors show '--'"
**Explanation:** IoT sensors only work on Raspberry Pi with GPIO pins. On desktop, they show dummy values.

### Issue: "Dashboard not updating"
**Solutions:**
1. Check browser console (F12) for JavaScript errors
2. Verify Flask server is running
3. Check network tab for API responses

## Security Notes

⚠️ **Important for Production:**

1. **Change default host** (don't expose to public internet without authentication):
   ```python
   run_server(host='127.0.0.1')  # Local only
   ```

2. **Add authentication** (recommended for production)
3. **Use HTTPS** for secure communication
4. **Enable CORS** only for trusted domains
5. **Implement rate limiting** to prevent API abuse

## Customization

### Change Theme Colors
Edit `static/css/style.css`:
```css
:root {
    --primary-color: #3b82f6;  /* Blue */
    --danger-color: #ef4444;   /* Red */
    --success-color: #10b981;  /* Green */
}
```

### Modify Update Frequency
Edit `static/js/dashboard.js`:
```javascript
const UPDATE_INTERVAL = 2000;  // milliseconds
```

### Add Custom Metrics
1. Add backend route in `app.py`:
   ```python
   @app.route('/api/custom')
   def get_custom():
       return jsonify({'data': 'value'})
   ```

2. Add frontend update in `dashboard.js`:
   ```javascript
   async function updateCustom() {
       const data = await fetchAPI('/api/custom');
       // Update DOM
   }
   ```

## Screenshots

### Dashboard Layout
```
┌─────────────────────────────────────────────┐
│  🛡️ Smart Surveillance Dashboard           │
│  [Start] [Stop] [Reset]           ● Running │
├─────────────────────────────────────────────┤
│  📊 Total: 150  ⚠️ Alerts: 3  ⏱️ 02:30:45   │
├─────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌──────────────────┐  │
│  │  📹 Live Feed   │  │ 🎯 Detections    │  │
│  │                 │  │ • Person (92%)   │  │
│  │  [Video Stream] │  │ • Car (85%)      │  │
│  │                 │  │                  │  │
│  └─────────────────┘  └──────────────────┘  │
│  ┌─────────────────┐  ┌──────────────────┐  │
│  │ 📡 Sensors      │  │ 🚨 Alerts        │  │
│  │ PIR: ACTIVE     │  │ [Alert List]     │  │
│  │ Sound: 65 dB    │  │                  │  │
│  └─────────────────┘  └──────────────────┘  │
│  ┌─────────────────────────────────────────┐│
│  │  📈 Detection Timeline Chart            ││
│  └─────────────────────────────────────────┘│
└─────────────────────────────────────────────┘
```

## Next Steps

1. ✅ Dashboard is now ready at `src/web/`
2. Start the server: `python src/web/app.py`
3. Open browser: http://localhost:5000
4. Click "Start System" to begin surveillance
5. Monitor real-time detections and alerts

## Support

For issues or questions:
- Check logs in `logs/` directory
- Enable debug mode: `app.run(debug=True)`
- Review Flask console output
- Check browser console (F12)

---

**🎉 Dashboard Ready! Access at http://localhost:5000**
