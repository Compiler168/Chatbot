window.voice = {
    isActive: false,
    recognition: null,
    synthesis: window.speechSynthesis,
    btn: null,
    input: null,
    
    init() {
        this.btn = document.getElementById('voice-btn');
        this.input = document.getElementById('chat-input');
        
        // Setup Speech Recognition
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            // Support both English and Urdu implicitly by not forcing a strict lang, 
            // but setting it to ur-PK or en-US can improve accuracy. Defaulting to en-US.
            this.recognition.lang = 'en-US'; 
            
            this.recognition.onstart = () => {
                this.isActive = true;
                this.btn.classList.add('recording');
                this.input.placeholder = "Listening...";
            };
            
            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                this.input.value = transcript;
                
                // Auto-send
                setTimeout(() => {
                    if (window.app && window.app.handleSend) {
                        window.app.handleSend();
                    }
                }, 500);
            };
            
            this.recognition.onerror = (event) => {
                console.error("Speech recognition error", event.error);
                this.stop();
            };
            
            this.recognition.onend = () => {
                this.stop();
            };
            
            // Toggle recording on button click
            this.btn.addEventListener('click', () => {
                if (this.isActive) {
                    this.recognition.stop();
                } else {
                    this.recognition.start();
                }
            });
            
        } else {
            console.warn("Speech Recognition API not supported in this browser.");
            this.btn.style.display = 'none'; // Hide if not supported
        }
    },
    
    stop() {
        this.isActive = false;
        this.btn.classList.remove('recording');
        this.input.placeholder = "Message Layyah AI...";
    },
    
    speak(text) {
        if (!this.synthesis) return;
        
        // Cancel any ongoing speech
        this.synthesis.cancel();
        
        // Strip markdown before speaking
        const plainText = text.replace(/[#*_]/g, '').replace(/\[(.*?)\]\(.*?\)/g, '$1');
        
        const utterance = new SpeechSynthesisUtterance(plainText);
        utterance.rate = 1.0;
        
        // Try to pick a decent voice if available
        const voices = this.synthesis.getVoices();
        if (voices.length > 0) {
            // Prefer Google voices or natural sounding ones
            const preferred = voices.find(v => v.name.includes('Google') || v.name.includes('Natural'));
            if (preferred) utterance.voice = preferred;
        }
        
        this.synthesis.speak(utterance);
    }
};

document.addEventListener('DOMContentLoaded', () => window.voice.init());
