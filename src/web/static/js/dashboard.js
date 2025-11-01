// Dashboard JavaScript
console.log('Dashboard loaded');

// API Base URL
const API_BASE = window.location.origin;

// Update intervals
const UPDATE_INTERVAL = 2000; // 2 seconds
let updateIntervals = [];

// Chart instance
let detectionChart = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    console.log('Initializing dashboard...');
    
    // Setup event listeners
    setupEventListeners();
    
    // Start updates
    startUpdates();
    
    // Initialize chart
    initChart();
    
    // Check initial status
    updateSystemStatus();
    
    console.log('Dashboard ready - video should be visible');
});

// Event Listeners
function setupEventListeners() {
    // Control buttons
    document.getElementById('startBtn').addEventListener('click', () => controlSystem('start'));
    document.getElementById('stopBtn').addEventListener('click', () => controlSystem('stop'));
    document.getElementById('resetBtn').addEventListener('click', () => controlSystem('reset'));
    
    // Video controls
    document.getElementById('fullscreenBtn').addEventListener('click', toggleFullscreen);
    document.getElementById('snapshotBtn').addEventListener('click', takeSnapshot);
    
    // Video feed error handling
    const videoFeed = document.getElementById('videoFeed');
    videoFeed.addEventListener('error', handleVideoError);
    videoFeed.addEventListener('load', handleVideoLoad);
}

// Start periodic updates
function startUpdates() {
    // Clear existing intervals
    updateIntervals.forEach(interval => clearInterval(interval));
    updateIntervals = [];
    
    // Status update (every 5 seconds)
    updateIntervals.push(setInterval(updateSystemStatus, 5000));
    
    // Stats update
    updateIntervals.push(setInterval(updateStats, UPDATE_INTERVAL));
    
    // Detections update
    updateIntervals.push(setInterval(updateDetections, UPDATE_INTERVAL));
    
    // Sensors update
    updateIntervals.push(setInterval(updateSensors, UPDATE_INTERVAL));
    
    // Alerts update
    updateIntervals.push(setInterval(updateAlerts, UPDATE_INTERVAL));
    
    console.log('Started periodic updates');
}

// API Calls
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error);
        return null;
    }
}

async function postAPI(endpoint, data = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error(`Error posting to ${endpoint}:`, error);
        return null;
    }
}

// Update Functions
async function updateSystemStatus() {
    const data = await fetchAPI('/api/status');
    if (!data) return;
    
    const statusIndicator = document.getElementById('systemStatus');
    const statusText = statusIndicator.querySelector('.status-text');
    
    if (data.status === 'running') {
        statusIndicator.classList.add('active');
        statusIndicator.classList.remove('error');
        statusText.textContent = 'System Running';
    } else {
        statusIndicator.classList.remove('active');
        statusIndicator.classList.add('error');
        statusText.textContent = 'System Stopped';
    }
    
    // Hide video overlay if running
    const overlay = document.getElementById('videoOverlay');
    if (data.status === 'running' && data.camera_active) {
        overlay.style.display = 'none';
    } else {
        overlay.style.display = 'flex';
        overlay.querySelector('p').textContent = data.status === 'running' ? 
            'Camera Initializing...' : 'System Stopped';
    }
}

