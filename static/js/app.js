// =============================================================================
// AJAX Helper
// =============================================================================
function ajaxPost(url, data) {
    return fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    })
    .then(function(response) {
        return response.json();
    })
    .catch(function(error) {
        showAlert('A network error occurred. Please try again.', 'error');
        return { success: false, error: 'Network error' };
    });
}

// =============================================================================
// Tab Switching
// =============================================================================

document.addEventListener('DOMContentLoaded', function() {
    var tabButtons = document.querySelectorAll('.tab-btn');

    tabButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            var targetTab = this.getAttribute('data-tab');

            // Deactivate all tabs and content
            tabButtons.forEach(function(b) {
                b.classList.remove('active');
            });
            document.querySelectorAll('.tab-content').forEach(function(tc) {
                tc.classList.remove('active');
            });

            // Activate clicked tab and corresponding content
            this.classList.add('active');
            var tabContent = document.getElementById('tab-' + targetTab);
            if (tabContent) {
                tabContent.classList.add('active');
            }
        });
    });
});

// =============================================================================
// Alert System
// =============================================================================

function showAlert(message, type) {
    // Remove existing alerts
    var existing = document.querySelectorAll('.alert');
    existing.forEach(function(el) {
        el.remove();
    });

    var alert = document.createElement('div');
    alert.className = 'alert alert-' + type;
    alert.textContent = message;

    var container = document.getElementById('alert-container');
    if (container) {
        container.appendChild(alert);
    }

    // Auto-dismiss after 5 seconds
    setTimeout(function() {
        alert.style.transition = 'opacity 0.3s ease';
        alert.style.opacity = '0';
        setTimeout(function() {
            alert.remove();
        }, 300);
    }, 5000);
}

// =============================================================================
// Form Validation Helpers
// =============================================================================
function showFieldError(fieldId, message) {
    var errorSpan = document.getElementById(fieldId + '-error');
    var input = document.getElementById(fieldId);

    if (errorSpan) {
        errorSpan.textContent = message;
    }
    if (input) {
        input.classList.add('input-error');
    }
}

/**
 * Clear all field validation errors.
 */
function clearErrors() {
    var errors = document.querySelectorAll('.field-error');
    errors.forEach(function(el) {
        el.textContent = '';
    });

    var inputs = document.querySelectorAll('.input-error');
    inputs.forEach(function(el) {
        el.classList.remove('input-error');
    });
}


function isValidEmail(email) {
    var pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return pattern.test(email);
}

/**
 * Escape HTML special characters to prevent XSS.
 */
function escapeHtml(text) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}
