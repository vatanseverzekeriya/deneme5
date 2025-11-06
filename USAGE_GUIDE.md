# 📖 Kullanım Kılavuzu

## Hızlı Başlangıç

### 1. Kurulum Sonrası İlk Adımlar

```bash
# .env dosyasını oluştur
cp .env.example .env

# .env dosyasını düzenle
nano .env  # veya favori editörünüz
```

### 2. OKX API Anahtarlarını Ekleme

```env
OKX_API_KEY=xxxxx-xxxxx-xxxxx
OKX_SECRET_KEY=xxxxxxxxxxxxxxxx
OKX_PASSPHRASE=YourPassphrase123
```

### 3. YouTube Canlı Yayın URL'si

```env
YOUTUBE_URL=https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### 4. Demo Modda Test

```bash
# TRADING_MODE=demo olduğundan emin olun
python main.py
```

## 🎯 Sinyal Tespit Bölgesi Ayarlama

### Adım 1: Tam Ekran Tarama

İlk başta tam ekranı tarayın:

```env
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=1.0
SIGNAL_REGION_LEFT=0.0
SIGNAL_REGION_RIGHT=1.0
```

### Adım 2: Debug Modunu Aktifleştir

`signal_detector.py` dosyasında geçici olarak:

```python
signal, confidence = signal_detector.detect_signal(frame, save_debug=True)
```

### Adım 3: Debug Resimlerini İncele

Bot çalışırken `debug_roi.jpg` ve `debug_processed.jpg` dosyaları oluşacak.

### Adım 4: Bölgeyi Optimize Et

Sinyallerin genelde nerede göründüğünü tespit edin ve bölgeyi daraltın:

**Üst Sağ Köşe:**
```env
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=0.2
SIGNAL_REGION_LEFT=0.8
SIGNAL_REGION_RIGHT=1.0
```

**Alt Orta:**
```env
SIGNAL_REGION_TOP=0.8
SIGNAL_REGION_BOTTOM=1.0
SIGNAL_REGION_LEFT=0.3
SIGNAL_REGION_RIGHT=0.7
```

## 📊 Timeframe Ayarlama

### Desteklenen Timeframe'ler

```env
TIMEFRAME=1m   # 1 dakika
TIMEFRAME=5m   # 5 dakika
TIMEFRAME=15m  # 15 dakika
TIMEFRAME=1h   # 1 saat
TIMEFRAME=4h   # 4 saat
TIMEFRAME=1d   # 1 gün
```

### Öneriler

- **Scalping**: `1m` veya `5m`
- **Day Trading**: `15m` veya `1h`
- **Swing Trading**: `4h` veya `1d`

## 💰 Pozisyon Boyutu ve Risk Yönetimi

### Pozisyon Boyutu Hesaplama

```python
# Hesaplama örneği
account_balance = 1000  # USDT
risk_per_trade = 0.02   # %2
position_size = account_balance * risk_per_trade / leverage

# Örnek: 1000 USDT, %2 risk, 10x leverage
position_size = 1000 * 0.02 / 10 = 0.002 BTC
```

### .env'de Ayarlama

```env
POSITION_SIZE=0.002
LEVERAGE=10
```

### Risk Seviyeleri

**Düşük Risk (Önerilen):**
```env
POSITION_SIZE=0.01
LEVERAGE=5
```

**Orta Risk:**
```env
POSITION_SIZE=0.05
LEVERAGE=10
```

**Yüksek Risk (DİKKAT!):**
```env
POSITION_SIZE=0.1
LEVERAGE=20
```

## 🔍 OCR Ayarlama

### Confidence Threshold

```env
# Çok fazla yanlış sinyal varsa artırın
CONFIDENCE_THRESHOLD=0.8