async function updateStats() {
    const data = await fetchAPI('/api/stats');
    if (!data) return;
    
    document.getElementById('totalDetections').textContent = data.total_detections || 0;
    document.getElementById('totalAlerts').textContent = data.total_alerts || 0;
    document.getElementById('fps').textContent = (data.fps || 0).toFixed(1);
    
    // Format uptime
    const uptime = data.system_uptime || 0;
    const hours = Math.floor(uptime / 3600);
    const minutes = Math.floor((uptime % 3600) / 60);
    const seconds = Math.floor(uptime % 60);
    document.getElementById('uptime').textContent = 
        `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
    
    // Update last update time
    document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString();
}

async function updateDetections() {
    const data = await fetchAPI('/api/detections');
    if (!data) return;
    
    const detectionsList = document.getElementById('detectionsList');
    const detectionCount = document.getElementById('detectionCount');
    
    const detections = data.detections || [];
    detectionCount.textContent = detections.length;
    
    if (detections.length === 0) {
        detectionsList.innerHTML = '<p class="no-data">No detections</p>';
        return;
    }
    
    detectionsList.innerHTML = detections.map(det => `
        <div class="detection-item">
            <div>
                <div class="detection-label">${det.label || 'Unknown'}</div>
                <div class="detection-confidence">
                    Confidence: ${((det.confidence || 0) * 100).toFixed(1)}%
                </div>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${(det.confidence || 0) * 100}%"></div>
                </div>
            </div>
        </div>
    `).join('');
}

async function updateSensors() {
    const data = await fetchAPI('/api/sensors');
    if (!data) return;
    
    const sensors = data.sensors || {};
    
    // PIR Sensor
    const pirValue = document.getElementById('pirSensor');
    pirValue.textContent = sensors.pir ? 'ACTIVE' : 'Inactive';
    pirValue.className = 'sensor-value ' + (sensors.pir ? 'active' : 'inactive');
    
    // Sound Sensor
    const soundValue = document.getElementById('soundSensor');
    const soundLevel = sensors.sound || 0;
    soundValue.textContent = `${soundLevel.toFixed(1)} dB`;
    soundValue.className = 'sensor-value ' + (soundLevel > 70 ? 'warning' : '');
    
    // Vibration Sensor
    const vibrationValue = document.getElementById('vibrationSensor');
    vibrationValue.textContent = sensors.vibration ? 'DETECTED' : 'Normal';
    vibrationValue.className = 'sensor-value ' + (sensors.vibration ? 'warning' : 'inactive');
    
    // RFID Sensor
    const rfidValue = document.getElementById('rfidSensor');
    rfidValue.textContent = sensors.rfid || 'No Card';
    rfidValue.className = 'sensor-value ' + (sensors.rfid ? 'active' : 'inactive');
}

async function updateAlerts() {
    const data = await fetchAPI('/api/alerts?limit=20');
    if (!data) return;
    
    const alertsList = document.getElementById('alertsList');
    const alertsCount = document.getElementById('alertsCount');
    
    const alerts = data.alerts || [];
    alertsCount.textContent = alerts.length;
    
    if (alerts.length === 0) {
        alertsList.innerHTML = '<p class="no-data">No alerts</p>';
        return;
    }
    
    alertsList.innerHTML = alerts.map(alert => {
        const time = new Date(alert.timestamp).toLocaleTimeString();
        const level = alert.threat_level || 0;
        const severity = level > 0.9 ? 'alert-item' : 
                        level > 0.7 ? 'alert-item warning' : 
                        'alert-item info';
        
        return `
            <div class="${severity}">
                <div class="alert-header">
                    <span class="alert-level">
                        Threat Level: ${(level * 100).toFixed(0)}%
                    </span>
                    <span class="alert-time">${time}</span>
                </div>
                <div class="alert-details">
                    ${alert.detections?.length || 0} detections | 
                    Confidence: ${((alert.confidence || 0) * 100).toFixed(1)}%
                </div>
            </div>
        `;
    }).join('');
}

// Control Functions
async function controlSystem(action) {
    console.log(`Control action: ${action}`);
    
    const result = await postAPI(`/api/control/${action}`);
    
    if (result && result.success) {
        console.log(result.message);
        showNotification(result.message, 'success');
        
        // Update status immediately
        setTimeout(updateSystemStatus, 500);
    } else {
        console.error('Control action failed:', result?.message || 'Unknown error');
        showNotification(result?.message || 'Action failed', 'error');
    }
}

// Video Functions
function toggleFullscreen() {
    const videoContainer = document.getElementById('videoContainer');
    
    if (!document.fullscreenElement) {
        videoContainer.requestFullscreen().catch(err => {
            console.error('Fullscreen error:', err);
        });
    } else {
        document.exitFullscreen();
    }
}

async function takeSnapshot() {
    try {
        const response = await fetch(`${API_BASE}/api/camera/snapshot`);
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        
        // Download
        const a = document.createElement('a');
        a.href = url;
        a.download = `snapshot_${Date.now()}.jpg`;
        a.click();
        
        showNotification('Snapshot saved', 'success');
    } catch (error) {
        console.error('Snapshot error:', error);
        showNotification('Failed to take snapshot', 'error');
    }
}

function handleVideoError() {
    console.error('Video feed error');
    const overlay = document.getElementById('videoOverlay');
    overlay.style.display = 'flex';
    overlay.querySelector('p').textContent = 'Camera Error';
}

function handleVideoLoad() {
    console.log('Video feed loaded');
    const overlay = document.getElementById('videoOverlay');
    if (overlay) {
        overlay.style.display = 'none';
    }
}

// Chart
function initChart() {
    const ctx = document.getElementById('detectionChart').getContext('2d');
    
    detectionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Detections',
                data: [],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
    
    // Update chart periodically
    setInterval(updateChart, 5000);
}

async function updateChart() {
    if (!detectionChart) return;
    
    const data = await fetchAPI('/api/detections');
    if (!data) return;
    
    const time = new Date().toLocaleTimeString();
    const count = data.detections?.length || 0;
    
    // Add data point
    detectionChart.data.labels.push(time);
    detectionChart.data.datasets[0].data.push(count);
    
    // Keep last 20 points
    if (detectionChart.data.labels.length > 20) {
        detectionChart.data.labels.shift();
        detectionChart.data.datasets[0].data.shift();
    }
    
    detectionChart.update();
}

// Utility Functions
function pad(num) {
    return num.toString().padStart(2, '0');
}

function showNotification(message, type = 'info') {
    // Simple console log for now
    // You can implement a proper notification system
    console.log(`[${type.toUpperCase()}] ${message}`);
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    updateIntervals.forEach(interval => clearInterval(interval));
});
