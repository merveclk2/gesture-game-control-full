from docx import Document
from docx.shared import Pt

def update_original_report():
    # Orijinal dosyayı yükle
    doc = Document('Proje_Raporu_Orijinal.docx')
    
    # Yeni bir sayfa veya boşluk bırakarak ekleme yapalım
    doc.add_page_break()
    
    # Yeni Başlık
    title = doc.add_heading('6. METİNDEN İŞARET DİLİNE DÖNÜŞTÜRME (V2)', level=1)
    
    # Açıklama Metni
    p = doc.add_paragraph()
    p.add_run('Projenin geliştirme aşamasında sisteme çift yönlü iletişim kabiliyeti kazandırılmıştır. Bu modül, kullanıcının girdiği metinleri analiz ederek kütüphanedeki profesyonel işaret dili animasyonları ile eşleştirmektedir.').font.size = Pt(11)
    
    # Alt Başlık
    doc.add_heading('6.1. Genişletilmiş Görsel Sözlük', level=2)
    p2 = doc.add_paragraph()
    p2.add_run('Sistem içeriği 20 adetten fazla kelime ve kalıp ifadeye genişletilmiştir. Bu içerikler profesyonel işaret dili animasyonları ve interaktif mizahi öğeler (Recep İvedik serisi) içermektedir.').font.size = Pt(11)
    
    # Kelime Listesi
    words = [
        "Temel: Merhaba, Nasılsın?, Teşekkür ederim, İsmin ne?, Evet, Hayır.",
        "Duygu: Seni seviyorum, Senden nefret ediyorum, Mutlu, Üzgünüm, Havalı, Özledim.",
        "Yaşam: Güneş, Hava, Yüzmek, Yemek, Su, Uyumak, Arkadaş, Okul, Ev, Aile.",
        "Mizah: Recep İvedik (Gülme, Bakış, Ateş, Tamam), Boşyapma."
    ]
    
    for word in words:
        doc.add_paragraph(word, style='List Bullet')
        
    # Teknik Özellik
    doc.add_heading('6.2. Dinamik Oynatıcı Teknolojisi', level=2)
    p3 = doc.add_paragraph()
    p3.add_run('Geliştirilen dinamik oynatıcı sayesinde, uygulama penceresi kapanmadan terminal üzerinden kesintisiz kelime girişi ve anlık animasyon değişimi sağlanmaktadır. Bu özellik kullanıcı deneyimini maksimize etmektedir.').font.size = Pt(11)

    # Dosyayı yeni haliyle kaydet
    doc.save('Proje_Raporu.docx')
    print("Orijinal rapor basariyla guncellendi!")

if __name__ == "__main__":
    update_original_report()
