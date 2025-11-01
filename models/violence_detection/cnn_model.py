"""
Violence Detection Model using 3D-CNN
Detects violent activities in video sequences
"""

import torch
import torch.nn as nn
import numpy as np
from typing import List, Tuple, Dict
import cv2

from utils.logger import get_logger

logger = get_logger(__name__)


class CNN3D(nn.Module):
    """3D Convolutional Neural Network for violence detection"""
    
    def __init__(self, num_classes: int = 2, dropout: float = 0.5):
        """
        Initialize 3D-CNN model
        
        Args:
            num_classes: Number of output classes (2 for violence/non-violence)
            dropout: Dropout rate
        """
        super(CNN3D, self).__init__()
        
        # 3D Convolutional layers
        self.conv1 = nn.Conv3d(3, 32, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool1 = nn.MaxPool3d(kernel_size=(2, 2, 2))
        
        self.conv2 = nn.Conv3d(32, 64, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool2 = nn.MaxPool3d(kernel_size=(2, 2, 2))
        
        self.conv3 = nn.Conv3d(64, 128, kernel_size=(3, 3, 3), padding=(1, 1, 1))
        self.pool3 = nn.MaxPool3d(kernel_size=(2, 2, 2))
        
        # Global average pooling
        self.global_pool = nn.AdaptiveAvgPool3d((1, 1, 1))
        
        # Fully connected layers
        self.fc1 = nn.Linear(128, 256)
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(256, num_classes)
        
        self.relu = nn.ReLU()
        self.softmax = nn.Softmax(dim=1)
    
    def forward(self, x):
        """Forward pass"""
        # x shape: (batch, channels, depth, height, width)
        
        x = self.relu(self.conv1(x))
        x = self.pool1(x)
        
        x = self.relu(self.conv2(x))
        x = self.pool2(x)
        
        x = self.relu(self.conv3(x))
        x = self.pool3(x)
        
        x = self.global_pool(x)
        x = x.view(x.size(0), -1)
        
        x = self.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)
        
        return x


class ViolenceDetector:
    """Violence detection using 3D-CNN"""
    
    def __init__(self, 
                 model_path: str = None,
                 sequence_length: int = 16,
                 img_size: Tuple[int, int] = (224, 224),
                 confidence_threshold: float = 0.7,
                 device: str = 'cpu'):
        """
        Initialize violence detector
        
        Args:
            model_path: Path to pre-trained model weights
            sequence_length: Number of frames in sequence
            img_size: Image size (height, width)
            confidence_threshold: Threshold for violence classification
            device: Device to run on
        """
        self.sequence_length = sequence_length
        self.img_size = img_size
        self.confidence_threshold = confidence_threshold
        self.device = torch.device(device)
        
        logger.info(f"Initializing Violence Detector on {device}")
        
        # Initialize model
        self.model = CNN3D(num_classes=2, dropout=0.5)
        self.model.to(self.device)
        
        # Load weights if provided
        if model_path:
            try:
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                logger.info(f"Loaded model weights from {model_path}")
            except Exception as e:
                logger.warning(f"Could not load weights: {e}. Using untrained model.")
        
        self.model.eval()
        
        # Frame buffer
        self.frame_buffer: List[np.ndarray] = []
        
        self.class_names = ['Normal', 'Violence']
    
    def preprocess_frames(self, frames: List[np.ndarray]) -> torch.Tensor:
        """
        Preprocess frames for model input
        
        Args:
            frames: List of frames
        
        Returns:
            Preprocessed tensor
        """
        processed_frames = []
        
        for frame in frames:
            # Resize
            frame = cv2.resize(frame, self.img_size)
            
            # Normalize
            frame = frame.astype(np.float32) / 255.0
            
            processed_frames.append(frame)
        
        # Stack frames: (frames, height, width, channels)
        video = np.stack(processed_frames, axis=0)
        
        # Convert to tensor and rearrange to: (channels, frames, height, width)
        video = torch.from_numpy(video).permute(3, 0, 1, 2)
        
        # Add batch dimension
        video = video.unsqueeze(0)
        
        return video.to(self.device)
    
    def predict(self, frames: List[np.ndarray]) -> Tuple[bool, float, str]:
        """
        Predict if sequence contains violence
        
        Args:
            frames: List of frames (should be sequence_length frames)
        
        Returns:
            (is_violence, confidence, class_name)
        """
        if len(frames) != self.sequence_length:
            logger.warning(f"Expected {self.sequence_length} frames, got {len(frames)}")
            # Pad or truncate
            if len(frames) < self.sequence_length:
                frames = frames + [frames[-1]] * (self.sequence_length - len(frames))
            else:
                frames = frames[:self.sequence_length]
        
        try:
            # Preprocess
            video_tensor = self.preprocess_frames(frames)
            
            # Predict
            with torch.no_grad():
                outputs = self.model(video_tensor)
                probabilities = torch.softmax(outputs, dim=1)
                confidence, predicted = torch.max(probabilities, 1)
                
                class_idx = predicted.item()
                conf_value = confidence.item()
                class_name = self.class_names[class_idx]
                
                is_violence = class_idx == 1 and conf_value >= self.confidence_threshold
                
                if is_violence:
                    logger.warning(f"Violence detected with confidence: {conf_value:.2f}")
                
                return is_violence, conf_value, class_name
        
        except Exception as e:
            logger.error("Violence detection failed", exception=e)
            return False, 0.0, "Error"
    
    def add_frame(self, frame: np.ndarray) -> Tuple[bool, Optional[Tuple]]:
        """
        Add frame to buffer and check for violence
        
        Args:
            frame: New frame
        
        Returns:
            (ready_for_prediction, prediction_result or None)
        """
        self.frame_buffer.append(frame.copy())
        
        # Keep only last sequence_length frames
        if len(self.frame_buffer) > self.sequence_length:
            self.frame_buffer.pop(0)
        
        # Check if buffer is full
        if len(self.frame_buffer) == self.sequence_length:
            result = self.predict(self.frame_buffer)
            return True, result
        
        return False, None
    
    def reset_buffer(self):
        """Reset frame buffer"""
        self.frame_buffer.clear()


# Training function (for reference)
def train_model(model: CNN3D, 
                train_loader, 
                val_loader,
                num_epochs: int = 50,
                learning_rate: float = 0.001,
                device: str = 'cpu'):
    """
    Train the 3D-CNN model
    
    Args:
        model: CNN3D model
        train_loader: Training data loader
        val_loader: Validation data loader
        num_epochs: Number of training epochs
        learning_rate: Learning rate
        device: Device to train on
    """
    device = torch.device(device)
    model = model.to(device)
    
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    
    best_val_acc = 0.0
    
    for epoch in range(num_epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for videos, labels in train_loader:
            videos, labels = videos.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(videos)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()
        
        train_acc = 100 * train_correct / train_total
        
        # Validation phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for videos, labels in val_loader:
                videos, labels = videos.to(device), labels.to(device)
                
                outputs = model(videos)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        val_acc = 100 * val_correct / val_total
        
        logger.info(f"Epoch {epoch+1}/{num_epochs}: "
                   f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%, "
                   f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), 'models/violence_detection/weights/best_model.pth')
            logger.info(f"Saved best model with validation accuracy: {val_acc:.2f}%")


# Example usage
if __name__ == "__main__":
    # Initialize detector
    detector = ViolenceDetector(sequence_length=16, device='cpu')
    
    # Test with webcam
    cap = cv2.VideoCapture(0)
    
    logger.info("Starting violence detection. Press 'q' to quit.")
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Add frame to detector
            ready, result = detector.add_frame(frame)
            
            # Display result
            if ready:
                is_violence, confidence, class_name = result
                
                color = (0, 0, 255) if is_violence else (0, 255, 0)
                status = f"{class_name}: {confidence:.2f}"
                
                cv2.rectangle(frame, (10, 10), (400, 60), color, -1)
                cv2.putText(frame, status, (20, 45),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            # Show buffer status
            buffer_status = f"Buffer: {len(detector.frame_buffer)}/{detector.sequence_length}"
            cv2.putText(frame, buffer_status, (10, 80),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            cv2.imshow("Violence Detection", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
