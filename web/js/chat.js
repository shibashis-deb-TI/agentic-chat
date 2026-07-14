/**
 * Chat interface and WebSocket communication
 */

let ws = null;
let currentSessionId = null;
let isTyping = false;

// DOM elements
const messagesContainer = document.getElementById('messages');
const messageInput = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const sessionIdElement = document.getElementById('session-id');
const currentStepElement = document.getElementById('current-step');

/**
 * Initialize chat on page load
 */
window.addEventListener('DOMContentLoaded', async () => {
    try {
        // Get or create session
        currentSessionId = await getOrCreateSession();
        sessionIdElement.textContent = currentSessionId.substring(0, 8) + '...';

        // Load existing conversation history
        await loadConversationHistory(currentSessionId);

        // Connect to WebSocket
        connectWebSocket(currentSessionId);

        // Set up event listeners
        sendBtn.addEventListener('click', sendMessage);
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

    } catch (error) {
        console.error('Initialization error:', error);
        displayErrorMessage('Failed to initialize chat. Please refresh the page.');
    }
});

/**
 * Connect to WebSocket
 */
function connectWebSocket(sessionId) {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/${sessionId}`;

    console.log('Connecting to WebSocket:', wsUrl);

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        console.log('WebSocket connected');
        enableInput();
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            handleWebSocketMessage(data);
        } catch (error) {
            console.error('Error parsing WebSocket message:', error);
        }
    };

    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        displayErrorMessage('Connection error. Please refresh the page.');
    };

    ws.onclose = () => {
        console.log('WebSocket disconnected');
        disableInput();
        setTimeout(() => {
            displayErrorMessage('Connection lost. Please refresh the page to reconnect.');
        }, 1000);
    };
}

/**
 * Handle incoming WebSocket messages
 */
function handleWebSocketMessage(data) {
    switch (data.type) {
        case 'message':
            removeTypingIndicator();
            displayMessage(data.content, 'assistant');
            if (data.current_step) {
                updateCurrentStep(data.current_step);
            }
            break;

        case 'status':
            if (data.content === 'typing') {
                showTypingIndicator();
            }
            break;

        case 'error':
            removeTypingIndicator();
            displayErrorMessage(data.content);
            break;

        default:
            console.log('Unknown message type:', data.type);
    }
}

/**
 * Send a message
 */
function sendMessage() {
    const message = messageInput.value.trim();

    if (!message || !ws || ws.readyState !== WebSocket.OPEN) {
        return;
    }

    // Display user message
    displayMessage(message, 'user');

    // Send to WebSocket
    ws.send(JSON.stringify({
        content: message
    }));

    // Clear input
    messageInput.value = '';
    messageInput.focus();

    // Show typing indicator
    showTypingIndicator();
}

/**
 * Display a message in the chat
 */
function displayMessage(content, role) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';
    bubbleDiv.textContent = content;

    const timeDiv = document.createElement('div');
    timeDiv.className = 'message-time';
    timeDiv.textContent = new Date().toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });

    bubbleDiv.appendChild(timeDiv);
    messageDiv.appendChild(bubbleDiv);
    messagesContainer.appendChild(messageDiv);

    // Scroll to bottom
    scrollToBottom();
}

/**
 * Display an error message
 */
function displayErrorMessage(content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message error';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';
    bubbleDiv.textContent = content;

    messageDiv.appendChild(bubbleDiv);
    messagesContainer.appendChild(messageDiv);

    scrollToBottom();
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    if (isTyping) return;

    isTyping = true;

    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant';
    typingDiv.id = 'typing-indicator';

    const indicatorDiv = document.createElement('div');
    indicatorDiv.className = 'typing-indicator';
    indicatorDiv.innerHTML = '<span></span><span></span><span></span>';

    typingDiv.appendChild(indicatorDiv);
    messagesContainer.appendChild(typingDiv);

    scrollToBottom();
}

/**
 * Remove typing indicator
 */
function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) {
        indicator.remove();
    }
    isTyping = false;
}

/**
 * Update current step display
 */
function updateCurrentStep(step) {
    currentStepElement.textContent = step;
}

/**
 * Scroll to bottom of messages
 */
function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

/**
 * Enable input controls
 */
function enableInput() {
    messageInput.disabled = false;
    sendBtn.disabled = false;
}

/**
 * Disable input controls
 */
function disableInput() {
    messageInput.disabled = true;
    sendBtn.disabled = true;
}

/**
 * Load conversation history (if resuming session)
 */
async function loadConversationHistory(sessionId) {
    try {
        const sessionData = await getSessionDetails(sessionId);

        if (sessionData && sessionData.success) {
            const history = sessionData.session_data.conversation_history || [];

            // Display existing messages
            history.forEach(msg => {
                displayMessage(msg.content, msg.role);
            });

            // Update current step
            const state = sessionData.session_data.state;
            if (state && state.current_step) {
                updateCurrentStep(state.current_step);
            }
        }
    } catch (error) {
        console.error('Error loading conversation history:', error);
    }
}
