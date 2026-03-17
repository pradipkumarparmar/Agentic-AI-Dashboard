document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const promptInput = document.getElementById('prompt-input');
    const sendButton = document.getElementById('send-button');
    const messagesArea = document.getElementById('messages-area');
    const welcomeScreen = document.getElementById('welcome-screen');
    
    // UI Elements for Mobile/Sidebar
    const menuToggle = document.getElementById('menu-toggle');
    const sidebar = document.getElementById('sidebar');
    const sidebarOverlay = document.getElementById('sidebar-overlay');
    const closeMenu = document.getElementById('close-menu');
    const newChatBtns = [document.getElementById('new-chat-desktop'), document.getElementById('new-chat-mobile')];

    // --- Sidebar Logic ---
    const toggleSidebar = () => {
        sidebar.classList.toggle('open');
        sidebarOverlay.classList.toggle('active');
    };

    menuToggle.addEventListener('click', toggleSidebar);
    closeMenu.addEventListener('click', toggleSidebar);
    sidebarOverlay.addEventListener('click', toggleSidebar);

    // --- Input Logic ---
    promptInput.addEventListener('input', () => {
        sendButton.disabled = !promptInput.value.trim();
    });

    // --- New Chat / Reset UI ---
    const startNewChat = () => {
        messagesArea.innerHTML = '';
        messagesArea.style.display = 'none';
        welcomeScreen.style.display = 'flex';
        promptInput.value = '';
        sendButton.disabled = true;
        if (sidebar.classList.contains('open')) toggleSidebar();
    };

    newChatBtns.forEach(btn => btn?.addEventListener('click', startNewChat));

    // --- Message Rendering Logic ---
    const createMessageElement = (role) => {
        const div = document.createElement('div');
        div.className = `message ${role}`;
        
        const avatar = document.createElement('div');
        avatar.className = 'avatar';
        avatar.innerHTML = role === 'user' ? '<i class="ph ph-user"></i>' : '<i class="ph-fill ph-bot"></i>';
        
        const contentBox = document.createElement('div');
        contentBox.className = 'content-box';
        
        div.appendChild(avatar);
        div.appendChild(contentBox);
        
        return { messageDiv: div, contentBox };
    };

    const addLoadingMessage = () => {
        const { messageDiv, contentBox } = createMessageElement('agent');
        messageDiv.id = 'active-loading';
        contentBox.innerHTML = `
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        `;
        messagesArea.appendChild(messageDiv);
        scrollToBottom();
    };

    const appendMessage = (role, text, thoughts = []) => {
        // Hide welcome screen on first message
        if (welcomeScreen.style.display !== 'none') {
            welcomeScreen.style.display = 'none';
            messagesArea.style.display = 'flex';
        }

        const { messageDiv, contentBox } = createMessageElement(role);
        
        // Handle Agent Thoughts
        if (role === 'agent' && thoughts.length > 0) {
            const thoughtsDiv = document.createElement('div');
            thoughtsDiv.className = 'thoughts-wrapper';
            thoughtsDiv.innerHTML = `
                <div class="thought-header"><i class="ph-fill ph-brain"></i> Thinking Process</div>
                <div class="thought-text">${thoughts.join('\n')}</div>
            `;
            contentBox.appendChild(thoughtsDiv);
        }

        // Render Text / Markdown
        const textDiv = document.createElement('div');
        textDiv.className = 'text-content';
        textDiv.innerHTML = role === 'agent' ? marked.parse(text) : text;
        contentBox.appendChild(textDiv);

        messagesArea.appendChild(messageDiv);
        scrollToBottom();
    };

    const scrollToBottom = () => {
        messagesArea.scrollTop = messagesArea.scrollHeight;
    };

    // --- Submit Logic ---
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const prompt = promptInput.value.trim();
        if (!prompt) return;

        // UI Prep
        appendMessage('user', prompt);
        promptInput.value = '';
        promptInput.disabled = true;
        sendButton.disabled = true;
        addLoadingMessage();

        try {
            const response = await fetch('http://127.0.0.1:8000/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt })
            });

            if (!response.ok) throw new Error('Backend server error or timeout');

            const data = await response.json();
            
            // Remove Loading
            document.getElementById('active-loading')?.remove();
            
            // Add Agent Response
            appendMessage('agent', data.result, data.thoughts);

        } catch (err) {
            document.getElementById('active-loading')?.remove();
            appendMessage('agent', `**Error:** ${err.message}. Please ensure the Python backend is running at http://127.0.0.1:8000`);
        } finally {
            promptInput.disabled = false;
            promptInput.focus();
        }
    });

    // Handle suggestion cards
    window.setPrompt = (val) => {
        promptInput.value = val;
        sendButton.disabled = false;
        promptInput.focus();
    };
});
