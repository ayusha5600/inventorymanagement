// ==================== MAIN NAVIGATION ====================

document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        const page = link.dataset.page;
        loadPage(page);
    });
});

function loadPage(page) {
    // Hide all pages
    document.querySelectorAll('.page-content').forEach(content => {
        content.style.display = 'none';
    });

    // Remove active class from all nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    // Show selected page
    const pageElement = document.getElementById(page + '-page');
    if (pageElement) {
        pageElement.style.display = 'block';
        
        // Mark nav link as active
        document.querySelector(`[data-page="${page}"]`).classList.add('active');

        // Update page title
        const titleMap = {
            'dashboard': 'Dashboard',
            'products': 'Product Management',
            'sales': 'Sales & Invoicing',
            'reports': 'Reports',
            'settings': 'Settings'
        };
        document.getElementById('page-title').textContent = titleMap[page] || 'Dashboard';

        // Load page-specific data
        if (page === 'dashboard') {
            loadDashboard();
        } else if (page === 'products') {
            loadProducts();
        } else if (page === 'sales') {
            loadSales();
        } else if (page === 'settings') {
            loadLetterpadInfo();
        }
    }
}

// Load dashboard by default
loadPage('dashboard');

// ==================== API HELPERS ====================

async function apiCall(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            if (response.status === 404) {
                throw new Error('Resource not found');
            }
            const errorData = await response.json();
            throw new Error(errorData.error || 'An error occurred');
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showAlert('Error: ' + error.message, 'error');
        throw error;
    }
}

// ==================== ALERTS ====================

function showAlert(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `status-message ${type}`;
    alertDiv.textContent = message;
    
    // Find a suitable place to show the alert
    const contentArea = document.querySelector('.content-area');
    if (contentArea) {
        contentArea.insertBefore(alertDiv, contentArea.firstChild);
    }

    // Auto-remove after 3 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

// ==================== MODAL HELPERS ====================

function showModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    document.body.style.overflow = 'auto';
}

// Close modal when clicking outside
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        e.target.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
});

// ==================== UTILITY FUNCTIONS ====================

function formatMoney(value) {
    return '$' + parseFloat(value).toFixed(2);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}

// Download file helper
function downloadFile(url, filename) {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename || '';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
