"""
Benchmark Dataset Guide & Downloader for Multimodal Fake News Detection.
Provides official links, citations, and download instructions for the top
multimodal (Text + Image) and text-only research datasets cited in literature:

1. FAKEDDIT (Nakamura et al., LREC 2020) - 1,000,000+ multimodal samples
2. FAKENEWSNET (Shu et al., Big Data 2020) - PolitiFact and GossipCop
3. MEDIAEVAL (Verifying Multimedia Task) - Twitter images + claims
4. NEWSCLIPPINGS / COSMOS (CVPR 2021 / ACM MM) - Out-of-context multimodal news
5. WELFake / ISOT / LIAR - Extensive text-only news benchmarks
"""

import sys
import json

DATASETS_DIRECTORY = {
    "1. Fakeddit (Primary Multimodal Benchmark)": {
        "description": "Over 1 million multimodal news posts from Reddit with text, images, comments, and fine-grained labels (2-way, 3-way, 6-way).",
        "modalities": "Text + Images + Metadata",
        "size": "1,063,106 samples",
        "github_url": "https://github.com/entitize/Fakeddit",
        "paper": "Fakeddit: A New Multimodal Benchmark Dataset for Fine-grained Fake News Detection (LREC 2020)",
        "download_command": "git clone https://github.com/entitize/Fakeddit.git && cd Fakeddit"
    },
    "2. FakeNewsNet (PolitiFact + GossipCop)": {
        "description": "Standard benchmark with full news text, associated social media images, temporal retweets, and user profiles.",
        "modalities": "Text + Images + Social Graph",
        "size": "23,921 news articles with tens of thousands of images",
        "github_url": "https://github.com/KaiDMML/FakeNewsNet",
        "paper": "FakeNewsNet: A Data Repository with News Content, Social Context, and Dynamic Information (Big Data 2020)",
        "download_command": "git clone https://github.com/KaiDMML/FakeNewsNet.git"
    },
    "3. MediaEval Verifying Multimedia (Twitter Media Task)": {
        "description": "Specifically curated tweets containing claim text and manipulated or out-of-context images.",
        "modalities": "Text + Images",
        "size": "17,000+ labeled tweets and multimedia files",
        "github_url": "https://github.com/MKLab-ITI/image-verification-corpus",
        "paper": "Verifying Multimedia Use at MediaEval: Evaluation Benchmark (2016-2018)"
    },
    "4. Kaggle Multimodal & Text Fake News Repositories": {
        "description": "Ready-to-use CSV & Image archives for fast experimentation.",
        "links": [
            "https://www.kaggle.com/datasets/subirverma/fakenewsnet",
            "https://www.kaggle.com/c/fake-news/data",
            "https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset"
        ]
    }
}


def print_guide():
    print("=" * 80)
    print(" MULTIMODAL FAKE NEWS DATASET DIRECTORY & RESEARCH BENCHMARKS")
    print("=" * 80)
    for name, details in DATASETS_DIRECTORY.items():
        print(f"\n{name}")
        print("-" * 50)
        for k, v in details.items():
            if isinstance(v, list):
                print(f"  {k}:")
                for item in v:
                    print(f"    - {item}")
            else:
                print(f"  {k}: {v}")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    print_guide()
