/**
 * JuaKali Link - Frontend Application
 */

// API Base URL
const API_URL = 'http://localhost:5000/api';

// Global state
let currentUser = null;
let authToken = null;

// ============================================================
// AUTHENTICATION
// ============================================================

function toggleAuth() {
    if (currentUser) {
        logout();
    } else {
        showSection('auth');
        showLogin();
    }
}

function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
}

function showRegister() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
}

async function login() {
    const phone = document.getElementById('loginPhone').value;
    const password = document.getElementById('loginPassword').value;
    
    console.log('Logging in with:', { phone, password }); // Debug
    
    if (!phone || !password) {
        showToast('Please enter phone and password', 'error');
        return;
    }
    
    // Clean phone number
    let cleanPhone = phone.replace(/\D/g, '');
    if (cleanPhone.length === 9 && cleanPhone.startsWith('7')) {
        cleanPhone = '254' + cleanPhone;
    } else if (cleanPhone.length === 10 && cleanPhone.startsWith('07')) {
        cleanPhone = '254' + cleanPhone.substring(1);
    }
    
    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                identifier: cleanPhone,  // Backend expects 'identifier'
                password: password 
            })
        });
        
        const data = await response.json();
        console.log('Login response:', data); // Debug
        
        if (response.ok && data.token) {
            authToken = data.token;
            currentUser = data.user;
            localStorage.setItem('token', authToken);
            localStorage.setItem('user', JSON.stringify(currentUser));
            
            showToast('Login successful! Welcome ' + currentUser.full_name, 'success');
            updateUI();
            showSection('home');
            loadDashboard();
        } else {
            showToast(data.error || 'Login failed', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

async function register() {
    const phone = document.getElementById('regPhone').value;
    const name = document.getElementById('regName').value;
    const trade = document.getElementById('regTrade').value;
    const location = document.getElementById('regLocation').value;
    const password = document.getElementById('regPassword').value;
    
    // Debug: Log what we're sending
    console.log('Registering with:', { phone, name, trade, location, password });
    
    if (!phone || !name || !trade || !password) {
        showToast('Please fill all required fields', 'error');
        return;
    }
    
    // Validate phone number format
    let cleanPhone = phone.replace(/\D/g, ''); // Remove non-digits
    if (cleanPhone.length === 9 && cleanPhone.startsWith('7')) {
        cleanPhone = '254' + cleanPhone;
    } else if (cleanPhone.length === 10 && cleanPhone.startsWith('07')) {
        cleanPhone = '254' + cleanPhone.substring(1);
    } else if (cleanPhone.length === 12 && cleanPhone.startsWith('254')) {
        // Already in correct format
    } else {
        showToast('Please enter a valid Kenyan phone number (e.g., 0712345678)', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                phone_number: cleanPhone,  // Changed from 'phone' to 'phone_number'
                full_name: name,           // Changed from 'name' to 'full_name'
                role: trade,
                location: location || 'Kariobangi',
                password: password
            })
        });
        
        const data = await response.json();
        console.log('Response:', data); // Debug log
        
        if (response.ok) {
            showToast('Registration successful! Please login.', 'success');
            showLogin();
            // Clear form
            document.getElementById('regPhone').value = '';
            document.getElementById('regName').value = '';
            document.getElementById('regPassword').value = '';
            document.getElementById('regLocation').value = '';
        } else {
            showToast(data.error || 'Registration failed', 'error');
        }
    } catch (error) {
        console.error('Register error:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

function logout() {
    currentUser = null;
    authToken = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    updateUI();
    showToast('Logged out', 'info');
    showSection('home');
}

// ============================================================
// UI HELPERS
// ============================================================

function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(sectionId).classList.add('active');
}

function updateUI() {
    const authLink = document.getElementById('authLink');
    const navLinks = document.getElementById('navLinks');
    
    if (currentUser) {
        authLink.textContent = `👤 ${currentUser.name} (Logout)`;
        // Show user info in nav or hide login/register sections
    } else {
        authLink.textContent = 'Login';
    }
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function getAuthHeaders() {
    return {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json'
    };
}

// ============================================================
// TOOLS
// ============================================================

async function searchTools() {
    const query = document.getElementById('searchInput').value;
    const radius = document.getElementById('radiusSelect').value;
    
    console.log('Searching for:', query, 'Radius:', radius); // Debug
    
    // Check if query is empty
    if (!query || query.trim() === '') {
        showToast('Please enter a tool name to search', 'error');
        return;
    }
    
    // Show loading state
    const results = document.getElementById('searchResults');
    results.innerHTML = '<div class="spinner"></div><p>Searching...</p>';
    
    try {
        // Build URL with query parameters
        const url = `${API_URL}/tools/search?q=${encodeURIComponent(query.trim())}`;
        console.log('Search URL:', url); // Debug
        
        const response = await fetch(url);
        const data = await response.json();
        
        console.log('Search response:', data); // Debug
        
        if (data.tools) {
            if (data.tools.length === 0) {
                results.innerHTML = `
                    <div class="no-results">
                        <p>No tools found for "<strong>${query}</strong>"</p>
                        <p>Try searching for: welding, grinder, saw, compressor, or jackhammer</p>
                    </div>
                `;
            } else {
                let html = `<h3>Found ${data.tools.length} tool(s) for "${query}"</h3>`;
                data.tools.forEach(tool => {
                    const isAvailable = tool.is_available && (tool.active_borrows === 0 || tool.active_borrows === undefined);
                    html += `
                        <div class="tool-card">
                            <div class="tool-info">
                                <h4>${tool.name}</h4>
                                <p>Category: ${tool.category || 'General'}</p>
                                <p>Owner: ${tool.owner_name || 'Unknown'}</p>
                                <p>📍 ${tool.location || 'Location not specified'}</p>
                                <p class="price">💰 Ksh ${tool.daily_rate}/day</p>
                                <p>Deposit: Ksh ${tool.deposit_amount}</p>
                                <p>⭐ ${tool.owner_rating ? tool.owner_rating.toFixed(1) : 'New'}</p>
                                <span class="status ${isAvailable ? 'status-available' : 'status-unavailable'}">
                                    ${isAvailable ? '✅ Available' : '❌ Not Available'}
                                </span>
                            </div>
                            ${isAvailable ? `
                            <div class="tool-actions">
                                <button onclick="requestTool(${tool.id})" class="btn btn-primary">📥 Request</button>
                            </div>
                            ` : `
                            <div class="tool-actions">
                                <span class="text-muted">Currently unavailable</span>
                            </div>
                            `}
                        </div>
                    `;
                });
                results.innerHTML = html;
            }
        } else {
            results.innerHTML = '<p>Error searching for tools. Please try again.</p>';
            showToast(data.error || 'Search failed', 'error');
        }
    } catch (error) {
        console.error('Search error:', error);
        results.innerHTML = '<p>Network error. Please check your connection.</p>';
        showToast('Network error. Please try again.', 'error');
    }
}

async function requestTool(toolId) {
    const days = prompt('How many days do you need the tool for?', '2');
    if (!days) return;
    
    if (isNaN(days) || parseInt(days) < 1) {
        showToast('Please enter a valid number of days', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/exchanges/request`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ tool_id: toolId, days: parseInt(days) })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            loadMyExchanges();
        } else {
            showToast(data.error || 'Request failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

function showAddTool() {
    document.getElementById('addToolForm').style.display = 'block';
}

function hideAddTool() {
    document.getElementById('addToolForm').style.display = 'none';
}

async function addTool() {
    const name = document.getElementById('toolName').value;
    const description = document.getElementById('toolDescription').value;
    const condition = document.getElementById('toolCondition').value;
    const price = document.getElementById('toolPrice').value;
    const deposit = document.getElementById('toolDeposit').value || 0;
    
    if (!name || !price) {
        showToast('Please enter tool name and price', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/tools`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ name, description, condition, price_per_day: price, deposit_required: deposit })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast(data.message, 'success');
            hideAddTool();
            document.getElementById('toolName').value = '';
            document.getElementById('toolDescription').value = '';
            document.getElementById('toolPrice').value = '';
            loadMyTools();
        } else {
            showToast(data.error || 'Failed to add tool', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function loadMyTools() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_URL}/tools`, {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        const container = document.getElementById('myToolsList');
        
        if (data.success) {
            if (data.tools.length === 0) {
                container.innerHTML = '<p>You haven\'t listed any tools yet. Add your first tool above!</p>';
            } else {
                let html = '';
                data.tools.forEach(tool => {
                    const statusClass = tool.is_available ? 'status-available' : 'status-unavailable';
                    const statusText = tool.is_available ? 'Available' : 'Unavailable';
                    html += `
                        <div class="tool-card">
                            <div class="tool-info">
                                <h4>${tool.name}</h4>
                                <p>${tool.description || ''}</p>
                                <p class="price">💰 Ksh ${tool.price_per_day}/day</p>
                                <p>Deposit: Ksh ${tool.deposit_required || 0}</p>
                                <span class="status ${statusClass}">${statusText}</span>
                            </div>
                            <div class="tool-actions">
                                <button onclick="toggleAvailability(${tool.tool_id}, ${!tool.is_available})" class="btn btn-sm ${tool.is_available ? 'btn-warning' : 'btn-success'}">
                                    ${tool.is_available ? 'Mark Unavailable' : 'Mark Available'}
                                </button>
                                <button onclick="deleteTool(${tool.tool_id})" class="btn btn-sm btn-danger">Delete</button>
                            </div>
                        </div>
                    `;
                });
                container.innerHTML = html;
            }
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function toggleAvailability(toolId, newStatus) {
    try {
        const response = await fetch(`${API_URL}/tools/${toolId}`, {
            method: 'PUT',
            headers: getAuthHeaders(),
            body: JSON.stringify({ is_available: newStatus })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Tool updated', 'success');
            loadMyTools();
        } else {
            showToast(data.error || 'Update failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function deleteTool(toolId) {
    if (!confirm('Are you sure you want to delete this tool?')) return;
    
    try {
        const response = await fetch(`${API_URL}/tools/${toolId}`, {
            method: 'DELETE',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Tool deleted', 'success');
            loadMyTools();
        } else {
            showToast(data.error || 'Delete failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

// ============================================================
// EXCHANGES
// ============================================================

async function loadExchanges(status = 'all') {
    if (!currentUser) return;
    
    try {
        const url = status === 'all' ? 
            `${API_URL}/exchanges` : 
            `${API_URL}/exchanges?status=${status}`;
        
        const response = await fetch(url, { headers: getAuthHeaders() });
        const data = await response.json();
        const container = document.getElementById('exchangesList');
        
        if (data.success) {
            if (data.exchanges.length === 0) {
                container.innerHTML = '<p>No exchanges found.</p>';
            } else {
                let html = '';
                data.exchanges.forEach(ex => {
                    const statusClass = `status-${ex.status}`;
                    html += `
                        <div class="exchange-card">
                            <div class="exchange-header">
                                <div>
                                    <h4>${ex.tool_name}</h4>
                                    <p>${ex.role === 'borrowing' ? 'Borrowing from' : 'Lending to'}: ${ex.role === 'borrowing' ? ex.lender_name : ex.borrower_name}</p>
                                </div>
                                <span class="exchange-status ${statusClass}">${ex.status}</span>
                            </div>
                            ${ex.total_cost ? `<p>Total: Ksh ${ex.total_cost}</p>` : ''}
                            ${ex.notes ? `<p>Note: ${ex.notes}</p>` : ''}
                            <div class="exchange-actions">
                                ${renderExchangeActions(ex)}
                            </div>
                        </div>
                    `;
                });
                container.innerHTML = html;
            }
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

function renderExchangeActions(exchange) {
    let actions = '';
    
    if (exchange.status === 'requested' && exchange.role === 'lending') {
        actions += `
            <button onclick="acceptExchange(${exchange.exchange_id})" class="btn btn-sm btn-success">Accept</button>
            <button onclick="declineExchange(${exchange.exchange_id})" class="btn btn-sm btn-danger">Decline</button>
        `;
    }
    
    if (exchange.status === 'accepted' && exchange.role === 'borrowing') {
        actions += `
            <button onclick="markActive(${exchange.exchange_id})" class="btn btn-sm btn-primary">Mark Active</button>
        `;
    }
    
    if (exchange.status === 'active' && exchange.role === 'borrowing') {
        actions += `
            <button onclick="markReturned(${exchange.exchange_id})" class="btn btn-sm btn-warning">Mark Returned</button>
        `;
    }
    
    if (exchange.status === 'returned' && exchange.role === 'lending') {
        actions += `
            <button onclick="confirmReturn(${exchange.exchange_id})" class="btn btn-sm btn-success">Confirm Return</button>
        `;
    }
    
    if (exchange.status === 'completed') {
        actions += `
            <button onclick="rateExchange(${exchange.exchange_id})" class="btn btn-sm btn-primary">Rate</button>
        `;
    }
    
    return actions;
}

async function acceptExchange(exchangeId) {
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/accept`, {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Request accepted', 'success');
            loadExchanges();
        } else {
            showToast(data.error || 'Action failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function declineExchange(exchangeId) {
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/decline`, {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Request declined', 'info');
            loadExchanges();
        } else {
            showToast(data.error || 'Action failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function markActive(exchangeId) {
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/active`, {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Tool marked as active', 'success');
            loadExchanges();
        } else {
            showToast(data.error || 'Action failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function markReturned(exchangeId) {
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/return`, {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Tool marked as returned', 'success');
            loadExchanges();
        } else {
            showToast(data.error || 'Action failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function confirmReturn(exchangeId) {
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/confirm`, {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Return confirmed! Exchange completed.', 'success');
            loadExchanges();
        } else {
            showToast(data.error || 'Action failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function rateExchange(exchangeId) {
    const rating = prompt('Rate this exchange (1-5 stars):', '5');
    if (!rating) return;
    
    if (isNaN(rating) || parseInt(rating) < 1 || parseInt(rating) > 5) {
        showToast('Please enter a rating between 1 and 5', 'error');
        return;
    }
    
    const review = prompt('Leave a review (optional):', '');
    
    try {
        const response = await fetch(`${API_URL}/exchanges/${exchangeId}/rate`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ rating: parseInt(rating), review_text: review || '' })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Rating submitted!', 'success');
            loadExchanges();
        } else {
            showToast(data.error || 'Rating failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

// ============================================================
// EMERGENCY
// ============================================================

async function createEmergency() {
    const tool = document.getElementById('emergencyTool').value;
    const description = document.getElementById('emergencyDescription').value;
    const radius = document.getElementById('emergencyRadius').value;
    
    if (!tool) {
        showToast('Please enter the tool you need', 'error');
        return;
    }
    
    if (!currentUser) {
        showToast('Please login first', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/emergency`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ tool_needed: tool, description, radius_km: radius })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('Emergency broadcast sent!', 'success');
            document.getElementById('emergencyTool').value = '';
            document.getElementById('emergencyDescription').value = '';
            loadNearbyEmergencies();
        } else {
            showToast(data.error || 'Failed to create emergency', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

async function loadNearbyEmergencies() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_URL}/emergency/nearby`, {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        const container = document.getElementById('nearbyEmergencies');
        
        if (data.success) {
            if (data.emergencies.length === 0) {
                container.innerHTML = '<p>No nearby emergencies.</p>';
            } else {
                let html = '';
                data.emergencies.forEach(em => {
                    html += `
                        <div class="emergency-item">
                            <div class="emergency-tool">🚨 ${em.tool_needed}</div>
                            <p>${em.description || 'No description provided'}</p>
                            <p>👤 ${em.name} (${em.trade})</p>
                            <p>📍 ${em.distance_km} km away</p>
                            <p class="timestamp">${new Date(em.created_at).toLocaleString()}</p>
                        </div>
                    `;
                });
                container.innerHTML = html;
            }
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

// ============================================================
// DASHBOARD
// ============================================================

async function loadDashboard() {
    if (currentUser) {
        document.getElementById('search').classList.add('active');
        loadMyTools();
        loadMyExchanges();
        loadNearbyEmergencies();
    }
}

function loadMyExchanges() {
    loadExchanges('all');
}

// ============================================================
// INITIALIZATION
// ============================================================

// Check for saved session
function init() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
        authToken = token;
        currentUser = JSON.parse(user);
        updateUI();
        showSection('home');
        loadDashboard();
    }
}

// Add this after the init() function
document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault(); // Prevent form submission
                searchTools();
            }
        });
    }
});

// Run on page load
document.addEventListener('DOMContentLoaded', init);