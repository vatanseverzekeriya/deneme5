# 🚀 Hızlı Başlangıç Kılavuzu

Bu kılavuz https://www.youtube.com/watch?v=jkP1Sw7M2iU canlı yayını için hazırlanmıştır.

## 1️⃣ Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

## 2️⃣ OKX API Anahtarlarınızı Alın

### Demo Hesap (Test için önerilir)

1. [OKX Demo Trading](https://www.okx.com/demo-trading) sayfasına gidin
2. Demo hesap oluşturun (gerçek para gerektirmez)
3. **Account** → **API** → **Create API Key**
4. İzinler:
   - ✅ **Read**
   - ✅ **Trade**
   - ❌ **Withdraw** (kapalı)
5. API Key, Secret Key ve Passphrase'i kopyalayın

### Canlı Hesap (Deneyimli kullanıcılar için)

1. [OKX](https://www.okx.com) hesabınıza giriş yapın
2. **Account** → **API** → **Create API Key**
3. Aynı izinleri ayarlayın
4. IP whitelist ekleyin (güvenlik için)

## 3️⃣ .env Dosyasını Düzenleyin

`.env` dosyası zaten oluşturulmuş, sadece OKX API anahtarlarınızı ekleyin:

```bash
nano .env
```

veya favori editörünüzle açın ve şu satırları düzenleyin:

```env
OKX_API_KEY=xxxxx-xxxxx-xxxxx-xxxxx
OKX_SECRET_KEY=xxxxxxxxxxxxxxxxxxxxxxxx
OKX_PASSPHRASE=YourPassphrase123
```

**Önemli**: `TRADING_MODE=demo` olarak bırakın ilk test için!

## 4️⃣ İlk Test - Debug Mode

Timer ve sinyal bölgelerini optimize etmek için debug mode ile başlayın:

```bash
python main.py
```

Bot çalışmaya başladıktan sonra **Ctrl+C** ile durdurun ve şu dosyaları kontrol edin:

- `debug_timer_roi.jpg` - Timer bölgesi (mum kapanış sayacı)
- `debug_roi.jpg` - Sinyal bölgesi (LONG/SHORT/TP)

### Debug Mode'u Aktifleştirme

`main.py` dosyasını açın ve şu satırları bulun:

**Satır 188 civarı** (timer için):
```python
# Bunu:
seconds_remaining, timer_confidence = timer_detector.detect_countdown(frame, save_debug=False)

# Bununla değiştirin:
seconds_remaining, timer_confidence = timer_detector.detect_countdown(frame, save_debug=True)
```

**Satır 219 civarı** (sinyal için):
```python
# Bunu:
signal, confidence = signal_detector.detect_signal(frame, save_debug=False)

# Bununla değiştirin:
signal, confidence = signal_detector.detect_signal(frame, save_debug=True)
```

## 5️⃣ Bölgeleri Optimize Edin

Debug resimlerine bakarak `.env` dosyasındaki bölgeleri ayarlayın:

### Timer Bölgesi

Mum kapanış sayacının nerede olduğunu tespit edin ve `.env`'de ayarlayın:

```env
# Örnek: Üst sol köşe
TIMER_REGION_TOP=0.0
TIMER_REGION_BOTTOM=0.15
TIMER_REGION_LEFT=0.0
TIMER_REGION_RIGHT=0.25
```

### Sinyal Bölgesi

LONG/SHORT/TP sinyallerinin nerede göründüğünü tespit edin:

```env
# Örnek: Sağ taraf
SIGNAL_REGION_TOP=0.0
SIGNAL_REGION_BOTTOM=0.4
SIGNAL_REGION_LEFT=0.6
SIGNAL_REGION_RIGHT=1.0
```

## 6️⃣ Demo Modda Çalıştırın

Debug kapatıldıktan sonra normal modda başlatın:

```bash
python main.py
```

### Beklenen Çıktı

```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║         🤖 AI YouTube Trading Signal Bot 🤖                 ║
║                                                              ║
║              Automated Trading with Video Analysis          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

INFO - Starting AI YouTube Trading Signal Bot
INFO - Trading Mode: DEMO
INFO - Symbol: BTC/USDT:USDT
INFO - Timeframe: 5m
INFO - Leverage: 10x
INFO - Position Size: 0.01
INFO - Timer Source: Video Countdown
INFO - Stream capture started successfully
INFO - Bot is now running. Press Ctrl+C to stop.
```

## 7️⃣ Logları İzleyin

Bot çalışırken şunları göreceksiniz:

```
DEBUG - Video countdown: 4:37 (Confidence: 0.85)
DEBUG - Video countdown: 0:08 (Confidence: 0.92)
INFO - ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INFO - NEW SIGNAL DETECTED: LONG (Confidence: 87%)
INFO - Waiting for video countdown (0:07) before executing trade...
INFO - Countdown: 0:05
INFO - Countdown: 0:00
INFO - Opening LONG position...
INFO - ✓ LONG position opened successfully
INFO - ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## 8️⃣ OKX Pozisyonları Kontrol Edin

Demo hesabınızdaki pozisyonları kontrol edin:

1. [OKX Demo Trading](https://www.okx.com/demo-trading) sayfasına gidin
2. **Positions** sekmesine tıklayın
3. Botun açtığı pozisyonları görün

## 9️⃣ Canlı Moda Geçiş (Opsiyonel)

Demo'da her şey yolunda gittikten sonra:

1. `.env` dosyasını açın:
   ```bash
   nano .env
   ```

2. Trading mode'u değiştirin:
   ```env
   TRADING_MODE=live
   ```

3. **Küçük pozisyon** ile başlayın:
   ```env
   POSITION_SIZE=0.01  # Çok küçük tut
   LEVERAGE=5          # Düşük leverage
   ```

4. Botu yeniden başlatın:
   ```bash
   python main.py
   ```

## 🛑 Botu Durdurmak

```
Ctrl + C
```

Bot güvenli şekilde kapanacak ve tüm kaynakları temizleyecektir.

## 📊 Performans İzleme

Loglar `logs/` klasöründe saklanır:

```bash
# En son logu görüntüle
tail -f logs/trading_bot_*.log

# Tüm logları listele
ls -lh logs/
```

## ⚠️ Önemli Hatırlatmalar

1. ✅ **İlk test mutlaka DEMO modda**
2. ✅ **Timer ve sinyal bölgelerini debug mode ile optimize edin**
3. ✅ **Küçük pozisyonlarla başlayın**
4. ✅ **Logları düzenli kontrol edin**
5. ✅ **İnternet bağlantınızın stabil olduğundan emin olun**
6. ❌ **Withdraw iznini asla açmayın**
7. ❌ **API anahtarlarınızı kimseyle paylaşmayın**

## 🆘 Sorun Giderme

### "Stream is not active" Hatası

```bash
# Streamlink'i güncelleyin
pip install -U streamlink

# VPN varsa kapatın
```

### "No signals detected"

- Debug mode'da sinyal bölgesini kontrol edin
- CONFIDENCE_THRESHOLD değerini düşürün (0.6'ya)
- Sinyal bölgesini genişletin

### "OKX API Error"

- API anahtarlarını kontrol edin
- API izinlerini kontrol edin (Trade + Read)
- Demo/Live modunu kontrol edin

### "Timer not detected"

- Debug mode'da timer bölgesini kontrol edin
- TIMER_REGION değerlerini ayarlayın
- TIMER_CONFIDENCE_THRESHOLD değerini düşürün (0.3'e)

## 📞 Yardım

Sorun yaşarsanız:

1. `logs/` klasöründeki en son log dosyasını kontrol edin
2. Debug resimlerini kontrol edin
3. `.env` dosyasını gözden geçirin
4. README.md ve USAGE_GUIDE.md dosyalarına bakın

---

**🎉 Başarılar! İyi tradeler!** 🚀
