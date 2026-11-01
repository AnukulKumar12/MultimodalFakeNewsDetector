"""
Training & Fine-Tuning Pipeline for Multimodal Fake News Detection.
Implements:
- Dataset loading (Text + Images)
- RoBERTa text feature extractor fine-tuning
- ResNet-50 visual feature extraction & Multimodal Feature Fusion
- Model evaluation with standard metrics: Accuracy, Precision, Recall, F1-Score
- Checkpoint saving

Usage:
  python train.py --mode text_only --epochs 3
  python train.py --mode multimodal --epochs 5
"""

import os
import argparse
import pandas as pd
import numpy as np
from PIL import Image

try:
    import torch
    import torch.nn as nn
    from torch.utils.data import Dataset, DataLoader
    import torchvision.transforms as transforms
    from transformers import AutoTokenizer
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class NewsDataset(Dataset if TORCH_AVAILABLE else object):
    def __init__(self, csv_file, img_dir, tokenizer, transform=None, max_length=128):
        self.df = pd.read_csv(csv_file)
        self.img_dir = img_dir
        self.tokenizer = tokenizer
        self.transform = transform
        self.max_length = max_length

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        text = str(row["text"])
        label = int(row["label"])

        # Tokenize text
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt"
        )
        item = {
            "input_ids": encoding["input_ids"].squeeze(0),
            "attention_mask": encoding["attention_mask"].squeeze(0),
            "label": torch.tensor(label, dtype=torch.long)
        }

        # Load image if multimodal
        image_name = str(row.get("image_file", ""))
        img_path = os.path.join(self.img_dir, image_name)
        if os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert("RGB")
                if self.transform:
                    img = self.transform(img)
                item["image"] = img
            except Exception:
                item["image"] = torch.zeros((3, 224, 224))
        else:
            item["image"] = torch.zeros((3, 224, 224))

        return item


def train_model(args):
    if not TORCH_AVAILABLE:
        print("PyTorch / Transformers / Torchvision not installed. Please install requirements.txt first.")
        return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training on device: {device}")

    from backend.models.roberta_resnet_model import MultimodalFakeNewsClassifier

    tokenizer = AutoTokenizer.from_pretrained("roberta-base")
    img_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "dataset", "multimodal_news_dataset.csv")
    img_dir = os.path.join(base_dir, "dataset", "sample_images")

    dataset = NewsDataset(csv_path, img_dir, tokenizer, transform=img_transform)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    model = MultimodalFakeNewsClassifier()
    model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=0.01)

    print(f"\nStarting Training in [{args.mode.upper()}] mode for {args.epochs} epochs...")
    model.train()

    for epoch in range(args.epochs):
        total_loss = 0.0
        all_preds = []
        all_labels = []

        for batch in dataloader:
            optimizer.zero_grad()
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            images = batch["image"].to(device)
            labels = batch["label"].to(device)

            logits, _ = model(input_ids, attention_mask, images=images, mode=args.mode)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()

            total_loss += loss.item()
            preds = torch.argmax(logits, dim=1).detach().cpu().numpy()
            all_preds.extend(preds)
            all_labels.extend(labels.detach().cpu().numpy())

        acc = accuracy_score(all_labels, all_preds)
        prec, rec, f1, _ = precision_recall_fscore_support(all_labels, all_preds, average="binary", zero_division=0)
        avg_loss = total_loss / max(len(dataloader), 1)

        print(f"Epoch {epoch+1}/{args.epochs} | Loss: {avg_loss:.4f} | Acc: {acc*100:.2f}% | Prec: {prec*100:.2f}% | Rec: {rec*100:.2f}% | F1: {f1*100:.2f}%")

    os.makedirs(os.path.join(base_dir, "checkpoints"), exist_ok=True)
    save_path = os.path.join(base_dir, "checkpoints", f"model_{args.mode}.pt")
    torch.save(model.state_dict(), save_path)
    print(f"\nModel saved successfully to: {save_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Multimodal Fake News Classifier")
    parser.add_argument("--mode", type=str, default="multimodal", choices=["text_only", "multimodal"], help="Training mode")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=4, help="Batch size")
    parser.add_argument("--learning_rate", type=float, default=2e-5, help="Learning rate")
    args = parser.parse_args()

    train_model(args)
