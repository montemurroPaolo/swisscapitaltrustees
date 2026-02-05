/**
 * Swiss Capital Guard & Trustees
 * AI Chat Widget
 */
document.addEventListener('DOMContentLoaded', function() {
    // Session management
    const SESSION_KEY = 'scgt_chat_session';
    let sessionId = localStorage.getItem(SESSION_KEY);
    
    // Create chat widget
    const chatWidget = document.createElement('div');
    chatWidget.className = 'chat-widget';
    chatWidget.innerHTML = `
        <div class="chat-toggle" id="chat-toggle">
            <i class="fas fa-comment-alt"></i>
        </div>
        <div class="chat-window" id="chat-window">
            <div class="chat-header">
                <div class="chat-title">
                    <img src="/static/images/logo.png" alt="Logo" style="height: 24px; background: white; padding: 2px; border-radius: 2px;">
                    <span>Assistant</span>
                </div>
                <div class="chat-close" id="chat-close">
                    <i class="fas fa-times"></i>
                </div>
            </div>
            <div class="chat-messages" id="chat-messages">
                <div class="message bot">
                    Hello! I am the Swiss Capital Guard & Trustees AI assistant. How can I help you today?
                </div>
            </div>
            <div class="chat-input-area">
                <input type="text" class="chat-input" id="chat-input" placeholder="Type your message..." autocomplete="off">
                <button class="chat-send" id="chat-send">
                    <i class="fas fa-paper-plane"></i>
                </button>
            </div>
        </div>
    `;
    document.body.appendChild(chatWidget);
    
    const toggle = document.getElementById('chat-toggle');
    const chatWindow = document.getElementById('chat-window');
    const close = document.getElementById('chat-close');
    const input = document.getElementById('chat-input');
    const send = document.getElementById('chat-send');
    const messages = document.getElementById('chat-messages');
    
    // Open chat function (exported globally)
    window.openChat = function() {
        chatWindow.classList.add('active');
        input.focus();
    };
    
    // Toggle chat
    toggle.addEventListener('click', () => {
        chatWindow.classList.add('active');
        input.focus();
        loadHistory();
    });
    
    close.addEventListener('click', () => chatWindow.classList.remove('active'));
    
    // Load history on open
    let historyLoaded = false;
    function loadHistory() {
        if (historyLoaded || !sessionId) return;
        
        fetch(`/api/chat/history/?session_id=${sessionId}`)
            .then(res => res.json())
            .then(data => {
                if (data.messages && data.messages.length > 0) {
                    // Clear default greeting
                    messages.innerHTML = '';
                    data.messages.forEach(msg => {
                        addMessage(msg.content, msg.role, false);
                    });
                }
                historyLoaded = true;
            })
            .catch(err => console.error('Error loading history:', err));
    }
    
    // Send message
    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;
        
        addMessage(text, 'user');
        input.value = '';
        
        const typingId = showTyping();
        messages.scrollTop = messages.scrollHeight;
        
        fetch('/api/chat/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ 
                message: text,
                session_id: sessionId
            })
        })
        .then(response => response.json())
        .then(data => {
            removeTyping(typingId);
            if (data.session_id) {
                sessionId = data.session_id;
                localStorage.setItem(SESSION_KEY, sessionId);
            }
            if (data.reply) {
                addMessage(data.reply, 'bot');
            } else if (data.error) {
                addMessage("I apologize, but I encountered an error. Please try again later or contact us at info@swiss-trustees.com.", 'bot');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            removeTyping(typingId);
            addMessage("I apologize, but I am unable to connect right now. Please contact us at info@swiss-trustees.com.", 'bot');
        });
    }
    
    send.addEventListener('click', sendMessage);
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
    
    function addMessage(text, sender, animate = true) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}`;
        if (animate) msgDiv.style.animation = 'fadeIn 0.3s ease';
        msgDiv.textContent = text;
        messages.appendChild(msgDiv);
        messages.scrollTop = messages.scrollHeight;
    }
    
    function showTyping() {
        const id = 'typing-' + Date.now();
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.id = id;
        typingDiv.innerHTML = `
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        `;
        messages.appendChild(typingDiv);
        messages.scrollTop = messages.scrollHeight;
        return id;
    }
    
    function removeTyping(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }
    
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Handle "Talk to Us" buttons
    document.querySelectorAll('a[href*="contact"], .header-cta, a.btn-primary').forEach(btn => {
        const href = btn.getAttribute('href');
        const text = btn.textContent.trim().toLowerCase();
        
        if (text.includes('talk to us') || text === 'talk to us') {
            btn.addEventListener('click', function(e) {
                e.preventDefault();
                window.openChat();
            });
        }
    });
});
