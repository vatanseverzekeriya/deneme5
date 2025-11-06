# 🤖 AI YouTube Trading Signal Bot

YouTube canlı yayınlarından otomatik olarak trading sinyallerini algılayan ve OKX borsasında işlem yapan yapay zeka sistemi.

## 🌟 Özellikler

- ✅ YouTube canlı yayınlarını gerçek zamanlı izleme
- 🔍 OCR ile ekrandaki LONG/SHORT/TP sinyallerini algılama
- 📊 Mum kapanış zamanlamasına göre otomatik işlem
- 💰 OKX API entegrasyonu ile otomatik alım-satım
- 🎯 Yüksek hassasiyet ile sinyal tespiti
- 📝 Detaylı loglama ve hata yönetimi
- 🔄 Otomatik yeniden bağlanma ve hata kurtarma
- 🎨 Renkli konsol çıktıları

## 📋 Gereksinimler

- Python 3.11.0
- OKX hesabı ve API anahtarları
- YouTube canlı yayın linki
- GPU (opsiyonel, OCR hızlandırma için)

## 🚀 Kurulum

### 1. Depoyu Klonlayın

```bash
git clone <repo-url>
cd deneme5
```

### 2. Sanal Ortam Oluşturun

```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 4. Tesseract OCR Kurulumu (Opsiyonel)

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**MacOS:**
```bash
brew install tesseract
```

**Windows:**
[Tesseract Installer](https://github.com/UB-Mannheim/tesseract/wiki) adresinden indirin.

### 5. Yapılandırma

`.env.example` dosyasını `.env` olarak kopyalayın:

```bash
cp .env.example .env
```

`.env` dosyasını düzenleyin ve gerekli bilgileri girin:

```env
# OKX API Bilgileri
OKX_API_KEY=your_api_key_here
OKX_SECRET_KEY=your_secret_key_here
OKX_PASSPHRASE=your_passphrase_here

# Trading Ayarları
TRADING_SYMBOL=BTC/USDT:USDT
POSITION_SIZE=0.01
LEVERAGE=10
TRADING_MODE=demo  # demo veya live

# YouTube Ayarları
YOUTUBE_URL=https://www.youtube.com/watch?v=your_live_stream_id

# Mum Ayarları
TIMEFRAME=1m  # 1m, 5m, 15m, 1h, vb.

# Sinyal Tespit Ayarları
CONFIDENCE_THRESHOLD=0.7
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=0.3
SIGNAL_REGION_LEFT=0.7
SIGNAL_REGION_RIGHT=1.0

# Video Timer Ayarları (Mum kapanış sayacı)
USE_VIDEO_TIMER=true  # true: videodan sayaç oku, false: internal timer
TIMER_CONFIDENCE_THRESHOLD=0.5
TIMER_REGION_TOP=0.0
TIMER_REGION_BOTTOM=0.2
TIMER_REGION_LEFT=0.0
TIMER_REGION_RIGHT=0.3
```

## 🎯 Kullanım

### Botu Başlatma

```bash
python main.py
```

### Test Modu

Önce **demo modda** test etmenizi öneriyoruz:

```env
TRADING_MODE=demo
```

### Canlı Mod

Test sonrası canlı moda geçiş:

```env
TRADING_MODE=live
```

## ⏱️ Video Timer (Mum Kapanış Sayacı)

Videoda zaten mum kapanışına kalan süre gösteriliyorsa (örn: 4:59, 4:58... gibi geri sayım), bot doğrudan videodan bu sayacı okuyabilir:

```env
USE_VIDEO_TIMER=true
```

### Timer Bölgesi Ayarlama

Videodan sayacın nerede olduğunu belirtin:

```env
# Üst sol köşe (çoğu videoda)
TIMER_REGION_TOP=0.0
TIMER_REGION_BOTTOM=0.2
TIMER_REGION_LEFT=0.0
TIMER_REGION_RIGHT=0.3

# Üst orta
TIMER_REGION_TOP=0.0
TIMER_REGION_BOTTOM=0.15
TIMER_REGION_LEFT=0.4
TIMER_REGION_RIGHT=0.6
```

### Internal Timer Kullanımı

Eğer videoda sayaç yoksa, internal timer kullanın:

```env
USE_VIDEO_TIMER=false
TIMEFRAME=5m  # Mum periyodu
```

## 📊 Sinyal Tespit Bölgesi Ayarlama

Ekrandaki sinyallerin konumuna göre tespit bölgesini ayarlayın:

```env
# Üst sağ köşe için:
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=0.3
SIGNAL_REGION_LEFT=0.7
SIGNAL_REGION_RIGHT=1.0

