// sidebar.js - Manages conversations list, pinning, renaming, deleting

let currentConversations = [];

async function loadConversations(searchQuery = '') {
    try {
        const url = `/api/conversations${searchQuery ? `?q=${encodeURIComponent(searchQuery)}` : ''}`;
        const response = await fetch(url, {
            headers: {
                ...getAuthHeader()
            }
        });
        
        if (!response.ok) throw new Error("Failed to load conversations");
        
        const conversations = await response.json();
        currentConversations = conversations;
        renderSidebar(conversations);
    } catch (err) {
        console.error(err);
    }
}

function renderSidebar(conversations) {
    const pinnedList = document.getElementById('pinned-chats-list');
    const recentList = document.getElementById('recent-chats-list');
    const pinnedSection = document.getElementById('pinned-chats-section');
    
    pinnedList.innerHTML = '';
    recentList.innerHTML = '';
    
    let hasPinned = false;
    
    const currentSessionId = localStorage.getItem('current_session_id');

    conversations.forEach(chat => {
        const li = document.createElement('li');
        li.className = `chat-list-item ${chat.id === currentSessionId ? 'active' : ''}`;
        li.dataset.id = chat.id;
        
        // Truncate title
        let displayTitle = chat.title;
        if (displayTitle.length > 25) {
            displayTitle = displayTitle.substring(0, 25) + '...';
        }
        
        li.innerHTML = `
            <div class="chat-title-container" style="flex: 1; display: flex; align-items: center; gap: 8px;">
                <i class="fas fa-comment-alt" style="font-size: 0.8rem; color: var(--text-muted)"></i>
                <span class="chat-title-text">${displayTitle}</span>
            </div>
            <div class="chat-actions">
                <button class="chat-options-btn" data-id="${chat.id}">
                    <i class="fas fa-ellipsis-h"></i>
                </button>
            </div>
        `;
        
        // Add click listener to load chat
        li.querySelector('.chat-title-container').addEventListener('click', () => {
            loadChatHistory(chat.id, chat.title);
        });
        
        // Add click listener to options
        li.querySelector('.chat-options-btn').addEventListener('click', (e) => {
            e.stopPropagation();
            showChatOptions(e, chat);
        });

        if (chat.is_pinned) {
            pinnedList.appendChild(li);
            hasPinned = true;
        } else {
            recentList.appendChild(li);
        }
    });
    
    pinnedSection.style.display = hasPinned ? 'block' : 'none';
}

function showChatOptions(event, chat) {
    // Remove any existing dropdowns
    document.querySelectorAll('.chat-context-menu').forEach(el => el.remove());
    
    const dropdown = document.createElement('div');
    dropdown.className = 'chat-context-menu context-menu';
    
    dropdown.innerHTML = `
        <button class="menu-action" data-action="pin">
            <i class="fas ${chat.is_pinned ? 'fa-thumbtack fa-rotate-90' : 'fa-thumbtack'}"></i> 
            ${chat.is_pinned ? 'Unpin Chat' : 'Pin Chat'}
        </button>
        <button class="menu-action" data-action="share">
            <i class="fas fa-share-alt"></i> Share Chat
        </button>
        <button class="menu-action" data-action="rename">
            <i class="fas fa-pencil-alt"></i> Rename
        </button>
        <button class="menu-action" data-action="delete" style="color: #ff4d4f;">
            <i class="fas fa-trash"></i> Delete Chat
        </button>
    `;
    
    // Position it next to the button
    const btnRect = event.currentTarget.getBoundingClientRect();
    dropdown.style.position = 'absolute';
    dropdown.style.top = `${btnRect.bottom + window.scrollY}px`;
    dropdown.style.left = `${btnRect.left + window.scrollX}px`;
    dropdown.style.zIndex = '1000';
    
    document.body.appendChild(dropdown);
    
    // Handle actions
    dropdown.querySelectorAll('.menu-action').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.stopPropagation();
            const action = e.currentTarget.dataset.action;
            dropdown.remove();
            
            if (action === 'pin') {
                await togglePin(chat.id);
            } else if (action === 'share') {
                try {
                    const response = await fetch(`/api/share/${chat.id}`, {
                        method: 'POST',
                        headers: getAuthHeader()
                    });
                    if (response.ok) {
                        const data = await response.json();
                        const fullUrl = window.location.origin + data.url;
                        const shareModal = document.getElementById('share-modal');
                        document.getElementById('share-url-input').value = fullUrl;
                        if (shareModal) shareModal.classList.remove('hidden');
                    }
                } catch (e) {
                    console.error("Failed to generate share link", e);
                }
            } else if (action === 'rename') {
                const newTitle = prompt("Enter new chat title:", chat.title);
                if (newTitle && newTitle.trim() !== '') {
                    await renameChat(chat.id, newTitle.trim());
                }
            } else if (action === 'delete') {
                if (confirm("Are you sure you want to delete this chat?")) {
                    await deleteChat(chat.id);
                }
            }
        });
    });
    
    // Close on outside click
    setTimeout(() => {
        const closeMenu = () => {
            dropdown.remove();
            document.removeEventListener('click', closeMenu);
        };
        document.addEventListener('click', closeMenu);
    }, 0);
}

async function togglePin(chatId) {
    try {
        await fetch(`/api/conversations/${chatId}/pin`, {
            method: 'POST',
            headers: getAuthHeader()
        });
        loadConversations();
    } catch (err) {
        console.error(err);
    }
}

async function renameChat(chatId, newTitle) {
    try {
        await fetch(`/api/conversations/${chatId}/title`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                ...getAuthHeader()
            },
            body: JSON.stringify({ title: newTitle })
        });
        
        // Update current chat title in header if it's the active one
        if (localStorage.getItem('current_session_id') === chatId) {
            document.getElementById('current-chat-title').textContent = newTitle;
        }
        
        loadConversations();
    } catch (err) {
        console.error(err);
    }
}

async function deleteChat(chatId) {
    try {
        await fetch(`/api/conversations/${chatId}`, {
            method: 'DELETE',
            headers: getAuthHeader()
        });
        
        if (localStorage.getItem('current_session_id') === chatId) {
            document.getElementById('new-chat-btn').click();
        }
        
        loadConversations();
    } catch (err) {
        console.error(err);
    }
}

// Search binding
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('chat-search');
    if (searchInput) {
        let debounceTimer;
        searchInput.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                loadConversations(e.target.value);
            }, 300);
        });
    }
    
    // Load initial
    if (checkAuth() && !window.location.pathname.includes('shared.html')) {
        loadConversations();
    }
});
