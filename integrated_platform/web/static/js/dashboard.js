(function() {

const { apiRequest, showNotification, formatTimestamp, formatHash } = window.BlockchainPlatform;

// Load dashboard data
async function loadDashboard() {
    try {
        // Load blockchain stats
        const blockchain = await apiRequest('/api/blockchain');
        
        // Update stats
        document.getElementById('total-blocks').textContent = blockchain.total_blocks || 0;
        document.getElementById('total-transactions').textContent = blockchain.total_transactions || 0;
        document.getElementById('total-files').textContent = blockchain.file_count || 0;
        document.getElementById('total-bookings').textContent = blockchain.booking_count || 0;

        // Update blockchain status
        document.getElementById('chain-valid').textContent = blockchain.is_valid ? '✓ Valid' : '✗ Invalid';
        document.getElementById('chain-valid').style.color = blockchain.is_valid ? 'var(--success)' : 'var(--danger)';
        document.getElementById('pending-tx').textContent = blockchain.pending_transactions || 0;
        document.getElementById('last-hash').textContent = formatHash(blockchain.last_block_hash, 20);

        // Load recent activity
        loadRecentActivity(blockchain.recent_transactions || []);
    } catch (error) {
        console.error('Failed to load dashboard:', error);
        showNotification('Failed to load dashboard data', 'error');
    }
}

// Load recent activity
function loadRecentActivity(transactions) {
    const container = document.getElementById('recent-activity');
    
    if (!transactions || transactions.length === 0) {
        container.innerHTML = '<p class="loading">No recent activity</p>';
        return;
    }

    container.innerHTML = transactions.slice(0, 10).map(tx => `
        <div class="activity-item">
            <div class="item-header">
                <strong>${getTransactionIcon(tx.type)} ${getTransactionLabel(tx.type)}</strong>
                <span class="time">${formatTimestamp(tx.timestamp)}</span>
            </div>
            <div class="item-details">
                ${getTransactionDetails(tx)}
            </div>
        </div>
    `).join('');
}

// Get transaction icon
function getTransactionIcon(type) {
    const icons = {
        'file': '<i class="fas fa-file"></i>',
        'file_access': '<i class="fas fa-key"></i>',
        'booking': '<i class="fas fa-calendar"></i>',
        'booking_confirm': '<i class="fas fa-check"></i>',
        'booking_cancel': '<i class="fas fa-times"></i>',
        'transport': '<i class="fas fa-car"></i>',
        'transport_assign': '<i class="fas fa-user-tie"></i>',
        'transport_complete': '<i class="fas fa-flag-checkered"></i>'
    };
    return icons[type] || '<i class="fas fa-circle"></i>';
}

// Get transaction label
function getTransactionLabel(type) {
    const labels = {
        'file': 'File Upload',
        'file_access': 'Access Granted',
        'booking': 'Booking Created',
        'booking_confirm': 'Booking Confirmed',
        'booking_cancel': 'Booking Cancelled',
        'transport': 'Transport Request',
        'transport_assign': 'Driver Assigned',
        'transport_complete': 'Transport Completed'
    };
    return labels[type] || 'Transaction';
}

// Get transaction details
function getTransactionDetails(tx) {
    const payload = tx.payload || {};
    
    switch (tx.type) {
        case 'file':
            return `File: ${payload.file_name || 'Unknown'} | Owner: ${payload.owner || 'Unknown'}`;
        case 'file_access':
            return `Access granted to: ${payload.granted_to || 'Unknown'}`;
        case 'booking':
            return `Service: ${payload.service || 'Unknown'} | User: ${payload.user || 'Unknown'}`;
        case 'booking_confirm':
            return `Booking ${payload.booking_id || 'Unknown'} confirmed`;
        case 'booking_cancel':
            return `Booking ${payload.booking_id || 'Unknown'} cancelled`;
        case 'transport':
            return `${payload.origin || 'Unknown'} → ${payload.destination || 'Unknown'}`;
        case 'transport_assign':
            return `Driver: ${payload.driver || 'Unknown'}`;
        case 'transport_complete':
            return `Request ${payload.request_id || 'Unknown'} completed`;
        default:
            return `Transaction ID: ${formatHash(tx.tx_id || 'Unknown')}`;
    }
}

// Initialize dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    
    // Refresh every 10 seconds
    setInterval(loadDashboard, 10000);
});

})();