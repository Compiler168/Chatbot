// Create app namespace FIRST so it's available when DOMContentLoaded fires
window.app = {};

// Global Application State
window.appState = {
    isTyping: false
};

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const newChatBtn = document.getElementById('new-chat-btn');
    const welcomeScreen = document.getElementById('welcome-screen');
    const chatHistory = document.getElementById('chat-history');
    const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
    const sidebar = document.querySelector('.sidebar');
    const shareBtn = document.getElementById('share-chat-btn');
    const currentChatTitle = document.getElementById('current-chat-title');

    // Auto-resize textarea
    chatInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
        
        // Enable/disable send button
        if (this.value.trim().length > 0) {
            sendBtn.removeAttribute('disabled');
        } else {
            sendBtn.setAttribute('disabled', 'true');
        }
    });

    // Handle Enter to send (Shift+Enter for newline)
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (!sendBtn.disabled) {
                handleSend();
            }
        }
    });

    // Handle Send Button click
    sendBtn.addEventListener('click', handleSend);

    // Handle New Chat
    newChatBtn.addEventListener('click', () => {
        if (window.appState.isTyping) return;
        
        // Generate new session (clear local storage ID)
        localStorage.removeItem('current_session_id');
        
        chatHistory.innerHTML = '';
        chatHistory.classList.add('hidden');
        welcomeScreen.classList.remove('hidden');
        chatInput.value = '';
        chatInput.style.height = 'auto';
        sendBtn.setAttribute('disabled', 'true');
        currentChatTitle.textContent = "New Chat";
        shareBtn.style.display = 'none';
        
        // Refresh sidebar to remove active state
        if (typeof loadConversations === 'function') loadConversations();
    });

    // Mobile sidebar toggle
    if (mobileMenuToggle && sidebar) {
        mobileMenuToggle.addEventListener('click', () => {
            sidebar.classList.toggle('sidebar-open');
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (sidebar.classList.contains('sidebar-open') &&
                !sidebar.contains(e.target) &&
                !mobileMenuToggle.contains(e.target)) {
                sidebar.classList.remove('sidebar-open');
            }
        });
    }

    // Share Modal Logic
    const shareModal = document.getElementById('share-modal');
    if (shareBtn && shareModal) {
        shareBtn.addEventListener('click', async () => {
            const currentSession = localStorage.getItem('current_session_id');
            if (!currentSession) return;
            
            try {
                const response = await fetch(`/api/share/${currentSession}`, {
                    method: 'POST',
                    headers: getAuthHeader()
                });
                
                if (response.ok) {
                    const data = await response.json();
                    const fullUrl = window.location.origin + data.url;
                    document.getElementById('share-url-input').value = fullUrl;
                    shareModal.classList.remove('hidden');
                }
            } catch (e) {
                console.error("Failed to generate share link", e);
            }
        });
        
        document.querySelector('.close-modal').addEventListener('click', () => {
            shareModal.classList.add('hidden');
        });
        
        document.getElementById('copy-link-btn').addEventListener('click', () => {
            const input = document.getElementById('share-url-input');
            input.select();
            document.execCommand('copy');
            const btn = document.getElementById('copy-link-btn');
            const originalText = btn.textContent;
            btn.textContent = 'Copied!';
            setTimeout(() => btn.textContent = originalText, 2000);
        });
    }

    // Load Chat History Function
    window.loadChatHistory = async function(chatId, title) {
        if (window.appState.isTyping) return;
        
        try {
            const response = await fetch(`/api/conversations/${chatId}`, {
                headers: getAuthHeader()
            });
            
            if (!response.ok) throw new Error("Failed to load chat");
            
            const chat = await response.json();
            
            // Setup UI
            localStorage.setItem('current_session_id', chatId);
            welcomeScreen.classList.add('hidden');
            chatHistory.classList.remove('hidden');
            chatHistory.innerHTML = '';
            
            currentChatTitle.textContent = chat.title;
            shareBtn.style.display = 'block';
            
            // Render messages
            chat.messages.forEach(msg => {
                if (msg.role === 'user') {
                    window.chat.addUserMessage(msg.content);
                } else {
                    window.chat.addAssistantMessage(msg.content, msg.sources, msg.suggestions);
                }
            });
            
            // Re-render sidebar to highlight active
            if (typeof loadConversations === 'function') loadConversations();
            
            // Close mobile sidebar if open
            sidebar.classList.remove('sidebar-open');
            
        } catch (e) {
            console.error("Error loading chat:", e);
        }
    };

    // Main Send Handler
    async function handleSend(textOverride = null) {
        if (window.appState.isTyping) return;
        
        // If textOverride is an Event object (e.g., from button click), ignore it
        if (textOverride && typeof textOverride === 'object') {
            textOverride = null;
        }
        
        const message = textOverride || chatInput.value.trim();
        if (!message) return;

        // Reset input
        chatInput.value = '';
        chatInput.style.height = 'auto';
        sendBtn.setAttribute('disabled', 'true');
        
        // Hide welcome screen, show chat
        welcomeScreen.classList.add('hidden');
        chatHistory.classList.remove('hidden');

        // Add user message
        window.chat.addUserMessage(message);
        
        // Show typing indicator
        window.appState.isTyping = true;
        window.chat.showTyping();

        try {
            const currentSessionId = localStorage.getItem('current_session_id');
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    ...getAuthHeader()
                },
                body: JSON.stringify({
                    message: message,
                    session_id: currentSessionId
                })
            });

            if (!response.ok) {
                if (response.status === 401) {
                    logout();
                    return;
                }
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();
            
            // Update session ID from server
            if (data.session_id && data.session_id !== currentSessionId) {
                localStorage.setItem('current_session_id', data.session_id);
                shareBtn.style.display = 'block';
                // Refresh sidebar to show new chat
                if (typeof loadConversations === 'function') loadConversations();
            }
            
            // Hide typing and add assistant message
            window.chat.hideTyping();
            window.appState.isTyping = false;
            
            window.chat.addAssistantMessage(data.response, data.sources, data.suggestions);
            
            // Read answer aloud if voice is active
            if (window.voice && window.voice.isActive) {
                window.voice.speak(data.response);
            }
            
        } catch (error) {
            console.error("Chat error:", error);
            window.chat.hideTyping();
            window.appState.isTyping = false;
            window.chat.addAssistantMessage("I encountered an error connecting to the server. Please check your connection and try again.", [], []);
        }
    }

    // Expose handleSend globally
    window.app.handleSend = handleSend;
});
