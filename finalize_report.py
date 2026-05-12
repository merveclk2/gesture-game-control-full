from docx import Document
from docx.shared import Pt

def finalize_professional_report():
    # Orijinal dosyayı yükle
    doc = Document('Proje_Raporu_Orijinal.docx')
    
    # 1. Modül Listesine Ekleme (Genellikle maddeler halinde olur)
    # "İşaret Dili Sınıflandırma" metnini içeren paragrafı bul ve altına 4. modülü ekle
    for i, para in enumerate(doc.paragraphs):
        if "İşaret Dili Sınıflandırma ve Seslendirme" in para.text:
            new_para = doc.paragraphs[i].add_run().add_break()
            doc.paragraphs[i].add_run("4. Metinden İşaret Diline Animasyon Dönüşümü: Kullanıcı tarafından girilen metin girişlerini, profesyonel animasyon kütüphanesi (GIF/MP4) ile eşleştirerek anlık olarak işaret diline çevirme ve bu sayede çift yönlü iletişim köprüsü kurma.")
            break

    # 2. Teknik Adımlara Ekleme
    doc.add_heading('4. Modül: Metinden İşaret Diline Dönüştürücü (text_to_sign_v2.py)', level=2)
    step1 = doc.add_paragraph('• Adım 1: Threading kütüphanesi kullanılarak arka planda bir dinleyici (listener) başlatılır ve kullanıcıdan terminal üzerinden metin girişi beklenir.', style='List Bullet')
    step2 = doc.add_paragraph('• Adım 2: Girilen kelime, sistemdeki Animations kütüphanesiyle eşleştirilir; Pillow ve OpenCV yardımıyla ilgili GIF veya MP4 dosyasının kareleri (frames) anlık olarak belleğe yüklenir.', style='List Bullet')
    step3 = doc.add_paragraph('• Adım 3: Belleğe alınan kareler, ana görsel pencerede döngüsel (loop) olarak oynatılır; yeni bir komut gelene kadar pencere kapanmadan kesintisiz görsel iletişim sağlanır.', style='List Bullet')

    # 3. Kullanılan Teknolojilere Ekleme
    for para in doc.paragraphs:
        if "Kullanılan Teknolojiler" in para.text:
            doc.add_paragraph("Pillow (PIL): GIF karelerinin ayıklanması ve işlenmesi.", style='List Bullet')
            doc.add_paragraph("Threading: Eşzamanlı metin girişi ve animasyon oynatımı.", style='List Bullet')
            break

    # Dosyayı kaydet
    doc.save('Proje_Raporu_Final.docx')
    print("Final raporu orijinal format korunarak hazirlandi!")

if __name__ == "__main__":
    finalize_professional_report()
