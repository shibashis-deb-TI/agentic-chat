/**
 * Session management for NRG enrollment
 */

const SESSION_STORAGE_KEY = 'nrg_session_id';
const SESSION_EXPIRY_KEY = 'nrg_session_expiry';
const API_BASE_URL = window.location.origin;

/**
 * Get or create a session
 */
async function getOrCreateSession() {
    const sessionId = localStorage.getItem(SESSION_STORAGE_KEY);
    const expiry = localStorage.getItem(SESSION_EXPIRY_KEY);

    // Check if existing session is valid
    if (sessionId && expiry) {
        const expiryDate = new Date(expiry);
        const now = new Date();

        if (now < expiryDate) {
            console.log('Using existing session:', sessionId);
            return sessionId;
        } else {
            console.log('Session expired, creating new session');
            localStorage.removeItem(SESSION_STORAGE_KEY);
            localStorage.removeItem(SESSION_EXPIRY_KEY);
        }
    }

    // Create new session
    return await createNewSession();
}

/**
 * Create a new enrollment session
 */
async function createNewSession() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/sessions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        const sessionId = data.session_id;

        // Store session ID and expiry
        localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
        localStorage.setItem(SESSION_EXPIRY_KEY, data.expires_at);

        console.log('New session created:', sessionId);
        return sessionId;

    } catch (error) {
        console.error('Error creating session:', error);
        throw error;
    }
}

/**
 * Clear current session
 */
function clearSession() {
    localStorage.removeItem(SESSION_STORAGE_KEY);
    localStorage.removeItem(SESSION_EXPIRY_KEY);
}

/**
 * Get session details
 */
async function getSessionDetails(sessionId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/sessions/${sessionId}`);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        return data;

    } catch (error) {
        console.error('Error getting session:', error);
        return null;
    }
}
