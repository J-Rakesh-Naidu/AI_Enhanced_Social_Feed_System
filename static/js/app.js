// AI Enhanced Social Feed - Client-side JavaScript

// Global variables
let currentUserId = null;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Get current user ID from session (this would be set by the server)
    // For now, we'll assume it's available in the template
});

// Utility functions
function showAlert(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) {
        console[type === 'error' ? 'error' : 'log'](message);
        return;
    }
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const close = document.createElement('span');
    close.className = 'toast-close';
    close.innerHTML = '×';
    close.onclick = () => container.removeChild(toast);
    const text = document.createElement('div');
    text.textContent = message;
    toast.appendChild(close);
    toast.appendChild(text);
    container.appendChild(toast);
    setTimeout(() => {
        if (toast.parentNode === container) {
            container.removeChild(toast);
        }
    }, 4000);
}

function languageOptionsHtml(selected = 'es') {
    const options = [
        { code: 'es', label: 'Spanish' },
        { code: 'fr', label: 'French' },
        { code: 'de', label: 'German' },
        { code: 'hi', label: 'Hindi' },
        { code: 'zh', label: 'Chinese' },
        { code: 'ja', label: 'Japanese' },
        { code: 'ar', label: 'Arabic' }
    ];
    return options.map(o => `<option value="${o.code}" ${o.code === selected ? 'selected' : ''}>${o.label}</option>`).join('');
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
}

// Enhanced post creation with validation
function createPost() {
    const content = document.getElementById('post-content').value.trim();
    const warningDiv = document.getElementById('post-warning');

    if (!content) {
        warningDiv.innerHTML = 'Please enter some content for your post';
        warningDiv.style.display = 'block';
        return;
    }

    if (content.length > 500) {
        warningDiv.innerHTML = 'Post content is too long (max 500 characters)';
        warningDiv.style.display = 'block';
        return;
    }

    // Clear warning if valid
    warningDiv.style.display = 'none';

    // Show loading state
    const button = document.querySelector('.post-form button');
    const originalText = button.textContent;
    button.textContent = 'Posting...';
    button.disabled = true;

    fetch('/api/posts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error);
        }
        document.getElementById('post-content').value = '';
        warningDiv.style.display = 'none';
        loadFeed();
        showAlert('Post created successfully!', 'success');
    })
    .catch(error => {
        showAlert('Error creating post: ' + error.message, 'error');
    })
    .finally(() => {
        button.textContent = originalText;
        button.disabled = false;
    });
}

// Enhanced follow functionality
function followUser() {
    const username = document.getElementById('follow-username').value.trim();
    if (!username) {
        showAlert('Please enter a username to follow', 'error');
        return;
    }

    fetch(`/api/users/search?username=${encodeURIComponent(username)}`)
    .then(response => {
        if (!response.ok) {
            throw new Error('User not found');
        }
        return response.json();
    })
    .then(userData => {
        return fetch('/api/follows', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ followed_id: userData.id })
        });
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error);
        }
        document.getElementById('follow-username').value = '';
        showAlert('Successfully followed user!', 'success');
    })
    .catch(error => {
        showAlert('Error following user: ' + error.message, 'error');
    });
}

// Load feed with error handling
function loadFeed() {
    const feedElement = document.getElementById('feed');
    feedElement.innerHTML = '<div style="text-align: center; padding: 2rem;">Loading...</div>';

    fetch(`/api/feeds/${currentUserId}?limit=${currentLimit}`)
    .then(response => {
        if (!response.ok) {
            throw new Error('Failed to load feed');
        }
        return response.json();
    })
    .then(posts => {
        feedElement.innerHTML = '';
        if (posts.length === 0) {
            feedElement.innerHTML = '<div style="text-align: center; padding: 2rem; color: #666;">No posts yet. Create your first post!</div>';
            return;
        }

        posts.forEach(post => {
            const postElement = createPostElement(post);
            feedElement.appendChild(postElement);
        });

        document.getElementById('load-more').style.display = posts.length >= currentLimit ? 'block' : 'none';
    })
    .catch(error => {
        feedElement.innerHTML = '<div style="text-align: center; padding: 2rem; color: #ed4956;">Error loading feed. Please try again.</div>';
        console.error('Feed loading error:', error);
    });
}

// Create post element with enhanced features
function createPostElement(post) {
    const div = document.createElement('div');
    div.className = 'post';
    div.innerHTML = `
        <div class="post-header">
            <strong>${escapeHtml(post.username)}</strong>
            <span>${formatDate(post.created_at)}</span>
        </div>
        <div class="post-content">${escapeHtml(post.content)}</div>
        <div class="post-actions">
            <select id="lang-${post.id}" aria-label="Select language">
                ${languageOptionsHtml('es')}
            </select>
            <button onclick="translatePost(${post.id})" title="Translate post">🌐 Translate</button>
            <button onclick="generateHashtags(${post.id})" title="Generate hashtags"># Hashtags</button>
            <button onclick="sharePost(${post.id})" title="Share post">📤 Share</button>
        </div>
        <div class="ai-results" id="ai-${post.id}"></div>
    `;
    return div;
}

// HTML escaping utility
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// AI Features with loading states
async function translatePost(postId) {
    const aiDiv = document.getElementById(`ai-${postId}`);
    aiDiv.innerHTML = '<div style="padding: 1rem; color: #666;">Translating...</div>';

    try {
        const select = document.getElementById(`lang-${postId}`);
        const lang = select ? select.value : 'es';

        const response = await fetch(`/api/translate/${postId}?lang=${lang}`);
        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        aiDiv.innerHTML = `<div class="translation">${escapeHtml(data.translated)}</div>`;
    } catch (error) {
        aiDiv.innerHTML = `<div style="padding: 1rem; color: #ed4956;">Translation failed: ${error.message}</div>`;
    }
}

async function generateHashtags(postId) {
    const aiDiv = document.getElementById(`ai-${postId}`);
    aiDiv.innerHTML = '<div style="padding: 1rem; color: #666;">Generating hashtags...</div>';

    try {
        const response = await fetch(`/api/hashtags/${postId}`);
        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        const hashtags = data.hashtags.map(tag => `<span class="hashtag">${escapeHtml(tag)}</span>`).join('');
        aiDiv.innerHTML = `<div class="hashtags">${hashtags}</div>`;
    } catch (error) {
        aiDiv.innerHTML = `<div style="padding: 1rem; color: #ed4956;">Hashtag generation failed: ${error.message}</div>`;
    }
}

    

async function sharePost(postId) {
    try {
        const response = await fetch('/api/shares', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ post_id: postId })
        });

        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        showAlert('Post shared successfully!', 'success');
        loadFeed();
    } catch (error) {
        showAlert('Error sharing post: ' + error.message, 'error');
    }
}

// Load more posts
function loadMorePosts() {
    currentLimit += 10;
    loadFeed();
}

// Set current user ID (this would be passed from the server)
function setCurrentUserId(userId) {
    currentUserId = userId;
}
