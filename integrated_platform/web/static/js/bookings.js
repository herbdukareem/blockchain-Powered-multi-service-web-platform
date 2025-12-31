(function() {
const { apiRequest, showNotification, formatTimestamp, openModal, closeModal } = window.BlockchainPlatform;

let currentFilter = 'all';

// Load bookings list
async function loadBookings() {
    try {
        const data = await apiRequest('/api/bookings');
        displayBookings(data.bookings || []);
    } catch (error) {
        console.error('Failed to load bookings:', error);
        document.getElementById('bookings-list').innerHTML = '<p class="loading">Failed to load bookings</p>';
    }
}

// Display bookings
function displayBookings(bookings) {
    const container = document.getElementById('bookings-list');
    
    // Filter bookings
    const filtered = currentFilter === 'all' 
        ? bookings 
        : bookings.filter(b => b.status === currentFilter);
    
    if (filtered.length === 0) {
        container.innerHTML = '<p class="loading">No bookings found</p>';
        return;
    }

    container.innerHTML = filtered.map(booking => `
        <div class="booking-item">
            <div class="item-header">
                <span class="item-title">
                    <i class="fas fa-calendar"></i> ${booking.service || 'Unknown Service'}
                </span>
                <span class="item-status status-${booking.status}">
                    ${booking.status ? booking.status.toUpperCase() : 'UNKNOWN'}
                </span>
            </div>
            <div class="item-details">
                <strong>Booking ID:</strong> ${booking.booking_id}<br>
                <strong>User:</strong> ${booking.user || 'Unknown'}<br>
                <strong>Time Slot:</strong> ${booking.time_slot || 'Not specified'}<br>
                ${booking.provider ? `<strong>Provider:</strong> ${booking.provider}<br>` : ''}
                ${booking.timestamp ? `<strong>Created:</strong> ${formatTimestamp(booking.timestamp)}` : ''}
            </div>
            <div class="item-actions">
                ${booking.status === 'pending' ? `
                    <button class="btn btn-sm btn-success" onclick="confirmBooking('${booking.booking_id}')">
                        <i class="fas fa-check"></i> Confirm
                    </button>
                ` : ''}
                ${booking.status !== 'cancelled' ? `
                    <button class="btn btn-sm btn-danger" onclick="cancelBooking('${booking.booking_id}')">
                        <i class="fas fa-times"></i> Cancel
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

// Setup booking form
function setupBookingForm() {
    const bookingForm = document.getElementById('booking-form');
    if (!bookingForm) return;

    bookingForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const service = document.getElementById('service-input').value;
        const user = document.getElementById('user-input').value;
        const timeSlot = document.getElementById('timeslot-input').value;

        try {
            const data = await apiRequest('/bookings', {
                method: 'POST',
                body: JSON.stringify({
                    service,
                    user,
                    time_slot: timeSlot
                })
            });

            showNotification('Booking created successfully!', 'success');
            document.getElementById('booking-result').innerHTML = `
                <div class="result-box success">
                    <strong>Success!</strong><br>
                    Booking ID: <strong>${data.booking_id}</strong>
                </div>
            `;
            document.getElementById('booking-result').style.display = 'block';

            // Reset form
            e.target.reset();

            // Reload bookings
            loadBookings();
        } catch (error) {
            console.error('Booking error:', error);
            showNotification(error.message, 'error');
            document.getElementById('booking-result').innerHTML = `
                <div class="result-box error">
                    <strong>Error:</strong> ${error.message}
                </div>
            `;
            document.getElementById('booking-result').style.display = 'block';
        }
    });
}

// Confirm booking
function confirmBooking(bookingId) {
    document.getElementById('action-booking-id').value = bookingId;
    document.getElementById('action-type').value = 'confirm';
    document.getElementById('action-title').innerHTML = '<i class="fas fa-check"></i> Confirm Booking';
    document.getElementById('provider-group').style.display = 'block';
    document.getElementById('user-group').style.display = 'none';
    document.getElementById('action-submit').className = 'btn btn-success btn-block';
    document.getElementById('action-submit').innerHTML = '<i class="fas fa-check"></i> Confirm';
    openModal('action-modal');
}

// Cancel booking
function cancelBooking(bookingId) {
    document.getElementById('action-booking-id').value = bookingId;
    document.getElementById('action-type').value = 'cancel';
    document.getElementById('action-title').innerHTML = '<i class="fas fa-times"></i> Cancel Booking';
    document.getElementById('provider-group').style.display = 'none';
    document.getElementById('user-group').style.display = 'block';
    document.getElementById('action-submit').className = 'btn btn-danger btn-block';
    document.getElementById('action-submit').innerHTML = '<i class="fas fa-times"></i> Cancel';
    openModal('action-modal');
}

// Setup action form
function setupActionForm() {
    const actionForm = document.getElementById('action-form');
    if (!actionForm) return;

    actionForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const bookingId = document.getElementById('action-booking-id').value;
        const actionType = document.getElementById('action-type').value;
        const provider = document.getElementById('provider-input').value;
        const user = document.getElementById('cancel-user-input').value;

        try {
            const endpoint = actionType === 'confirm'
                ? `/bookings/${bookingId}/confirm`
                : `/bookings/${bookingId}/cancel`;

            const body = actionType === 'confirm'
                ? { provider }
                : { user };

            await apiRequest(endpoint, {
                method: 'POST',
                body: JSON.stringify(body)
            });

            showNotification(`Booking ${actionType}ed successfully!`, 'success');
            closeModal('action-modal');
            e.target.reset();
            loadBookings();
        } catch (error) {
            console.error('Action error:', error);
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
            loadBookings();
        });
    });
}

// Make functions global
window.confirmBooking = confirmBooking;
window.cancelBooking = cancelBooking;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadBookings();
    setupBookingForm();
    setupActionForm();
    setupFilterTabs();
});

})();