# Tam ekran için:
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=1.0
SIGNAL_REGION_LEFT=0.0
SIGNAL_REGION_RIGHT=1.0
```

Değerler 0-1 arası normalize koordinatlardır.

## 🔧 OKX API Anahtarı Oluşturma

1. [OKX](https://www.okx.com) hesabınıza giriş yapın
2. **Account** → **API** → **Create API Key** gidin
3. İzinleri ayarlayın:
   - **Trade**: Evet
   - **Read**: Evet
   - **Withdraw**: Hayır (güvenlik için)
4. IP whitelist ekleyin (opsiyonel ama önerilir)
5. API Key, Secret Key ve Passphrase'i kaydedin

## 📝 Sinyal Formatları

Bot şu sinyalleri algılar:

- **LONG**: `LONG`, `BUY`, `LONG ENTRY`, `ENTRY LONG`
- **SHORT**: `SHORT`, `SELL`, `SHORT ENTRY`, `ENTRY SHORT`
- **TAKE PROFIT**: `TP`, `TAKE PROFIT`, `TARGET`, `T.P`

## 🏗️ Proje Yapısı

```
deneme5/
├── main.py                    # Ana uygulama
├── config.py                  # Yapılandırma yönetimi
├── logger_config.py           # Loglama yapılandırması
├── youtube_stream_capture.py  # YouTube stream yakalama
├── signal_detector.py         # OCR sinyal tespiti (LONG/SHORT/TP)
├── timer_detector.py          # OCR video timer tespiti (yeni!)
├── okx_trader.py             # OKX trading API
├── candle_timer.py           # Internal mum kapanış zamanlaması
├── requirements.txt          # Python bağımlılıkları
├── .env                      # Yapılandırma (GİZLİ)
├── .env.example             # Örnek yapılandırma
├── README.md                # Bu dosya
└── USAGE_GUIDE.md           # Detaylı kullanım kılavuzu
```

## 🔍 Detaylı Çalışma Mantığı

### Video Timer Modu (Önerilen)

1. **Stream Yakalama**: YouTube canlı yayını streamlink ile yakalanır
2. **Frame İşleme**: Her 2. frame işlenir (performans için)
3. **Timer Okuma**: Video içindeki geri sayım OCR ile okunur (örn: 4:37, 4:36...)
4. **Sinyal Tespiti**: Geri sayım 10 saniye altına indiğinde OCR ile sinyal aranır
5. **Senkronizasyon**: Geri sayım 0:00'a ulaşana kadar beklenir
6. **İşlem Gerçekleştirme**: Tam mum kapanışında OKX API ile işlem yapılır
7. **Pozisyon Yönetimi**: Yeni sinyal geldiğinde eski pozisyon kapatılır

### Internal Timer Modu

1. **Stream Yakalama**: YouTube canlı yayını streamlink ile yakalanır
2. **Frame İşleme**: Her 2. frame işlenir (performans için)
3. **Internal Timer**: Sistem saatine göre mum kapanışı hesaplanır
4. **Sinyal Tespiti**: Mum kapanışına 10 saniye kala OCR ile sinyal aranır
5. **Zaman Senkronizasyonu**: Hesaplanan mum kapanış zamanı beklenir
6. **İşlem Gerçekleştirme**: OKX API ile otomatik işlem yapılır
7. **Pozisyon Yönetimi**: Yeni sinyal geldiğinde eski pozisyon kapatılır

**Not**: Video timer modu daha doğrudur çünkü videonun zamanlaması ile birebir senkronizedir.

## ⚠️ Önemli Notlar

- **İlk test DEMO modda yapın!**
- API anahtarlarınızı kimseyle paylaşmayın
- `.env` dosyasını Git'e yüklemeyin
- Küçük pozisyon boyutlarıyla başlayın
- İnternet bağlantınızın kararlı olduğundan emin olun
- YouTube stream kalitesi sinyal tespitini etkiler

## 🐛 Hata Ayıklama

### Debug Mode

Daha fazla log için:

```env
LOG_LEVEL=DEBUG
```

### OCR Debug

**Sinyal tespit** bölgesini görmek için `main.py` içinde:

```python
signal, confidence = signal_detector.detect_signal(frame, save_debug=True)
```

Bu `debug_roi.jpg` ve `debug_processed.jpg` dosyalarını oluşturur.

**Timer tespit** bölgesini görmek için `main.py` içinde:

```python
seconds_remaining, timer_confidence = timer_detector.detect_countdown(frame, save_debug=True)
```

Bu `debug_timer_roi.jpg` ve `debug_timer_processed.jpg` dosyalarını oluşturur.

### Stream Bağlantı Sorunları

- YouTube URL'nin canlı yayın olduğundan emin olun
- Streamlink versiyonunu güncelleyin: `pip install -U streamlink`
- VPN kullanıyorsanız kapatmayı deneyin

## 📈 Performans İpuçları

- GPU varsa EasyOCR otomatik kullanır
- `CONFIDENCE_THRESHOLD` değerini artırarak yanlış tespitleri azaltın
- `SIGNAL_REGION` değerlerini optimize edin
- Daha hızlı timeframe için `TIMEFRAME=1m` kullanın

## 🔐 Güvenlik

- API anahtarlarını `.env` dosyasında saklayın
- `.env` dosyasını `.gitignore`'a ekleyin
- IP whitelist kullanın
- Withdraw iznini kapalı tutun
- Düşük pozisyon limitleri ayarlayın

## 📞 Destek

Sorun yaşarsanız:

1. Logları kontrol edin: `logs/` klasörü
2. `.env` yapılandırmasını gözden geçirin
3. API anahtarlarının doğru olduğunu kontrol edin
4. YouTube stream'in aktif olduğunu doğrulayın

## 📄 Lisans

MIT License

## ⚖️ Sorumluluk Reddi

Bu bot eğitim amaçlıdır. Gerçek para ile kullanmadan önce kapsamlı testler yapın. Finansal kayıplardan kullanıcı sorumludur. Yatırım tavsiyesi değildir.

---

**🎉 Başarılar dileriz!**
