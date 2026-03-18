import fitz
import os

# her zaman ppp-rag klasöründen çalış
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")

# klasör yolları
pdf_folder = "data/raw_pdfs"
output_folder = "data/pages"

# output klasörü yoksa oluştur
os.makedirs(output_folder, exist_ok=True)

# PDF klasöründeki tüm dosyaları gez
for file_name in os.listdir(pdf_folder):

    # sadece .pdf uzantılı dosyaları al
    if not file_name.endswith(".pdf"):
        continue

    # dosyanın tam yolunu oluştur
    full_path = pdf_folder + "/" + file_name

    # PDF'i aç
    doc = fitz.open(full_path)

    # PDF adından .pdf uzantısını kaldır
    pdf_name = file_name.replace(".pdf", "")
    print(f"İşleniyor: {file_name} ({doc.page_count} sayfa)")

    # her sayfayı gez
    for page_num in range(doc.page_count):

        # sayfayı al
        page = doc[page_num]

        # sayfanın metnini çıkar
        text = page.get_text()

        # boş sayfaları atla
        if len(text.strip()) == 0:
            print(f"  Sayfa {page_num + 1} boş, atlanıyor...")
            continue

        # dosya adını oluştur (sayfa numarası 1'den başlasın)
        output_file = f"{output_folder}/{pdf_name}__sayfa_{page_num + 1}.txt"

        # metni dosyaya yaz
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text)

    print(f"  Tamamlandı!\n")
    doc.close()

print("Tüm PDF'ler işlendi!")
print(f"Toplam dosya sayısı: {len(os.listdir(output_folder))}")
