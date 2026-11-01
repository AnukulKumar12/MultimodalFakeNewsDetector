"""
Recent Indian News Service for Multimodal Fake News Detection System.
Provides a feed of recent trending news across India (National, Tech, ISRO, Economy, Fact-Check).
Allows users to click 'Verify in Detector' to automatically test breaking Indian news stories.
"""

from datetime import datetime
from typing import List, Dict, Any

# Curated & live-compatible news stories representing trending Indian news and fact-check reports
DEFAULT_INDIA_NEWS: List[Dict[str, Any]] = [
    {
        "id": "ind-1",
        "title": "ISRO Announces Upcoming Gaganyaan Uncrewed Flight Test and Life Support Verification",
        "category": "Science & Space",
        "source": "ISRO / PIB India",
        "date": "Recent Update",
        "image_url": "https://images.unsplash.com/photo-1541185933-ef5d8ed016c2?w=600&auto=format&fit=crop&q=80",
        "summary": "The Indian Space Research Organisation (ISRO) has completed integrated testing of the crew escape system and life support systems for the upcoming orbital mission from Sriharikota.",
        "text": "The Indian Space Research Organisation (ISRO) has officially completed key static ground tests for the Gaganyaan mission's crew escape system. According to an official spokesperson at the Department of Space, the launch vehicle integration is proceeding according to the flight readiness schedule at the Satish Dhawan Space Centre in Sriharikota.",
        "fact_status": "REAL NEWS",
        "is_real": True
    },
    {
        "id": "ind-2",
        "title": "Viral Claim: 'RBI Withdrawing All ₹500 Currency Notes by December 2026'",
        "category": "Economy / Fact-Check",
        "source": "Social Media Rumor / PIB Fact Check",
        "date": "Trending Viral Post",
        "image_url": "https://images.unsplash.com/photo-1580519542036-c47de6196ba5?w=600&auto=format&fit=crop&q=80",
        "summary": "A viral social media message circulating on WhatsApp claims that the Reserve Bank of India is demonetizing the existing ₹500 currency note and replacing it with ₹1000 smart notes.",
        "text": "SHOCKING NEWS! RBI has secretly ordered the withdrawal of all 500 rupee banknotes starting this month. Forward to all your family and friends before banks lock your cash accounts! A secret circular leaked from Mumbai headquarters reveals government is introducing chip-based 1000 rupee notes.",
        "fact_status": "FAKE NEWS",
        "is_real": False
    },
    {
        "id": "ind-3",
        "title": "India Semiconductor Mission: New Micron and Tata Fab Facilities Begin Operations in Gujarat",
        "category": "Technology & Industry",
        "source": "Ministry of Electronics and IT",
        "date": "Latest National",
        "image_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=600&auto=format&fit=crop&q=80",
        "summary": "India's semiconductor manufacturing ecosystem takes a major leap forward with commercial test production commencing at Dholera and Sanand clusters in Gujarat.",
        "text": "Union Minister for Electronics and Information Technology confirmed that pilot manufacturing units under the India Semiconductor Mission have commenced preliminary operations in Sanand and Dholera, Gujarat. Global tech partners and domestic manufacturers have invested over ₹1.2 lakh crore with state backing.",
        "fact_status": "REAL NEWS",
        "is_real": True
    },
    {
        "id": "ind-4",
        "title": "Claim: 'Drinking Hot Lemon Water and Cumin Seeds Cures All Known Viral Infections in 24 Hours'",
        "category": "Health Misinformation",
        "source": "WhatsApp Viral Forward",
        "date": "Fact-Check Alert",
        "image_url": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=600&auto=format&fit=crop&q=80",
        "summary": "False medical remedy claiming common kitchen spices can replace clinical antibiotics and cure any fever or viral infection within 24 hours.",
        "text": "DOCTORS ARE HIDING THIS MIRACLE CURE! No need for hospitals or costly medicines! Boil raw lemon, turmeric, and cumin seeds twice a day. It is 100% scientifically proven by world secret doctors to kill all dangerous viral infections instantly! Share before Big Pharma deletes this message!",
        "fact_status": "FAKE NEWS",
        "is_real": False
    },
    {
        "id": "ind-5",
        "title": "UPI Cross-Border Remittances Expand to UAE, Singapore, France, and Mauritius",
        "category": "Finance & Fintech",
        "source": "NPCI / Reserve Bank of India",
        "date": "Financial Markets",
        "image_url": "https://images.unsplash.com/photo-1559526324-4b87b5e36e44?w=600&auto=format&fit=crop&q=80",
        "summary": "The National Payments Corporation of India (NPCI) has expanded real-time Unified Payments Interface integration to several global banking corridors.",
        "text": "The National Payments Corporation of India (NPCI International) announced that Indian travelers and NRIs can now execute instant merchant transactions and person-to-person remittances through UPI across partner financial institutions in the United Arab Emirates, Singapore, and France.",
        "fact_status": "REAL NEWS",
        "is_real": True
    }
]


def get_recent_india_news() -> List[Dict[str, Any]]:
    """Returns list of recent trending Indian news items with metadata for verification."""
    return DEFAULT_INDIA_NEWS
