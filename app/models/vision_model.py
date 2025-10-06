"""
Vision Model Service - CNN/VIT model integration for fraud detection.
"""
import logging
import torch
import numpy as np
from typing import Dict, Any, List, Optional, Union
from PIL import Image
import cv2
from transformers import (
    ViTImageProcessor, 
    ViTForImageClassification,
    AutoImageProcessor,
    AutoModelForImageClassification
)
from app.config import settings

logger = logging.getLogger(__name__)

class VisionModelService:
    """Service for vision-based fraud detection using CNN/VIT models."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.processor = None
        self.model_name = "google/vit-base-patch16-224"  # Default model
        self._load_model()
    
    def _load_model(self):
        """Load the vision model and processor."""
        try:
            logger.info(f"Loading vision model: {self.model_name}")
            
            # Load processor and model
            self.processor = ViTImageProcessor.from_pretrained(self.model_name)
            self.model = ViTForImageClassification.from_pretrained(
                self.model_name,
                num_labels=2,  # Binary classification: fraud/no fraud
                ignore_mismatched_sizes=True
            )
            
            # Move to device
            self.model.to(self.device)
            self.model.eval()
            
            logger.info(f"Vision model loaded successfully on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load vision model: {e}")
            # Fallback to a simpler model
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Load a fallback model if the primary model fails."""
        try:
            logger.info("Loading fallback vision model")
            
            # Use a simpler, more reliable model
            self.model_name = "microsoft/resnet-50"
            self.processor = AutoImageProcessor.from_pretrained(self.model_name)
            self.model = AutoModelForImageClassification.from_pretrained(self.model_name)
            
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("Fallback vision model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load fallback model: {e}")
            self.model = None
            self.processor = None
    
    def analyze_document_image(self, image_path: str) -> Dict[str, Any]:
        """
        Analyze a document image for fraud detection.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with analysis results
        """
        try:
            if not self.model or not self.processor:
                return {
                    "error": "Vision model not available",
                    "fraud_probability": 0.5,
                    "confidence": 0.0
                }
            
            # Load and preprocess image
            image = self._load_and_preprocess_image(image_path)
            if image is None:
                return {
                    "error": "Failed to load image",
                    "fraud_probability": 0.5,
                    "confidence": 0.0
                }
            
            # Prepare inputs
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=-1)
            
            # Extract results
            fraud_probability = float(probabilities[0][1])  # Assuming class 1 is fraud
            confidence = float(torch.max(probabilities))
            
            # Additional analysis
            image_features = self._extract_image_features(image)
            
            return {
                "fraud_probability": fraud_probability,
                "confidence": confidence,
                "image_features": image_features,
                "model_used": self.model_name,
                "analysis_timestamp": self._get_timestamp()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing document image: {e}")
            return {
                "error": str(e),
                "fraud_probability": 0.5,
                "confidence": 0.0
            }
    
    def analyze_transaction_pattern(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze transaction patterns using visual representation.
        
        Args:
            transaction_data: Dictionary containing transaction information
            
        Returns:
            Dictionary with pattern analysis results
        """
        try:
            # Create visual representation of transaction data
            pattern_image = self._create_transaction_pattern_image(transaction_data)
            
            if pattern_image is None:
                return {
                    "error": "Failed to create pattern visualization",
                    "pattern_risk": 0.5
                }
            
            # Analyze the pattern
            pattern_analysis = self._analyze_pattern_image(pattern_image)
            
            return {
                "pattern_risk": pattern_analysis.get("risk_score", 0.5),
                "pattern_type": pattern_analysis.get("pattern_type", "unknown"),
                "anomaly_detected": pattern_analysis.get("anomaly_detected", False),
                "visual_features": pattern_analysis.get("features", []),
                "analysis_timestamp": self._get_timestamp()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing transaction pattern: {e}")
            return {
                "error": str(e),
                "pattern_risk": 0.5
            }
    
    def _load_and_preprocess_image(self, image_path: str) -> Optional[Image.Image]:
        """Load and preprocess an image for analysis."""
        try:
            # Load image
            image = Image.open(image_path).convert("RGB")
            
            # Basic preprocessing
            image = self._enhance_image_quality(image)
            
            return image
            
        except Exception as e:
            logger.error(f"Failed to load image {image_path}: {e}")
            return None
    
    def _enhance_image_quality(self, image: Image.Image) -> Image.Image:
        """Enhance image quality for better analysis."""
        try:
            # Convert to numpy array for OpenCV processing
            img_array = np.array(image)
            
            # Apply basic enhancements
            # Denoise
            img_array = cv2.fastNlMeansDenoisingColored(img_array, None, 10, 10, 7, 21)
            
            # Enhance contrast
            lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            img_array = cv2.merge([l, a, b])
            img_array = cv2.cvtColor(img_array, cv2.COLOR_LAB2RGB)
            
            # Convert back to PIL Image
            return Image.fromarray(img_array)
            
        except Exception as e:
            logger.error(f"Failed to enhance image: {e}")
            return image
    
    def _extract_image_features(self, image: Image.Image) -> Dict[str, Any]:
        """Extract features from the image for analysis."""
        try:
            # Convert to numpy array
            img_array = np.array(image)
            
            features = {
                "brightness": float(np.mean(img_array)),
                "contrast": float(np.std(img_array)),
                "edges_detected": self._count_edges(img_array),
                "text_regions": self._detect_text_regions(img_array),
                "color_distribution": self._analyze_color_distribution(img_array)
            }
            
            return features
            
        except Exception as e:
            logger.error(f"Failed to extract image features: {e}")
            return {}
    
    def _count_edges(self, img_array: np.ndarray) -> int:
        """Count edges in the image."""
        try:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            return int(np.sum(edges > 0))
        except:
            return 0
    
    def _detect_text_regions(self, img_array: np.ndarray) -> int:
        """Detect text regions in the image."""
        try:
            # Simple text detection using contours
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Count contours that might be text
            text_regions = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if 100 < area < 10000:  # Reasonable text region size
                    text_regions += 1
            
            return text_regions
        except:
            return 0
    
    def _analyze_color_distribution(self, img_array: np.ndarray) -> Dict[str, float]:
        """Analyze color distribution in the image."""
        try:
            # Calculate mean color values
            mean_colors = np.mean(img_array, axis=(0, 1))
            
            return {
                "mean_red": float(mean_colors[0]),
                "mean_green": float(mean_colors[1]),
                "mean_blue": float(mean_colors[2])
            }
        except:
            return {"mean_red": 0, "mean_green": 0, "mean_blue": 0}
    
    def _create_transaction_pattern_image(self, transaction_data: Dict[str, Any]) -> Optional[np.ndarray]:
        """Create a visual representation of transaction patterns."""
        try:
            # Create a simple pattern visualization
            width, height = 224, 224
            pattern = np.zeros((height, width, 3), dtype=np.uint8)
            
            # Map transaction data to visual elements
            amount = float(transaction_data.get('amount', 0))
            hour = int(transaction_data.get('time', '12:00').split(':')[0])
            
            # Amount visualization (height of bars)
            amount_normalized = min(amount / 10000, 1.0)  # Normalize to 0-1
            bar_height = int(amount_normalized * height * 0.8)
            
            # Time visualization (color intensity)
            time_normalized = hour / 24.0
            color_intensity = int(time_normalized * 255)
            
            # Draw pattern
            cv2.rectangle(pattern, (50, height - bar_height), (100, height), 
                         (color_intensity, 100, 255 - color_intensity), -1)
            
            # Add location indicator
            location = transaction_data.get('location', '').lower()
            if 'international' in location:
                cv2.circle(pattern, (150, 50), 20, (255, 0, 0), -1)
            elif 'domestic' in location:
                cv2.circle(pattern, (150, 50), 20, (0, 255, 0), -1)
            else:
                cv2.circle(pattern, (150, 50), 20, (128, 128, 128), -1)
            
            # Add merchant type indicator
            merchant = transaction_data.get('merchant', '').lower()
            if any(word in merchant for word in ['casino', 'gambling']):
                cv2.rectangle(pattern, (50, 50), (100, 100), (255, 255, 0), -1)
            elif any(word in merchant for word in ['crypto', 'bitcoin']):
                cv2.rectangle(pattern, (50, 50), (100, 100), (255, 0, 255), -1)
            
            return pattern
            
        except Exception as e:
            logger.error(f"Failed to create transaction pattern image: {e}")
            return None
    
    def _analyze_pattern_image(self, pattern_image: np.ndarray) -> Dict[str, Any]:
        """Analyze the transaction pattern image."""
        try:
            # Convert to PIL Image for model processing
            pil_image = Image.fromarray(pattern_image)
            
            # Prepare inputs
            inputs = self.processor(images=pil_image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=-1)
            
            # Extract results
            risk_score = float(probabilities[0][1])  # Assuming class 1 is high risk
            
            # Determine pattern type
            pattern_type = "normal"
            if risk_score > 0.7:
                pattern_type = "high_risk"
            elif risk_score > 0.4:
                pattern_type = "medium_risk"
            
            # Detect anomalies
            anomaly_detected = risk_score > 0.6
            
            # Extract features
            features = self._extract_pattern_features(pattern_image)
            
            return {
                "risk_score": risk_score,
                "pattern_type": pattern_type,
                "anomaly_detected": anomaly_detected,
                "features": features
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze pattern image: {e}")
            return {
                "risk_score": 0.5,
                "pattern_type": "unknown",
                "anomaly_detected": False,
                "features": []
            }
    
    def _extract_pattern_features(self, pattern_image: np.ndarray) -> List[float]:
        """Extract numerical features from the pattern image."""
        try:
            features = []
            
            # Color features
            mean_colors = np.mean(pattern_image, axis=(0, 1))
            features.extend(mean_colors.tolist())
            
            # Texture features
            gray = cv2.cvtColor(pattern_image, cv2.COLOR_RGB2GRAY)
            features.append(float(np.std(gray)))  # Standard deviation
            features.append(float(np.mean(gray)))  # Mean intensity
            
            # Shape features
            edges = cv2.Canny(gray, 50, 150)
            features.append(float(np.sum(edges > 0)))  # Edge count
            
            return features
            
        except Exception as e:
            logger.error(f"Failed to extract pattern features: {e}")
            return [0.0] * 6  # Return default features
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        return {
            "model_name": self.model_name,
            "device": str(self.device),
            "model_loaded": self.model is not None,
            "processor_loaded": self.processor is not None
        }

# Global instance
vision_model_service = VisionModelService()
