"""
MINIMAL FLASK CAMERA TEST
Simple Flask app that ONLY streams camera - no AI, no complexity
"""
from flask import Flask, Response
import cv2
import time

app = Flask(__name__)

# Global camera
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("ERROR: Camera not available!")
    exit(1)

print("✅ Camera opened successfully")

def generate():
    """Generate camera frames"""
    frame_num = 0
    while True:
        success, frame = camera.read()
        
        if not success:
            print(f"⚠️ Frame {frame_num} failed")
            time.sleep(0.1)
            continue
        
        frame_num += 1
        
        # Add frame counter
        cv2.putText(frame, f'Frame: {frame_num}', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Encode to JPEG
        ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        if not ret:
            continue
        
        # Yield frame
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
        
        time.sleep(0.033)  # 30 FPS

@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Minimal Camera Test</title>
        <style>
            body {
                margin: 0;
                padding: 20px;
                background: #000;
                font-family: Arial;
            }
            h1 {
                color: #0f0;
            }
            img {
                width: 100%;
                max-width: 800px;
                border: 3px solid #0f0;
            }
            .info {
                color: #fff;
                margin: 20px 0;
            }
        </style>
    </head>
    <body>
        <h1>✅ Minimal Flask Camera Test</h1>
        <div class="info">
            <p>If you see video below, Flask streaming works!</p>
            <p>If black screen, it's a browser issue.</p>
        </div>
        <img src="/video" id="vid">
        <div class="info">
            <p id="status">Loading...</p>
        </div>
        <script>
            const img = document.getElementById('vid');
            const status = document.getElementById('status');
            
            img.onload = () => {
                status.textContent = '✅ Video stream loaded!';
                status.style.color = '#0f0';
            };
            
            img.onerror = () => {
                status.textContent = '❌ Video stream failed!';
                status.style.color = '#f00';
            };
        </script>
    </body>
    </html>
    """

@app.route('/video')
def video():
    return Response(generate(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Starting minimal Flask camera test on http://localhost:5001")
    print("="*60 + "\n")
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
