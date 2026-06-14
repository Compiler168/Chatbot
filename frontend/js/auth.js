// auth.js - Authentication State Management

function checkAuth() {
    const token = localStorage.getItem('access_token');
    
    // If not on login page and no token, redirect to login
    if (!token && !window.location.pathname.includes('login.html') && !window.location.pathname.includes('shared.html')) {
        window.location.href = '/login.html';
        return false;
    }
    
    return true;
}

function getUser() {
    const userStr = localStorage.getItem('user_info');
    if (userStr) {
        try {
            return JSON.parse(userStr);
        } catch (e) {
            return null;
        }
    }
    return null;
}

function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_info');
    localStorage.removeItem('current_session_id');
    window.location.href = '/login.html';
}

function getAuthHeader() {
    const token = localStorage.getItem('access_token');
    return token ? { 'Authorization': `Bearer ${token}` } : {};
}

// Check auth on load
document.addEventListener('DOMContentLoaded', () => {
    if (checkAuth() && !window.location.pathname.includes('shared.html')) {
        const user = getUser();
        if (user) {
            const userNameEl = document.getElementById('user-name');
            const userAvatarEl = document.getElementById('user-avatar');
            
            if (userNameEl) userNameEl.textContent = user.name;
            if (userAvatarEl && user.picture) userAvatarEl.src = user.picture;
        }
        
        // Setup logout button
        const logoutBtn = document.getElementById('logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', logout);
        }
        
        // Setup profile dropdown
        const profileBtn = document.getElementById('user-profile-btn');
        const userDropdown = document.getElementById('user-dropdown');
        if (profileBtn && userDropdown) {
            profileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                userDropdown.classList.toggle('hidden');
            });
            
            // Close dropdown when clicking outside
            document.addEventListener('click', () => {
                if (!userDropdown.classList.contains('hidden')) {
                    userDropdown.classList.add('hidden');
                }
            });
            
            userDropdown.addEventListener('click', (e) => {
                e.stopPropagation();
            });
        }
    }
});
