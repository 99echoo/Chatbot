import torch
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import numpy as np
from typing import Union
from io import BytesIO
from functools import lru_cache
from app.config import get_settings

settings = get_settings()


class EmbeddingService:
    _instance = None
    _model = None
    _processor = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._model is None:
            self._load_model()

    def _load_model(self):
        """Load CLIP model and processor"""
        model_name = settings.clip_model
        self._model = CLIPModel.from_pretrained(model_name)
        self._processor = CLIPProcessor.from_pretrained(model_name)

        # Use MPS if available (Apple Silicon), else CPU
        if torch.backends.mps.is_available():
            self._device = torch.device("mps")
        elif torch.cuda.is_available():
            self._device = torch.device("cuda")
        else:
            self._device = torch.device("cpu")

        self._model.to(self._device)
        self._model.eval()

    def embed_text(self, text: str) -> np.ndarray:
        """Generate embedding for text query"""
        inputs = self._processor(text=[text], return_tensors="pt", padding=True)
        inputs = {k: v.to(self._device) for k, v in inputs.items()}

        with torch.no_grad():
            text_features = self._model.get_text_features(**inputs)

        # Normalize embedding
        embedding = text_features.cpu().numpy()[0]
        embedding = embedding / np.linalg.norm(embedding)
        return embedding

    def embed_image(self, image: Union[Image.Image, bytes, BytesIO]) -> np.ndarray:
        """Generate embedding for image"""
        if isinstance(image, bytes):
            image = Image.open(BytesIO(image))
        elif isinstance(image, BytesIO):
            image = Image.open(image)

        # Ensure RGB
        if image.mode != "RGB":
            image = image.convert("RGB")

        inputs = self._processor(images=image, return_tensors="pt")
        inputs = {k: v.to(self._device) for k, v in inputs.items()}

        with torch.no_grad():
            image_features = self._model.get_image_features(**inputs)

        # Normalize embedding
        embedding = image_features.cpu().numpy()[0]
        embedding = embedding / np.linalg.norm(embedding)
        return embedding

    def embed_image_from_path(self, image_path: str) -> np.ndarray:
        """Generate embedding from image file path"""
        image = Image.open(image_path)
        return self.embed_image(image)


@lru_cache()
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
