"""Model Registry and Management"""

import logging
from typing import Dict, Optional, List
import os

from ml_pipeline.models_linear_regression import LinearRegressionModel
from ml_pipeline.models_random_forest import RandomForestModel
from ml_pipeline.models_arima import ARIMAModel
from ml_pipeline.models_xgboost import XGBoostModel
from ml_pipeline.models_lstm import LSTMModel
from ml_pipeline.base_model import BaseModel

logger = logging.getLogger(__name__)


class ModelRegistry:
    """Registry to manage all available models"""
    
    def __init__(self, models_dir: str = "models"):
        self.models_dir = models_dir
        self.models: Dict[str, BaseModel] = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all available models"""
        logger.info("🔧 Initializing model registry...")
        
        try:
            self.models['linear_regression'] = LinearRegressionModel()
            self.models['random_forest'] = RandomForestModel()
            self.models['arima'] = ARIMAModel()
            self.models['xgboost'] = XGBoostModel()
            self.models['lstm'] = LSTMModel()
            
            logger.info(f"✅ Initialized {len(self.models)} models")
            
            # Try to load pre-trained models
            self._load_pretrained_models()
            
        except Exception as e:
            logger.error(f"❌ Error initializing models: {str(e)}")
    
    def _load_pretrained_models(self):
        """Load pre-trained models from disk if available"""
        if not os.path.exists(self.models_dir):
            logger.info(f"Models directory {self.models_dir} not found, skipping pre-trained load")
            return
        
        for model_name in self.models.keys():
            model_path = os.path.join(self.models_dir, f"{model_name}.pkl")
            if os.path.exists(model_path):
                try:
                    loaded_model = BaseModel.load(model_path)
                    if loaded_model:
                        self.models[model_name] = loaded_model
                        logger.info(f"✅ Loaded pre-trained {model_name}")
                except Exception as e:
                    logger.warning(f"⚠️ Could not load {model_name}: {str(e)}")
    
    def get_model(self, model_name: str) -> Optional[BaseModel]:
        """Get a model by name"""
        return self.models.get(model_name)
    
    def list_models(self) -> List[Dict]:
        """List all available models with status"""
        return [
            {
                'name': name,
                'model_type': model.model_type,
                'is_trained': model.is_trained,
                'last_trained': model.last_trained.isoformat() if model.last_trained else None
            }
            for name, model in self.models.items()
        ]
    
    def save_model(self, model_name: str) -> bool:
        """Save a model to disk"""
        if model_name not in self.models:
            logger.error(f"Model {model_name} not found")
            return False
        
        os.makedirs(self.models_dir, exist_ok=True)
        model_path = os.path.join(self.models_dir, f"{model_name}.pkl")
        
        return self.models[model_name].save(model_path)
    
    def save_all_models(self) -> bool:
        """Save all models to disk"""
        try:
            os.makedirs(self.models_dir, exist_ok=True)
            for model_name in self.models.keys():
                self.save_model(model_name)
            logger.info("✅ All models saved")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving models: {str(e)}")
            return False


# Global model registry instance
_model_registry: Optional[ModelRegistry] = None


def get_model_registry() -> ModelRegistry:
    """Get or create the global model registry"""
    global _model_registry
    if _model_registry is None:
        _model_registry = ModelRegistry()
    return _model_registry
