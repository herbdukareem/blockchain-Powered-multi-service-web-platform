(function() {

const { apiRequest, showNotification, formatTimestamp, openModal, closeModal } = window.BlockchainPlatform;

let currentFilter = 'all';

// Load transport requests
async function loadTransport() {
    try {
        const data = await apiRequest('/api/transport');
        displayTransport(data.requests || []);
    } catch (error) {
        console.error('Failed to load transport:', error);
        document.getElementById('transport-list').innerHTML = '<p class="loading">Failed to load transport requests</p>';
    }
}

// Display transport requests
function displayTransport(requests) {
    const container = document.getElementById('transport-list');
    
    // Filter requests
    const filtered = currentFilter === 'all' 
        ? requests 
        : requests.filter(r => r.status === currentFilter);
    
    if (filtered.length === 0) {
        container.innerHTML = '<p class="loading">No transport requests found</p>';
        return;
    }

    container.innerHTML = filtered.map(request => `
        <div class="transport-item">
            <div class="item-header">
                <span class="item-title">
                    <i class="fas fa-route"></i> ${request.origin || 'Unknown'} → ${request.destination || 'Unknown'}
                </span>
                <span class="item-status status-${request.status}">
                    ${request.status ? request.status.toUpperCase() : 'UNKNOWN'}
                </span>
            </div>
            <div class="item-details">
                <strong>Request ID:</strong> ${request.request_id}<br>
                <strong>User:</strong> ${request.user || 'Unknown'}<br>
                ${request.driver ? `<strong>Driver:</strong> ${request.driver}<br>` : ''}
                ${request.provider ? `<strong>Provider:</strong> ${request.provider}<br>` : ''}
                ${request.route ? `<strong>Route:</strong> ${request.route}<br>` : ''}
                ${request.timestamp ? `<strong>Created:</strong> ${formatTimestamp(request.timestamp)}` : ''}
            </div>
            <div class="item-actions">
                ${request.status === 'pending' ? `
                    <button class="btn btn-sm btn-success" onclick="assignDriver('${request.request_id}')">
                        <i class="fas fa-user-tie"></i> Assign Driver
                    </button>
                ` : ''}
                ${request.status === 'assigned' ? `
                    <button class="btn btn-sm btn-info" onclick="completeTransport('${request.request_id}')">
                        <i class="fas fa-flag-checkered"></i> Complete
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

// Setup transport form
function setupTransportForm() {
    const transportForm = document.getElementById('transport-form');
    if (!transportForm) return;

    transportForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const origin = document.getElementById('origin-input').value;
        const destination = document.getElementById('destination-input').value;
        const user = document.getElementById('transport-user-input').value;

        try {
            const data = await apiRequest('/transport/requests', {
                method: 'POST',
                body: JSON.stringify({
                    origin,
                    destination,
                    user
                })
            });

            showNotification('Transport request created successfully!', 'success');
            document.getElementById('transport-result').innerHTML = `
                <div class="result-box success">
                    <strong>Success!</strong><br>
                    Request ID: <strong>${data.request_id}</strong>
                </div>
            `;
            document.getElementById('transport-result').style.display = 'block';

            // Reset form
            e.target.reset();

            // Reload transport list
            loadTransport();
        } catch (error) {
            console.error('Transport error:', error);
            showNotification(error.message, 'error');
            document.getElementById('transport-result').innerHTML = `
                <div class="result-box error">
                    <strong>Error:</strong> ${error.message}
                </div>
            `;
            document.getElementById('transport-result').style.display = 'block';
        }
    });
}

// Assign driver
function assignDriver(requestId) {
    document.getElementById('assign-request-id').value = requestId;
    openModal('assign-modal');
}

// Setup assign form
function setupAssignForm() {
    const assignForm = document.getElementById('assign-form');
    if (!assignForm) return;

    assignForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const requestId = document.getElementById('assign-request-id').value;
        const driver = document.getElementById('driver-input').value;
        const provider = document.getElementById('assign-provider-input').value;

        try {
            await apiRequest(`/transport/${requestId}/assign`, {
                method: 'POST',
                body: JSON.stringify({ driver, provider })
            });

            showNotification('Driver assigned successfully!', 'success');
            closeModal('assign-modal');
            e.target.reset();
            loadTransport();
        } catch (error) {
            console.error('Assign error:', error);
            showNotification(error.message, 'error');
        }
    });
}

// Complete transport
function completeTransport(requestId) {
    document.getElementById('complete-request-id').value = requestId;
    openModal('complete-modal');
}

// Setup complete form
function setupCompleteForm() {
    const completeForm = document.getElementById('complete-form');
    if (!completeForm) return;

    completeForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const requestId = document.getElementById('complete-request-id').value;
        const provider = document.getElementById('complete-provider-input').value;

        try {
            await apiRequest(`/transport/${requestId}/complete`, {
                method: 'POST',
                body: JSON.stringify({ provider })
            });

            showNotification('Transport completed successfully!', 'success');
            closeModal('complete-modal');
            e.target.reset();
            loadTransport();
        } catch (error) {
            console.error('Complete error:', error);
            showNotification(error.message, 'error');
        }
    });
}

// Setup filter tabs
function setupFilterTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentFilter = btn.dataset.filter;
            loadTransport();
        });
    });
}

// Make functions global
window.assignDriver = assignDriver;
window.completeTransport = completeTransport;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadTransport();
    setupTransportForm();
    setupAssignForm();
    setupCompleteForm();
    setupFilterTabs();
});

})();


