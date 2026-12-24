# NOVA AI (bulut sürümü)
Her şey uzak sunucularda çalışır; bilgisayarında kurulum gerekmez.

1. console.groq.com: ücretsiz hesap aç, API anahtarı oluştur. Kart ekleme.
2. github.com: **private** bir depo aç, bu klasörün içindekileri yükle (`.streamlit` dahil).
3. share.streamlit.io: GitHub ile gir, depoyu seç, ana dosya `app.py`.
4. Advanced settings > Secrets alanına `secrets.ornek.toml` içeriğini kendi değerlerinle yapıştır.
5. Deploy. Verilen adresi telefondan veya bilgisayardan aç.

İsteğe bağlı secrets: `NOVA_CLOUD_MODEL`, `NOVA_CLOUD_BASE_URL`.
Ücretli bir sağlayıcı veya hesap kullanırsan ücret oluşabilir.
Sohbet geçmişi sunucu yeniden başlayınca silinebilir; "Sohbeti indir" ile sakla.
Mesajlar Groq'a, web aramaları arama servisine gider.
