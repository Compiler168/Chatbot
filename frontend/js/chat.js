// Initialize marked.js options
marked.setOptions({
    breaks: true,
    gfm: true
});

window.chat = {
    container: null,
    typingIndicator: null,
    chatWrapper: null,

    init() {
        this.container = document.getElementById('chat-history');
        this.typingIndicator = document.getElementById('typing-indicator');
        this.chatWrapper = document.querySelector('.chat-wrapper');
    },

    scrollToBottom() {
        // Scroll the chat-wrapper container, not document.body
        if (this.chatWrapper) {
            this.chatWrapper.scrollTo({
                top: this.chatWrapper.scrollHeight,
                behavior: 'smooth'
            });
        }
    },

    addUserMessage(text) {
        if (!this.container) this.init();
        
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message-wrapper user';
        
        msgDiv.innerHTML = `
            <div class="avatar"><i class="fas fa-user"></i></div>
            <div class="message-content">
                <p>${DOMPurify.sanitize(text)}</p>
            </div>
        `;
        
        this.container.appendChild(msgDiv);
        this.scrollToBottom();
    },

    addAssistantMessage(text, sources = [], suggestions = []) {
        if (!this.container) this.init();
        
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message-wrapper assistant';
        
        // Parse markdown and sanitize
        const htmlContent = DOMPurify.sanitize(marked.parse(text));
        
        // Build sources HTML
        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            const badges = sources.map(s => 
                `<a href="${DOMPurify.sanitize(s.url)}" target="_blank" class="source-badge" title="${DOMPurify.sanitize(s.category)}">
                    <i class="fas fa-link"></i> ${DOMPurify.sanitize(s.title)}
                </a>`
            ).join('');
            
            sourcesHtml = `
                <div class="sources-container">
                    <div class="sources-label"><i class="fas fa-book-open"></i> Sources</div>
                    <div class="sources-list">${badges}</div>
                </div>
            `;
        }

        // Build suggestions HTML
        let suggestionsHtml = '';
        if (suggestions && suggestions.length > 0) {
            const chips = suggestions.map((s, idx) => 
                `<button class="suggestion-chip" data-suggestion-index="${idx}">${DOMPurify.sanitize(s)}</button>`
            ).join('');
            
            suggestionsHtml = `
                <div class="suggestions-container">
                    ${chips}
                </div>
            `;
        }
        
        msgDiv.innerHTML = `
            <div class="avatar" style="background-color: transparent;"><img src="Logo.png" alt="Layyah" style="width: 28px; height: 28px; object-fit: contain;"></div>
            <div class="message-content">
                ${htmlContent}
                ${sourcesHtml}
                ${suggestionsHtml}
                <div class="message-actions">
                    <button class="action-icon-btn copy-btn" title="Copy">
                        <i class="fas fa-copy"></i>
                    </button>
                    <button class="action-icon-btn speak-btn" title="Read Aloud">
                        <i class="fas fa-volume-up"></i>
                    </button>
                </div>
            </div>
        `;

        // Attach event listeners via closures (safe for any text content)
        const copyBtn = msgDiv.querySelector('.copy-btn');
        const speakBtn = msgDiv.querySelector('.speak-btn');

        if (copyBtn) {
            copyBtn.addEventListener('click', () => {
                this.copyText(copyBtn, text);
            });
        }
        
        if (speakBtn) {
            speakBtn.addEventListener('click', () => {
                if (window.voice) {
                    window.voice.speak(text);
                }
            });
        }

        // Attach suggestion chip click handlers
        if (suggestions && suggestions.length > 0) {
            const chipBtns = msgDiv.querySelectorAll('.suggestion-chip');
            chipBtns.forEach((chip, idx) => {
                chip.addEventListener('click', () => {
                    if (window.app && window.app.handleSend) {
                        window.app.handleSend(suggestions[idx]);
                    }
                });
            });
        }
        
        this.container.appendChild(msgDiv);
        this.scrollToBottom();
    },

    showTyping() {
        if (!this.typingIndicator) this.init();
        this.typingIndicator.classList.remove('hidden');
        this.scrollToBottom();
    },

    hideTyping() {
        if (!this.typingIndicator) this.init();
        this.typingIndicator.classList.add('hidden');
    },
    
    copyText(btn, text) {
        navigator.clipboard.writeText(text).then(() => {
            const icon = btn.querySelector('i');
            icon.className = 'fas fa-check';
            setTimeout(() => { icon.className = 'fas fa-copy'; }, 2000);
        }).catch(() => {
            // Fallback for older browsers or non-HTTPS
            const textarea = document.createElement('textarea');
            textarea.value = text;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            
            const icon = btn.querySelector('i');
            icon.className = 'fas fa-check';
            setTimeout(() => { icon.className = 'fas fa-copy'; }, 2000);
        });
    }
};

// Initialize on load
document.addEventListener('DOMContentLoaded', () => window.chat.init());
