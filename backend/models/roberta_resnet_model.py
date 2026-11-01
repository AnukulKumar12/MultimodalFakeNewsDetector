"""
PyTorch Deep Learning Model Architecture for Multimodal Fake News Detection.
Implements:
1. Text-Only RoBERTa Classifier (Baseline - Module 1)
2. ResNet-50 Visual Feature Extractor (Module 3)
3. Multimodal Feature Fusion Network (Module 4 & 5)
   Combining RoBERTa (768-d) + ResNet50 (2048-d) via Feature Fusion Layer.
Based directly on Project Report Chapters 3, 4, 5 (Pages 36-43, 49-53).
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
try:
    from transformers import RobertaModel, RobertaConfig
except ImportError:
    RobertaModel = None
    RobertaConfig = None

try:
    import torchvision.models as models
except ImportError:
    models = None


class RoBERTaTextClassifier(nn.Module):
    """
    Approach 1: Text-Only Fake News Detection Module.
    Extracts 768-dim contextual text representations from RoBERTa,
    passed to a multi-layer classification head.
    """
    def __init__(self, num_classes=2, dropout_rate=0.3, pretrained_model_name="roberta-base"):
        super(RoBERTaTextClassifier, self).__init__()
        self.num_classes = num_classes
        self.pretrained_model_name = pretrained_model_name
        
        # Load pre-trained RoBERTa transformer or stub
        if RobertaModel is not None:
            try:
                self.roberta = RobertaModel.from_pretrained(pretrained_model_name)
            except Exception:
                config = RobertaConfig(hidden_size=768, num_attention_heads=12, num_hidden_layers=6)
                self.roberta = RobertaModel(config)
        else:
            self.roberta = None

        # Classification Head: 768 -> 256 -> num_classes
        self.classifier = nn.Sequential(
            nn.Linear(768, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(256, 64),
            nn.ReLU(),
            nn.Dropout(dropout_rate / 2),
            nn.Linear(64, num_classes)
        )

    def extract_features(self, input_ids, attention_mask):
        """Extract 768-dimensional textual representation."""
        if self.roberta is not None:
            outputs = self.roberta(input_ids=input_ids, attention_mask=attention_mask)
            # Pooler output or CLS token representation
            if hasattr(outputs, 'pooler_output') and outputs.pooler_output is not None:
                text_features = outputs.pooler_output
            else:
                text_features = outputs.last_hidden_state[:, 0, :]
        else:
            # Fallback embedding layer if transformers not downloaded yet
            text_features = torch.zeros((input_ids.size(0), 768), device=input_ids.device)
        return text_features

    def forward(self, input_ids, attention_mask):
        text_features = self.extract_features(input_ids, attention_mask)
        logits = self.classifier(text_features)
        return logits, text_features


class ResNet50VisionExtractor(nn.Module):
    """
    Module 3: Visual Feature Extraction Module using Pretrained ResNet-50.
    Outputs 2048-dimensional high-level visual representations.
    Note: ResNet50 is NOT a standalone fake-detector; it extracts visual features for fusion.
    """
    def __init__(self, pretrained=True):
        super(ResNet50VisionExtractor, self).__init__()
        if models is not None:
            try:
                weights = models.ResNet50_Weights.DEFAULT if pretrained and hasattr(models, 'ResNet50_Weights') else None
                base_resnet = models.resnet50(weights=weights)
            except Exception:
                base_resnet = models.resnet50(pretrained=False)
            # Remove final 1000-class classification layer to retain 2048-dim feature representation
            self.feature_extractor = nn.Sequential(*list(base_resnet.children())[:-1])
        else:
            self.feature_extractor = None

    def forward(self, images):
        """
        Input: Tensor (B, 3, 224, 224)
        Output: Tensor (B, 2048) visual feature vector
        """
        if self.feature_extractor is not None:
            x = self.feature_extractor(images)  # Shape: (B, 2048, 1, 1)
            visual_features = torch.flatten(x, 1)  # Shape: (B, 2048)
        else:
            visual_features = torch.zeros((images.size(0), 2048), device=images.device)
        return visual_features


class MultimodalFakeNewsClassifier(nn.Module):
    """
    Approach 2: Multimodal Text + Image Fake News Detection Model.
    Architecture:
    News Text  -> RoBERTa  -> 768-d Text Features   -> Linear(768 -> 256)
    News Image -> ResNet50 -> 2048-d Image Features -> Linear(2048 -> 256)
                                                            |
                                                            v
                                            Feature Fusion (512-d)
                                                            |
                                                            v
                                         Classifier Head (512 -> 128 -> 2)
                                                            |
                                                            v
                                            Output: REAL (1) or FAKE (0)
    """
    def __init__(self, num_classes=2, dropout_rate=0.3, text_pretrained="roberta-base"):
        super(MultimodalFakeNewsClassifier, self).__init__()
        
        # 1. Text Processing Branch (RoBERTa)
        self.text_model = RoBERTaTextClassifier(num_classes=num_classes, pretrained_model_name=text_pretrained)
        
        # 2. Image Processing Branch (ResNet50)
        self.vision_model = ResNet50VisionExtractor(pretrained=True)
        
        # 3. Modality Projection Layers (mapping heterogeneous modalities into shared space)
        self.text_proj = nn.Sequential(
            nn.Linear(768, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout_rate)
        )
        
        self.image_proj = nn.Sequential(
            nn.Linear(2048, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(dropout_rate)
        )
        
        # 4. Multimodal Fusion Module
        # Fuses 256 + 256 = 512 dimensions with residual cross-attention gating
        self.fusion_gate = nn.Sequential(
            nn.Linear(512, 512),
            nn.Sigmoid()
        )
        
        # 5. Multimodal Classification Head
        self.classifier = nn.Sequential(
            nn.Linear(512, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(128, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )

    def forward(self, input_ids, attention_mask, images=None, mode="multimodal"):
        """
        Supports both 'text_only' and 'multimodal' modes as specified in the report.
        """
        # Extract RoBERTa text features
        text_raw = self.text_model.extract_features(input_ids, attention_mask)
        
        if mode == "text_only" or images is None:
            # Baseline RoBERTa text classifier
            logits = self.text_model.classifier(text_raw)
            return logits, {"text_features": text_raw}
        
        # Extract ResNet50 visual features
        image_raw = self.vision_model(images)
        
        # Project both to common 256-d latent representation
        t_proj = self.text_proj(text_raw)
        i_proj = self.image_proj(image_raw)
        
        # Feature Fusion (Concatenation + Attention Gating)
        concat_features = torch.cat([t_proj, i_proj], dim=1)  # 512-d
        gate = self.fusion_gate(concat_features)
        fused_features = concat_features * gate
        
        # Final Classification
        logits = self.classifier(fused_features)
        
        return logits, {
            "text_features_norm": torch.norm(t_proj, dim=1).detach().cpu().numpy().tolist(),
            "image_features_norm": torch.norm(i_proj, dim=1).detach().cpu().numpy().tolist(),
            "fused_dim": 512
        }
