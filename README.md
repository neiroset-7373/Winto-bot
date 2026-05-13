# Winto Bot — Official Voice Assistant

Wintozo Corporation © 2026

---

## 📱 Установка и запуск

### 🖥️ Desktop (Windows)

#### Требования
- Python 3.14.5+
- Windows 10/11

#### Установка зависимостей
```powershell
cd computer
pip install -r requirements.txt
```

#### Запуск
```powershell
python main.py
```

#### Голосовые функции
- **TTS**: pyttsx3 (SAPI5) — использует системные голоса Windows
- **STT**: SpeechRecognition + sounddevice + Google Speech API
- Автоматический выбор лучшего русского голоса (Microsoft Irina при наличии)
- Скорость речи: 190 (≈180-200 слов/мин)
- Ссылки не зачитываются

---

### 📲 Android (APK)

#### Сборка через GitHub Actions

1. Push код в GitHub репозиторий
2. Перейди в **Actions** → **Build Android APK**
3. Нажми **Run workflow**
4. После завершения скачай `winto-bot-debug.apk` из **Artifacts**

#### Локальная сборка (опционально)

```bash
cd phone
npm install
npx cap sync android
npx cap open android
```

В Android Studio: **Build** → **Build Bundle(s) / APK(s)** → **Build APK(s)**

#### Голосовые функции
- **TTS**: Web Speech API — использует системные голоса Android
- **STT**: Web Speech API (webkitSpeechRecognition)
- Автоматический выбор лучшего русского голоса (Google, Microsoft)
- Скорость речи: 1.0 (нормальная)
- Ссылки не зачитываются

---

## 🎨 Возможности

- ✅ Голосовой ввод (нажми 🎙️)
- ✅ Голосовой вывод (нажми 🔊 для автоозвучки)
- ✅ Поиск информации (спроси «что такое ...»)
- ✅ Информация о проектах Wintozo
- ✅ Неоновая голографическая тема
- ✅ Сохранение истории чата
- ✅ Без регистрации

---

## 📁 Структура проекта

```
/
├── shared/
│   └── knowledge.json     # База знаний
├── computer/
│   ├── main.py            # Десктоп-приложение
│   ├── ui_styles.py       # Неоновая тема
│   ├── history.json       # История чата
│   └── requirements.txt   # Зависимости
├── phone/
│   ├── index.html         # Мобильный интерфейс
│   ├── style.css          # Неоновые стили
│   ├── script.js          # React-логика
│   ├── package.json       # NPM зависимости
│   └── capacitor.config.json
└── .github/workflows/
    └── android.yml        # GitHub Actions для APK
```

---

## 🔧 Настройка голоса

### Windows
Голос выбирается автоматически из системных. Для изменения:
```python
# В computer/main.py (класс TTSManager)
# Замени приоритеты голосов:
if "irina" in name_lower:
    priority.insert(0, voice)
```

### Android
Голос выбирается автоматически из системных. Для изменения:
```javascript
// В phone/script.js (функция speak)
const bestVoice = ruVoices.find(v => 
    v.name.includes("Google") || 
    v.name.includes("Microsoft")
) || ruVoices[0];
```

---

## ⚠️ Примечания

- Голосовой ввод требует микрофон
- Для поиска информации используется интернет
- История чата хранится локально (без регистрации)

---

Wintozo Corporation © 2026