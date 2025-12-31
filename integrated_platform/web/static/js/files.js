(function() {

const { apiRequest, showNotification, formatTimestamp, formatHash, openModal, closeModal } = window.BlockchainPlatform;

// Load files list
async function loadFiles() {
    try {
        const data = await apiRequest('/api/files');
        displayFiles(data.files || []);
    } catch (error) {
        console.error('Failed to load files:', error);
        document.getElementById('files-list').innerHTML = '<p class="loading">Failed to load files</p>';
    }
}

// Display files
function displayFiles(files) {
    const container = document.getElementById('files-list');

    if (files.length === 0) {
        container.innerHTML = '<p class="loading">No files uploaded yet</p>';
        return;
    }

    const currentUser = window.currentUser;
    const isProvider = currentUser && currentUser.role === 'provider';

    container.innerHTML = files.map(file => {
        console.log(file);
        const isOwner = file.owner === currentUser.username;
        const permittedUsers = file.permitted_users || [];

        // Check if current user is in permitted users list
        const isPermittedUser = permittedUsers.includes(currentUser.username);

        // Determine which buttons to show
        let actionButtons = '';

        // Provider who owns the file: show Grant Access button ONLY (no download)
        if (isOwner && isProvider) {
            actionButtons = `
                <button class="btn btn-sm btn-success" onclick="grantAccess('${file.file_id}')">
                    <i class="fas fa-key"></i> Grant Access
                </button>
            `;
        }

        // Consumer who owns the file: show Download button
        if (isOwner && !isProvider) {
            actionButtons = `
                <button class="btn btn-sm btn-primary" onclick="downloadFile('${file.file_id}')">
                    <i class="fas fa-download"></i> Download
                </button>
            `;
        }

        // User is in permitted users list (not owner): show Download button
        if (!isOwner && isPermittedUser) {
            actionButtons = `
                <button class="btn btn-sm btn-primary" onclick="downloadFile('${file.file_id}')">
                    <i class="fas fa-download"></i> Download
                </button>
            `;
        }

        // Always show Copy ID button
        actionButtons += `
            <button class="btn btn-sm btn-secondary" onclick="copyToClipboard('${file.file_id}')">
                <i class="fas fa-copy"></i> Copy ID
            </button>
        `;

        return `
            <div class="file-item">
                <div class="item-header">
                    <span class="item-title">
                        <i class="fas fa-file"></i> ${file.file_name || 'Unknown'}
                    </span>
                    ${isOwner ? '<span class="badge badge-primary">Owner</span>' : ''}
                    ${!isOwner && isPermittedUser ? '<span class="badge badge-success">Shared</span>' : ''}
                </div>
                <div class="item-details">
                    <strong>Owner:</strong> ${file.owner || 'Unknown'}<br>
                    <strong>Hash:</strong> <code>${formatHash(file.file_hash, 32)}</code><br>
                    <strong>File ID:</strong> <code>${formatHash(file.file_id, 32)}</code><br>
                    <strong>Permitted Users:</strong> ${permittedUsers.join(', ') || 'Owner only'}
                </div>
                <div class="item-actions">
                    ${actionButtons}
                </div>
            </div>
        `;
    }).join('');
}

// Handle file upload
function setupFileUpload() {
    const uploadForm = document.getElementById('upload-form');
    if (!uploadForm) return;

    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const fileInput = document.getElementById('file-input');
        const ownerInput = document.getElementById('owner-input');
        const permittedUsersInput = document.getElementById('permitted-users');
        console.log(permittedUsersInput)

        if (!fileInput.files[0]) {
            showNotification('Please select a file', 'error');
            return;
        }

        // Parse permitted users (comma-separated)
        const permittedUsersValue = permittedUsersInput ? permittedUsersInput.value.trim() : '';
        const permittedUsers = permittedUsersValue
            ? permittedUsersValue.split(',').map(u => u.trim()).filter(u => u.length > 0)
            : [];

        const formData = new FormData();
        formData.append('file', fileInput.files[0]);

        try {
            const response = await fetch(`/files/upload?user=${encodeURIComponent(ownerInput.value)}&permitted_users=${encodeURIComponent(JSON.stringify(permittedUsers))}`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Upload failed');
            }

            showNotification('File uploaded successfully!', 'success');
            document.getElementById('upload-result').innerHTML = `
                <div class="result-box success">
                    <strong>Success!</strong><br>
                    File ID: <code>${formatHash(data.file_id, 32)}</code>
                </div>
            `;
            document.getElementById('upload-result').style.display = 'block';

            // Reset form
            e.target.reset();
            document.getElementById('file-name').textContent = 'No file selected';

            // Reload files list
            loadFiles();
        } catch (error) {
            console.error('Upload error:', error);
            showNotification(error.message, 'error');
            document.getElementById('upload-result').innerHTML = `
                <div class="result-box error">
                    <strong>Error:</strong> ${error.message}
                </div>
            `;
            document.getElementById('upload-result').style.display = 'block';
        }
    });

    // File input change handler
    const fileInput = document.getElementById('file-input');
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            const fileName = e.target.files[0]?.name || 'No file selected';
            document.getElementById('file-name').textContent = fileName;
        });
    }
}

// Download file function
async function downloadFile(fileId) {
    try {
        showNotification('Download functionality coming soon!', 'info');
        // In a real implementation, this would download the file
        // window.location.href = `/files/${fileId}/download`;
    } catch (error) {
        console.error('Download error:', error);
        showNotification('Failed to download file', 'error');
    }
}

// Grant access function
async function grantAccess(fileId) {
    document.getElementById('grant-file-id').value = fileId;

    // Load users for dropdown
    try {
        const data = await apiRequest('/api/users');
        const userSelect = document.getElementById('grant-user');

        // Clear existing options except the first one
        userSelect.innerHTML = '<option value="">Select a user...</option>';

        // Add users to dropdown
        (data.users || []).forEach(user => {
            const option = document.createElement('option');
            option.value = user.username;
            option.textContent = `${user.full_name} (${user.username}) - ${user.role}`;
            userSelect.appendChild(option);
        });

        openModal('grant-modal');
    } catch (error) {
        console.error('Failed to load users:', error);
        showNotification('Failed to load users', 'error');
    }
}

// Setup grant access form
function setupGrantForm() {
    const grantForm = document.getElementById('grant-form');
    if (!grantForm) return;

    grantForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const fileId = document.getElementById('grant-file-id').value;
        const user = document.getElementById('grant-user').value;
        const granter = document.getElementById('granter-id').value;

        try {
            await apiRequest(`/files/${fileId}/grant`, {
                method: 'POST',
                body: JSON.stringify({ user, granter })
            });

            showNotification('Access granted successfully!', 'success');
            closeModal('grant-modal');
            e.target.reset();
            loadFiles();
        } catch (error) {
            console.error('Grant access error:', error);
            showNotification(error.message, 'error');
        }
    });
}

// Setup search
function setupSearch() {
    const searchInput = document.getElementById('search-files');
    if (!searchInput) return;

    searchInput.addEventListener('input', (e) => {
        const searchTerm = e.target.value.toLowerCase();
        const fileItems = document.querySelectorAll('.file-item');

        fileItems.forEach(item => {
            const text = item.textContent.toLowerCase();
            item.style.display = text.includes(searchTerm) ? 'block' : 'none';
        });
    });
}

// Make functions global
window.grantAccess = grantAccess;
window.downloadFile = downloadFile;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadFiles();
    setupFileUpload();
    setupGrantForm();
    setupSearch();
});

})();