const { useState, useEffect, useRef } = React;

const KNOWLEDGE = {
    corporate: {
        "Spidi Clicker": "Spidi Clicker — это игра-кликер, основанная на React от Wintozo Corporation. Доступна на телефонах и компьютерах. Официальный релиз состоялся 8 апреля 2026 года в знак примирения между Wintozo Corporation и Spidi. Роли: Wintozo Corporation (идея, разработка, управление кодом), Spidi (главный герой, иконки, музыка).",
        "Wintozo Messenger": "Wintozo Messenger — проект в стиле Frutiger Aero (июль 2025). Возобновлен 21 марта 2026 года. После версии 1.0 возникли проблемы с серверами, версия 1.1 выпущена не была.",
        "SpidiOS": "SpidiOS — симулятор «Spidi Phone». В январе 2026 года в Qwerty Corp разрабатывались только беты (1.1 Beta 1, 2, 3). Из-за ссоры между Qwerty Corp и Spidi релиз от Wintozo не вышел. В феврале 2026 года проект перешел к Spidi и вышел официально (один HTML-файл). К Wintozo не относится."
    },
    tts: {
        url_replacement: "Ссылка доступна в интерфейсе бота."
    },
    welcome: "WINTO BOT MOBILE\n\nОфициальный голосовой ассистент Wintozo Corporation.\n\nВозможности:\n- Голосовой ввод и вывод\n- Поиск информации\n- Данные о проектах Wintozo\n\nНажмите микрофон для голосового ввода. Включите автоозвучку для голосовых ответов."
};

function App() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [autoVoice, setAutoVoice] = useState(false);
    const [isListening, setIsListening] = useState(false);
    const chatEndRef = useRef(null);
    const recognitionRef = useRef(null);

    useEffect(() => {
        const saved = localStorage.getItem("winto_history");
        if (saved) {
            try { setMessages(JSON.parse(saved)); } catch (e) {}
        }

        if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognitionRef.current = new SpeechRecognition();
            recognitionRef.current.lang = "ru-RU";
            recognitionRef.current.continuous = false;
            recognitionRef.current.interimResults = false;

            recognitionRef.current.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                setIsListening(false);
                setInput(transcript);
                setTimeout(() => sendMessage(transcript), 100);
            };
            recognitionRef.current.onerror = () => setIsListening(false);
            recognitionRef.current.onend = () => setIsListening(false);
        }
    }, []);

    useEffect(() => {
        localStorage.setItem("winto_history", JSON.stringify(messages));
        if (chatEndRef.current) chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }, [messages]);

    const speak = (text) => {
        if (!window.speechSynthesis) return;
        window.speechSynthesis.cancel();
        const cleanText = text.replace(/https?:\/\/\S+/g, KNOWLEDGE.tts.url_replacement);
        const utterance = new SpeechSynthesisUtterance(cleanText);
        utterance.lang = "ru-RU";
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 0.95;

        const voices = window.speechSynthesis.getVoices();
        const ruVoices = voices.filter(v => v.lang.startsWith("ru"));
        if (ruVoices.length > 0) {
            const best = ruVoices.find(v => v.name.includes("Google") || v.name.includes("Microsoft")) || ruVoices[0];
            utterance.voice = best;
        }
        window.speechSynthesis.speak(utterance);
    };

    const startListening = () => {
        if (!recognitionRef.current) {
            alert("Голосовой ввод не поддерживается в этом браузере");
            return;
        }
        setIsListening(true);
        recognitionRef.current.start();
    };

    const fetchWiki = async (query) => {
        try {
            const resp = await fetch(`https://ru.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(query)}`);
            if (resp.ok) {
                const data = await resp.json();
                if (data.extract) {
                    const sentences = data.extract.split(". ").filter(s => s.trim());
                    return sentences.slice(0, 2).join(". ") + ".";
                }
            }
            const searchResp = await fetch(`https://ru.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(query)}&format=json&origin=*&srlimit=1`);
            const searchData = await searchResp.json();
            const results = searchData.query?.search || [];
            if (results.length > 0) return fetchWiki(results[0].title);
        } catch (e) {}
        return null;
    };

    const processMessage = async (text) => {
        const lower = text.toLowerCase();
        for (const [key, value] of Object.entries(KNOWLEDGE.corporate)) {
            if (lower.includes(key.toLowerCase())) return value;
        }

        if (lower.startsWith("что такое") || lower.startsWith("кто такой")) {
            const query = lower.replace(/^(что такое|кто такой)\s*/, "").replace(/\?$/, "").trim();
            const wiki = await fetchWiki(query);
            if (wiki) return "Результат поиска:\n\n" + wiki;
            return "Информация по запросу не найдена.";
        }

        if (lower.includes("привет") || lower.includes("здравствуй")) {
            return "Здравствуйте! Я Winto Bot — официальный голосовой ассистент Wintozo Corporation. Чем могу помочь?";
        }

        return "Winto Bot — официальный голосовой ассистент Wintozo Corporation.\n\nПоиск: спросите «что такое ...». Проекты: Spidi Clicker, Wintozo Messenger, SpidiOS. Голосовой ввод: нажмите микрофон. Автоозвучка: нажмите кнопку голоса.";
    };

    const sendMessage = async (textOverride = null) => {
        const userText = textOverride || input.trim();
        if (!userText) return;
        setInput("");
        setMessages(prev => [...prev, { role: "user", text: userText }]);
        const response = await processMessage(userText);
        setMessages(prev => [...prev, { role: "bot", text: response }]);
        if (autoVoice) speak(response);
    };

    const renderText = (text) => {
        const urlPattern = /(https?:\/\/[^\s]+)/g;
        const parts = text.split(urlPattern);
        return parts.map((part, i) => {
            if (part.startsWith("http://") || part.startsWith("https://")) {
                return <a key={i} href={part} target="_blank" rel="noopener noreferrer">{part}</a>;
            }
            return <span key={i}>{part}</span>;
        });
    };

    return (
        <div className="app">
            <div className="header">
                <div className="logo-area">
                    <img src="../icons/logo.jpg" alt="Winto" className="logo-img" />
                    <h1>WINTO BOT</h1>
                </div>
                <div className="voice-controls">
                    <button className={`voice-btn ${autoVoice ? "active" : ""}`} onClick={() => setAutoVoice(!autoVoice)}>
                        <img src={autoVoice ? "../icons/project_system/microphone.jpeg" : "../icons/logo.jpg"} alt="voice" className="icon-img" />
                        <span>{autoVoice ? "ON" : "OFF"}</span>
                    </button>
                    <button className={`voice-btn ${isListening ? "listening" : ""}`} onClick={startListening}>
                        <img src="../icons/project_system/microphone.jpeg" alt="mic" className="icon-img" />
                    </button>
                </div>
            </div>
            <div className="chat-container">
                {messages.map((msg, idx) => (
                    <div key={idx} className={`message ${msg.role}`}>
                        {renderText(msg.text)}
                    </div>
                ))}
                <div ref={chatEndRef} />
            </div>
            <div className="input-area">
                <input
                    value={input}
                    onChange={e => setInput(e.target.value)}
                    onKeyDown={e => e.key === "Enter" && sendMessage()}
                    placeholder="Введите сообщение..."
                />
                <button onClick={() => sendMessage()}>
                    <img src="../icons/project_system/cnopka_otpravit.jpg" alt="send" className="send-img" />
                </button>
            </div>
        </div>
    );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);