# Sinyalleri kaçırıyorsanız azaltın
CONFIDENCE_THRESHOLD=0.6
```

### Tespit Hassasiyeti

Varsayılan: `0.7` (iyi bir dengedir)

- `0.5-0.6`: Daha fazla sinyal, daha fazla yanlış alarm
- `0.7-0.8`: Dengeli
- `0.8-0.9`: Daha az sinyal, daha yüksek doğruluk

## 🚨 Hata Durumları ve Çözümleri

### 1. "Stream is not active"

**Çözüm:**
- YouTube URL'nin doğru olduğunu kontrol edin
- Canlı yayının aktif olduğunu doğrulayın
- Streamlink'i güncelleyin: `pip install -U streamlink`

### 2. "OKX API Error: Invalid signature"

**Çözüm:**
- API anahtarlarını kontrol edin
- Sistem saatinin doğru olduğunu kontrol edin
- API izinlerini kontrol edin (Trade + Read)

### 3. "No signals detected"

**Çözüm:**
- Debug mode'u açın
- Sinyal bölgesini ayarlayın
- Confidence threshold'u düşürün
- Stream kalitesini kontrol edin

### 4. "Insufficient balance"

**Çözüm:**
- OKX hesap bakiyenizi kontrol edin
- POSITION_SIZE'ı küçültün
- Leverage'ı ayarlayın

## 📈 İzleme ve Loglama

### Log Seviyeleri

```env
LOG_LEVEL=DEBUG   # Her şeyi göster (çok detaylı)
LOG_LEVEL=INFO    # Normal bilgiler (önerilen)
LOG_LEVEL=WARNING # Sadece uyarılar
LOG_LEVEL=ERROR   # Sadece hatalar
```

### Log Dosyaları

Loglar `logs/` klasöründe saklanır:

```bash
logs/trading_bot_20250106_143022.log
```

### Önemli Log Mesajları

```
✓ Stream capture started successfully
✓ NEW SIGNAL DETECTED: LONG (Confidence: 85%)
✓ LONG position opened successfully
⚠ Stream is not active, attempting to reconnect...
✗ Failed to open LONG position
```

## 🎮 Canlı Kullanım Senaryoları

### Senaryo 1: Gün İçi Scalping

```env
TRADING_SYMBOL=BTC/USDT:USDT
POSITION_SIZE=0.01
LEVERAGE=10
TIMEFRAME=1m
CONFIDENCE_THRESHOLD=0.75
```

### Senaryo 2: Konservvatif Swing Trading

```env
TRADING_SYMBOL=ETH/USDT:USDT
POSITION_SIZE=0.05
LEVERAGE=5
TIMEFRAME=1h
CONFIDENCE_THRESHOLD=0.8
```

### Senaryo 3: Altcoin Trading

```env
TRADING_SYMBOL=SOL/USDT:USDT
POSITION_SIZE=0.02
LEVERAGE=8
TIMEFRAME=5m
CONFIDENCE_THRESHOLD=0.7
```

## 🔄 Sistemli Çalışma

### Günlük Rutinler

1. **Sabah Kontrolü:**
   ```bash
   # Logları kontrol et
   tail -f logs/trading_bot_*.log

   # Pozisyonları kontrol et (OKX web/app)
   ```

2. **Bot Başlatma:**
   ```bash
   # Demo test
   python main.py

   # Her şey OK ise Ctrl+C ile durdur
   # TRADING_MODE=live yap
   # Tekrar başlat
   python main.py
   ```

3. **Akşam Kapanış:**
   ```bash
   # Tüm pozisyonları manuel kapat
   # Botu durdur (Ctrl+C)
   # Günlük logları incele
   ```

## 🛡️ Güvenlik Kontrol Listesi

- [ ] `.env` dosyası `.gitignore`'da
- [ ] API anahtarları yalnızca Trade + Read izinli
- [ ] IP whitelist ayarlandı
- [ ] Demo modda test edildi
- [ ] Küçük pozisyon boyutlarıyla başlandı
- [ ] Stop-loss stratejisi planlandı
- [ ] İnternet bağlantısı kararlı
- [ ] Hesap bakiyesi yeterli

## 📊 Performans Metrikleri

### İzlenmesi Gerekenler

1. **Sinyal Doğruluğu**: Kaç sinyal doğru, kaç yanlış?
2. **Gecikme**: Sinyal ile işlem arası süre
3. **Kazanç/Kayıp Oranı**: Win rate %kaç?
4. **Ortalama Getiri**: İşlem başına ortalama kar/zarar

### Optimizasyon

- Düşük doğruluk: `CONFIDENCE_THRESHOLD` artır
- Çok az sinyal: `SIGNAL_REGION` genişlet
- Gecikmeler: İnternet/sunucu kontrol et

---

**💡 İpucu**: Her zaman küçük başlayın ve sistemi öğrenin. Güven kazandıkça pozisyon büyüklüğünü artırın.

**⚠️ Uyarı**: Finansal piyasalar risklidir. Kaybetmeyi göze alabileceğiniz miktarla işlem yapın.
