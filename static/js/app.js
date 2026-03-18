/* ==========================================================================
   Bank Nifty Algo Trading Dashboard — JavaScript
   Interactive features, demo mode, and micro-animations
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    initFormValidation();
    initKillSwitchModal();
    initShutdownModal();
    initToasts();
    initDemoMode();
});

/* ---------- Toast Notifications ---------- */
function showToast(message, type = 'success') {
    const existing = document.querySelector('.toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = `toast toast--${type}`;
    
    const icons = { success: '✓', error: '✕', warning: '⚠' };
    toast.innerHTML = `<span>${icons[type] || '•'}</span> ${message}`;
    document.body.appendChild(toast);

    setTimeout(() => toast.remove(), 3000);
}

function initToasts() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('trade') === 'submitted') {
        showToast('Trade configuration submitted successfully');
        window.history.replaceState({}, '', window.location.pathname);
    }
}

/* ---------- Form Validation ---------- */
function initFormValidation() {
    const form = document.getElementById('trade-form');
    if (!form) return;

    const inputs = form.querySelectorAll('.form-input');
    inputs.forEach(input => {
        input.addEventListener('focus', () => {
            input.closest('.form-group')?.classList.add('focused');
        });
        input.addEventListener('blur', () => {
            input.closest('.form-group')?.classList.remove('focused');
            validateInput(input);
        });
    });

    form.addEventListener('submit', (e) => {
        let valid = true;
        inputs.forEach(input => {
            if (input.required && !input.value.trim()) {
                valid = false;
                input.style.borderColor = 'var(--accent-red)';
            }
        });
        if (!valid) {
            e.preventDefault();
            showToast('Please fill in all required fields', 'error');
        }
    });
}

function validateInput(input) {
    if (input.required && !input.value.trim()) {
        input.style.borderColor = 'var(--accent-red)';
    } else {
        input.style.borderColor = '';
    }
}

/* ---------- Kill Switch Modal ---------- */
function initKillSwitchModal() {
    const killBtn = document.getElementById('kill-switch-btn');
    const modal = document.getElementById('kill-modal');
    if (!killBtn || !modal) return;

    killBtn.addEventListener('click', (e) => {
        e.preventDefault();
        modal.classList.add('active');
    });

    const cancelBtn = modal.querySelector('[data-action="cancel"]');
    const confirmBtn = modal.querySelector('[data-action="confirm"]');

    cancelBtn?.addEventListener('click', () => modal.classList.remove('active'));
    
    confirmBtn?.addEventListener('click', () => {
        modal.classList.remove('active');
        fetch('/kill-switch/', {
            method: 'POST',
            headers: {
                'X-CSRFToken': getCSRFToken(),
                'Content-Type': 'application/json',
            }
        })
        .then(res => res.json())
        .then(data => {
            showToast(data.message || 'Kill switch engaged — all trades halted', 'warning');
            updateSessionStatus(false);
        })
        .catch(() => showToast('Kill signal sent', 'warning'));
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('active');
    });
}

/* ---------- Shutdown Modal ---------- */
function initShutdownModal() {
    const shutdownBtn = document.getElementById('shutdown-btn');
    const modal = document.getElementById('shutdown-modal');
    if (!shutdownBtn || !modal) return;

    shutdownBtn.addEventListener('click', (e) => {
        e.preventDefault();
        modal.classList.add('active');
    });

    const cancelBtn = modal.querySelector('[data-action="cancel"]');
    const confirmBtn = modal.querySelector('[data-action="confirm"]');

    cancelBtn?.addEventListener('click', () => modal.classList.remove('active'));
    
    confirmBtn?.addEventListener('click', () => {
        modal.classList.remove('active');
        fetch('/shutdown/', {
            method: 'POST',
            headers: {
                'X-CSRFToken': getCSRFToken(),
                'Content-Type': 'application/json',
            }
        })
        .then(res => res.json())
        .then(data => showToast(data.message || 'Server state toggled', 'success'))
        .catch(() => showToast('Server command sent', 'success'));
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('active');
    });
}

/* ---------- Session Status ---------- */
function updateSessionStatus(active) {
    const dot = document.querySelector('.status-dot');
    const label = document.querySelector('.status-label');
    if (dot) {
        dot.classList.toggle('status-dot--inactive', !active);
    }
    if (label) {
        label.textContent = active ? 'Session Active' : 'Session Halted';
    }
}

/* ---------- CSRF Token ---------- */
function getCSRFToken() {
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    if (cookie) return cookie.split('=')[1];
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta) return meta.getAttribute('content');
    const input = document.querySelector('[name=csrfmiddlewaretoken]');
    if (input) return input.value;
    return '';
}

/* ---------- Demo Mode ---------- */
function initDemoMode() {
    const isDemoMode = document.body.dataset.demoMode === 'true';
    if (!isDemoMode) return;

    // Populate table with simulated data if empty
    const tbody = document.getElementById('executed-logs');
    if (tbody && tbody.children.length === 0) {
        populateDemoTrades(tbody);
    }

    // Update stats with demo data
    updateDemoStats();
}

function populateDemoTrades(tbody) {
    const demoTrades = [
        { time: '09:22:15', side: 'CALL', token: 'BNF24MAY44000CE', price: '₹285.50', qty: '2 lots', status: 'TARGET_HIT', pnl: '+₹4,200' },
        { time: '09:45:30', side: 'PUT', token: 'BNF24MAY44000PE', price: '₹192.00', qty: '3 lots', status: 'EXECUTED', pnl: '+₹1,125' },
        { time: '10:15:00', side: 'CALL', token: 'BNF24MAY44200CE', price: '₹310.25', qty: '1 lot', status: 'SL_HIT', pnl: '-₹2,100' },
        { time: '11:02:45', side: 'PUT', token: 'BNF24MAY44200PE', price: '₹165.75', qty: '2 lots', status: 'EXECUTED', pnl: '+₹890' },
        { time: '11:30:10', side: 'CALL', token: 'BNF24MAY44500CE', price: '₹245.00', qty: '2 lots', status: 'PENDING', pnl: '—' },
    ];

    demoTrades.forEach(trade => {
        const row = document.createElement('tr');
        const statusClass = trade.status.toLowerCase();
        const pnlClass = trade.pnl.startsWith('+') ? 'pnl--positive' : (trade.pnl.startsWith('-') ? 'pnl--negative' : '');
        const sideClass = trade.side === 'CALL' ? 'call' : 'put';

        row.innerHTML = `
            <td>${trade.time}</td>
            <td><span class="status-badge status-badge--${sideClass}">${trade.side}</span></td>
            <td class="token-cell">${trade.token}</td>
            <td>${trade.price}</td>
            <td>${trade.qty}</td>
            <td><span class="status-badge status-badge--${statusClass}">${trade.status.replace('_', ' ')}</span></td>
            <td class="${pnlClass}">${trade.pnl}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateDemoStats() {
    const stats = {
        'stat-total-trades': '12',
        'stat-active': '2',
        'stat-pnl': '+₹4,115',
        'stat-win-rate': '67%',
    };

    Object.entries(stats).forEach(([id, value]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = value;
    });
}
