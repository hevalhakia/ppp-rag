#!/bin/bash

echo "🚀 PPP-RAG Kurulumu Başlanıyor..."
echo ""

# requirements yükle
echo "📦 Kütüphaneler yükleniyor..."
pip install -r requirements.txt
echo "✓ Kütüphaneler yüklendi"
echo ""

# embeddings klasörünü oluştur
echo "📁 Klasörler oluşturuluyor..."
mkdir -p data/embeddings
echo "✓ data/embeddings klasörü oluşturuldu"
echo ""

# Embedding işlemini çalıştır
echo "⚙️  Embedding'ler oluşturuluyor (ilk kez biraz zaman alabilir)..."
cd src
python embed.py
echo ""

# FAISS index'i oluştur
echo "🔍 FAISS index'i oluşturuluyor..."
python search.py
echo ""

echo "✅ Kurulum tamamlandı!"
echo ""
echo "🚀 Chatbot'u çalıştırmak için:"
echo "   python src/main.py"
echo ""
echo "📊 Doğruluk testini çalıştırmak için:"
echo "   python eval/evaluate.py"
