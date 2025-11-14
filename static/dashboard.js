// Modal System
class Modal {
    constructor() {
        this.overlay = null;
        this.init();
    }

    init() {
        // Create modal overlay if it doesn't exist
        if (!document.getElementById('modal-overlay')) {
            const overlay = document.createElement('div');
            overlay.id = 'modal-overlay';
            overlay.className = 'modal-overlay';
            overlay.innerHTML = `
                <div class="modal" id="modal-content">
                    <div class="modal-header">
                        <h3 id="modal-title">Modal</h3>
                        <button class="modal-close" onclick="modal.close()">&times;</button>
                    </div>
                    <div class="modal-body" id="modal-body"></div>
                    <div class="modal-footer" id="modal-footer"></div>
                </div>
            `;
            document.body.appendChild(overlay);
            this.overlay = overlay;

            // Close on overlay click
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) {
                    this.close();
                }
            });

            // Close on ESC key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape' && this.overlay.classList.contains('active')) {
                    this.close();
                }
            });
        } else {
            this.overlay = document.getElementById('modal-overlay');
        }
    }

    open(title, body, footer = '') {
        document.getElementById('modal-title').textContent = title;
        document.getElementById('modal-body').innerHTML = body;
        document.getElementById('modal-footer').innerHTML = footer;
        this.overlay.classList.add('active');
    }

    close() {
        this.overlay.classList.remove('active');
    }
}

// Toast Notifications
class Toast {
    constructor() {
        this.container = null;
        this.init();
    }

    init() {
        if (!document.getElementById('toast-container')) {
            const container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container';
            document.body.appendChild(container);
            this.container = container;
        } else {
            this.container = document.getElementById('toast-container');
        }
    }

    show(message, type = 'info', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: '✓',
            error: '✕',
            info: 'ℹ'
        };

        toast.innerHTML = `
            <div class="toast-icon">${icons[type]}</div>
            <div class="toast-content">
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
        `;

        this.container.appendChild(toast);

        // Auto remove after duration
        setTimeout(() => {
            toast.style.animation = 'slideInRight 0.3s ease reverse';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }

    success(message) {
        this.show(message, 'success');
    }

    error(message) {
        this.show(message, 'error');
    }

    info(message) {
        this.show(message, 'info');
    }
}

// Loading Spinner
class Spinner {
    constructor() {
        this.overlay = null;
        this.init();
    }

    init() {
        if (!document.getElementById('spinner-overlay')) {
            const overlay = document.createElement('div');
            overlay.id = 'spinner-overlay';
            overlay.className = 'spinner-overlay';
            overlay.innerHTML = '<div class="spinner"></div>';
            document.body.appendChild(overlay);
            this.overlay = overlay;
        } else {
            this.overlay = document.getElementById('spinner-overlay');
        }
    }

    show() {
        this.overlay.classList.add('active');
    }

    hide() {
        this.overlay.classList.remove('active');
    }
}

// Initialize global instances
const modal = new Modal();
const toast = new Toast();
const spinner = new Spinner();

// AJAX Helper
async function ajax(url, method = 'GET', data = null) {
    spinner.show();
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(url, options);
        const result = await response.json();

        spinner.hide();

        if (result.success) {
            toast.success(result.message || 'Success!');
            return result;
        } else {
            toast.error(result.message || 'An error occurred');
            return null;
        }
    } catch (error) {
        spinner.hide();
        toast.error('Network error: ' + error.message);
        return null;
    }
}

// Credit Card Editing
function editCreditCard(id, name, emoji, balance, limit, minPayment, apr, cycleClose, paymentDue) {
    const body = `
        <form id="edit-credit-form">
            <div class="form-row">
                <div class="form-group">
                    <label>Emoji</label>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <input type="text" name="emoji" id="emoji_credit_${id}" value="${emoji || '💳'}" maxlength="2" style="font-size: 32px; text-align: center; width: 80px;">
                        <button type="button" onclick="document.getElementById('emoji_credit_${id}').focus(); document.getElementById('emoji_credit_${id}').click();" style="padding: 5px 10px;">
                            😀
                        </button>
                    </div>
                    <small>Click the emoji button or use Win+. or Cmd+Ctrl+Space</small>
                </div>
                <div class="form-group" style="flex: 1;">
                    <label>Account Name</label>
                    <input type="text" name="name" value="${name}" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Current Balance</label>
                    <input type="number" name="balance" value="${balance}" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>Credit Limit</label>
                    <input type="number" name="limit" value="${limit}" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Minimum Payment</label>
                    <input type="number" name="min_payment" value="${minPayment}" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>APR (%)</label>
                    <input type="number" name="apr" value="${apr}" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Cycle Close Day</label>
                    <input type="number" name="cycle_close_day" value="${cycleClose}" min="1" max="31" required>
                </div>
                <div class="form-group">
                    <label>Payment Due Day</label>
                    <input type="number" name="payment_due_day" value="${paymentDue}" min="1" max="31" required>
                </div>
            </div>
            <div style="margin-top: 10px; padding: 10px; background: #f8f9fa; border-radius: 4px; font-size: 12px;">
                <strong>Common emojis:</strong> 💳 💰 🏦 💵 💸 🪙 📊 💎 🎯 ⭐
            </div>
            <div style="margin-top: 20px; padding: 15px; background: #fff3cd; border-radius: 6px;">
                <button type="button" class="btn btn-secondary" style="width: 100%;" onclick="managePastDue(${id}, '${name}', ${minPayment}, 'credit', ${paymentDue || 1})">
                    ⚠️ Manage Past Due Payments
                </button>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveCreditCard(${id})">Save Changes</button>
    `;

    modal.open('Edit Credit Card / Loan', body, footer);
}

async function saveCreditCard(id) {
    const form = document.getElementById('edit-credit-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax(`/api/credit/${id}`, 'PUT', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// Bill Editing
function editBill(id, name, emoji, amount, dueDay, frequency, autopay, status, notes) {
    const body = `
        <form id="edit-bill-form">
            <div class="form-row">
                <div class="form-group">
                    <label>Emoji</label>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <input type="text" name="emoji" id="emoji_bill_${id}" value="${emoji || '📄'}" maxlength="2" style="font-size: 32px; text-align: center; width: 80px;">
                        <button type="button" onclick="document.getElementById('emoji_bill_${id}').focus(); document.getElementById('emoji_bill_${id}').click();" style="padding: 5px 10px;">
                            😀
                        </button>
                    </div>
                    <small>Click the emoji button or use Win+. or Cmd+Ctrl+Space</small>
                </div>
                <div class="form-group" style="flex: 1;">
                    <label>Bill Name</label>
                    <input type="text" name="name" value="${name}" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Amount</label>
                    <input type="number" name="amount" value="${amount}" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>Due Day</label>
                    <input type="number" name="due_day" value="${dueDay || ''}" min="1" max="31">
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Frequency</label>
                    <select name="frequency" required>
                        <option value="monthly" ${frequency === 'monthly' ? 'selected' : ''}>Monthly</option>
                        <option value="one-time" ${frequency === 'one-time' ? 'selected' : ''}>One-time</option>
                        <option value="bi-monthly" ${frequency === 'bi-monthly' ? 'selected' : ''}>Bi-monthly</option>
                        <option value="annual" ${frequency === 'annual' ? 'selected' : ''}>Annual</option>
                        <option value="semi-annual" ${frequency === 'semi-annual' ? 'selected' : ''}>Semi-annual</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Autopay</label>
                    <select name="autopay" required>
                        <option value="1" ${autopay ? 'selected' : ''}>Yes</option>
                        <option value="0" ${!autopay ? 'selected' : ''}>No</option>
                    </select>
                </div>
            </div>
            <div class="form-row full">
                <div class="form-group">
                    <label>Status</label>
                    <select name="status" required>
                        <option value="pending" ${status === 'pending' ? 'selected' : ''}>Pending</option>
                        <option value="paid" ${status === 'paid' ? 'selected' : ''}>Paid</option>
                        <option value="overdue" ${status === 'overdue' ? 'selected' : ''}>Overdue</option>
                    </select>
                </div>
            </div>
            <div class="form-row full">
                <div class="form-group">
                    <label>Notes</label>
                    <textarea name="notes" rows="2" style="width: 100%; resize: vertical;">${notes || ''}</textarea>
                </div>
            </div>
            <div style="margin-top: 10px; padding: 10px; background: #f8f9fa; border-radius: 4px; font-size: 12px;">
                <strong>Common emojis:</strong> 🏠 💡 📱 🌐 🚗 🏥 💳 📺 🎮 🎵 ⚡ 🔥 💧
            </div>
            <div style="margin-top: 20px; padding: 15px; background: #fff3cd; border-radius: 6px;">
                <button type="button" class="btn btn-secondary" style="width: 100%;" onclick="managePastDue(${id}, '${name}', ${amount}, 'bill', ${dueDay || 1})">
                    ⚠️ Manage Past Due Instances
                </button>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveBill(${id})">Save Changes</button>
    `;

    modal.open('Edit Bill', body, footer);
}

async function saveBill(id) {
    const form = document.getElementById('edit-bill-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax(`/api/bill/${id}`, 'PUT', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// Add Income
function addIncome() {
    const today = new Date().toISOString().split('T')[0];
    const body = `
        <form id="add-income-form">
            <div class="form-row full">
                <div class="form-group">
                    <label>Source</label>
                    <input type="text" name="source" value="Mom Contribution" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Amount</label>
                    <input type="number" name="amount" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>Date Received</label>
                    <input type="date" name="date" value="${today}" required>
                </div>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveIncome()">Add Contribution</button>
    `;

    modal.open('Record Contribution', body, footer);
}

async function saveIncome() {
    const form = document.getElementById('add-income-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax('/api/income', 'POST', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// Update Balance
function updateBalance() {
    const body = `
        <form id="update-balance-form">
            <div class="form-group">
                <label>New Balance</label>
                <input type="number" name="balance" step="0.01" placeholder="Enter Wells Fargo balance" required autofocus>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveBalance()">Update</button>
    `;

    modal.open('Update Wells Fargo Balance', body, footer);
}

async function saveBalance() {
    const form = document.getElementById('update-balance-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax('/api/balance', 'POST', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// Confirm Delete
function confirmDelete(type, id, name) {
    const body = `
        <div class="confirm-dialog">
            <p>Are you sure you want to delete <strong>${name}</strong>?</p>
            <p style="color: #e74c3c; font-size: 14px;">This action cannot be undone.</p>
        </div>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-danger" onclick="deleteItem('${type}', ${id})">Delete</button>
    `;

    modal.open('Confirm Delete', body, footer);
}

async function deleteItem(type, id) {
    const result = await ajax(`/api/${type}/${id}`, 'DELETE');
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// CREATE FUNCTIONS
function createBill() {
    const body = `
        <form id="create-bill-form">
            <div class="form-row full">
                <div class="form-group">
                    <label>Bill Name</label>
                    <input type="text" name="name" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Category</label>
                    <select name="category" required>
                        <option value="Housing">Housing</option>
                        <option value="Utilities">Utilities</option>
                        <option value="Internet">Internet</option>
                        <option value="Insurance">Insurance</option>
                        <option value="Subscription">Subscription</option>
                        <option value="Debt">Debt</option>
                        <option value="Other">Other</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Amount</label>
                    <input type="number" name="amount" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Frequency</label>
                    <select name="frequency" id="bill-frequency" onchange="toggleBillDateFields()" required>
                        <option value="monthly">Monthly</option>
                        <option value="one-time">One-time</option>
                        <option value="bi-monthly">Bi-monthly</option>
                        <option value="annual">Annual</option>
                        <option value="semi-annual">Semi-annual</option>
                    </select>
                </div>
                <div class="form-group" id="due-day-group">
                    <label>Due Day</label>
                    <input type="number" name="due_day" id="due-day-input" min="1" max="31">
                </div>
                <div class="form-group" id="due-date-group" style="display: none;">
                    <label>Due Date</label>
                    <input type="date" name="due_date" id="due-date-input">
                </div>
            </div>
            <div class="form-row full">
                <div class="form-group">
                    <label>Autopay</label>
                    <select name="autopay">
                        <option value="false">No</option>
                        <option value="true">Yes</option>
                    </select>
                </div>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveNewBill()">Create Bill</button>
    `;

    modal.open('Create New Bill', body, footer);
}

function toggleBillDateFields() {
    const frequency = document.getElementById('bill-frequency').value;
    const dueDayGroup = document.getElementById('due-day-group');
    const dueDateGroup = document.getElementById('due-date-group');
    const dueDayInput = document.getElementById('due-day-input');
    const dueDateInput = document.getElementById('due-date-input');
    
    if (frequency === 'one-time') {
        dueDayGroup.style.display = 'none';
        dueDateGroup.style.display = 'block';
        dueDayInput.required = false;
        dueDateInput.required = true;
    } else {
        dueDayGroup.style.display = 'block';
        dueDateGroup.style.display = 'none';
        dueDayInput.required = true;
        dueDateInput.required = false;
    }
}

async function saveNewBill() {
    const form = document.getElementById('create-bill-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax('/api/bill', 'POST', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

function createCreditAccount() {
    const body = `
        <form id="create-credit-form">
            <div class="form-row full">
                <div class="form-group">
                    <label>Account Name</label>
                    <input type="text" name="name" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Account Type</label>
                    <select name="account_type" required>
                        <option value="credit_card">Credit Card</option>
                        <option value="loan">Loan</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Current Balance</label>
                    <input type="number" name="balance" value="0" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Credit Limit</label>
                    <input type="number" name="limit" step="0.01">
                </div>
                <div class="form-group">
                    <label>Minimum Payment</label>
                    <input type="number" name="min_payment" value="0" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>APR (%)</label>
                    <input type="number" name="apr" value="0" step="0.01" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Cycle Close Day</label>
                    <input type="number" name="cycle_close_day" value="1" min="1" max="31" required>
                </div>
                <div class="form-group">
                    <label>Payment Due Day</label>
                    <input type="number" name="payment_due_day" value="1" min="1" max="31" required>
                </div>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveNewCreditAccount()">Create Account</button>
    `;

    modal.open('Create Credit Account', body, footer);
}

async function saveNewCreditAccount() {
    const form = document.getElementById('create-credit-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax('/api/credit', 'POST', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

function createPropertyTransaction() {
    const today = new Date().toISOString().split('T')[0];
    const body = `
        <form id="create-property-form">
            <div class="form-row">
                <div class="form-group">
                    <label>Transaction Type</label>
                    <select name="transaction_type" required>
                        <option value="income">Income</option>
                        <option value="expense">Expense</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Amount</label>
                    <input type="number" name="amount" step="0.01" required>
                </div>
            </div>
            <div class="form-row full">
                <div class="form-group">
                    <label>Description</label>
                    <input type="text" name="description" required>
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>Date</label>
                    <input type="date" name="date" value="${today}" required>
                </div>
                <div class="form-group">
                    <label>Category</label>
                    <input type="text" name="category">
                </div>
            </div>
        </form>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Cancel</button>
        <button class="btn btn-success" onclick="saveNewPropertyTransaction()">Create Transaction</button>
    `;

    modal.open('Create Property Transaction', body, footer);
}

async function saveNewPropertyTransaction() {
    const form = document.getElementById('create-property-form');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    const result = await ajax('/api/property', 'POST', data);
    if (result) {
        modal.close();
        setTimeout(() => location.reload(), 500);
    }
}

// PAST DUE MANAGEMENT
async function managePastDue(itemId, itemName, itemAmount, itemType, dueDay) {
    // itemType is 'bill' or 'credit'
    const endpoint = itemType === 'bill' ? `/api/bill/${itemId}/past-due` : `/api/credit/${itemId}/past-due`;
    
    // Fetch existing past due instances
    const response = await fetch(endpoint);
    const data = await response.json();
    
    let instancesHTML = '';
    if (data.success && data.instances.length > 0) {
        instancesHTML = '<div style="margin-bottom: 20px;"><h4 style="margin-bottom: 10px;">Existing Past Due Instances</h4>';
        data.instances.forEach(inst => {
            instancesHTML += `
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px; background: #ffebee; border-radius: 6px; margin-bottom: 8px;">
                    <div>
                        <strong>${inst.period}</strong><br>
                        <span style="font-size: 14px;">$${inst.amount.toFixed(2)}</span>
                    </div>
                    <button class="action-icon delete" onclick="deletePastDueInstance(${inst.id}, ${itemId}, '${itemName}', ${itemAmount}, '${itemType}', ${dueDay})">🗑️</button>
                </div>
            `;
        });
        instancesHTML += '</div>';
    }
    
    const body = `
        ${instancesHTML}
        <div style="margin-bottom: 20px;">
            <h4 style="margin-bottom: 15px;">Add Past Due Months</h4>
            <div class="form-group">
                <label>How many months did you miss?</label>
                <input type="number" id="missed-months-count" min="1" max="12" value="1" style="width: 100px;">
                <button class="btn btn-secondary" onclick="calculateMissedMonths(${dueDay})" style="margin-left: 10px;">
                    Show Months
                </button>
            </div>
            <div id="missed-months-list" style="margin-top: 15px;"></div>
        </div>
    `;

    const footer = `
        <button class="btn btn-secondary" onclick="modal.close()">Close</button>
        <button class="btn btn-danger" id="add-past-due-btn" onclick="addSelectedPastDue(${itemId}, ${itemAmount}, '${itemType}')" style="display: none;">
            Add Selected
        </button>
    `;

    modal.open(`Manage Past Due: ${itemName}`, body, footer);
}

function calculateMissedMonths(dueDay) {
    const count = parseInt(document.getElementById('missed-months-count').value);
    if (!count || count < 1) {
        toast.error('Please enter a valid number of months');
        return;
    }
    
    // Calculate last N months based on due day
    const today = new Date();
    const months = [];
    
    for (let i = 1; i <= count; i++) {
        const targetDate = new Date(today.getFullYear(), today.getMonth() - i, 1);
        const monthName = targetDate.toLocaleString('default', { month: 'long' });
        const year = targetDate.getFullYear();
        months.push({
            period: `${monthName} ${year}`,
            date: targetDate
        });
    }
    
    // Display months with checkboxes
    let html = '<div style="background: #f8f9fa; padding: 15px; border-radius: 6px;">';
    html += '<p style="margin-bottom: 10px;"><strong>Were these the months you missed?</strong></p>';
    
    months.forEach((month, index) => {
        html += `
            <label style="display: block; padding: 8px; cursor: pointer;">
                <input type="checkbox" class="missed-month-check" value="${month.period}" checked style="margin-right: 8px;">
                ${month.period}
            </label>
        `;
    });
    
    html += '</div>';
    
    document.getElementById('missed-months-list').innerHTML = html;
    document.getElementById('add-past-due-btn').style.display = 'inline-flex';
}

async function addSelectedPastDue(itemId, itemAmount, itemType) {
    const checkboxes = document.querySelectorAll('.missed-month-check:checked');
    
    if (checkboxes.length === 0) {
        toast.error('Please select at least one month');
        return;
    }
    
    const endpoint = itemType === 'bill' ? `/api/bill/${itemId}/past-due` : `/api/credit/${itemId}/past-due`;
    
    console.log('Adding past due:', { itemId, itemAmount, itemType, endpoint });
    
    // Add each selected month
    for (const checkbox of checkboxes) {
        const period = checkbox.value;
        const payload = {
            period: period,
            amount: itemAmount
        };
        console.log('Posting:', payload);
        
        const result = await ajax(endpoint, 'POST', payload);
        if (!result) {
            console.error('Failed to add past due:', period);
            return; // Stop on first failure
        }
    }
    
    toast.success('Past due instances added');
    modal.close();
    setTimeout(() => location.reload(), 500);
}

async function deletePastDueInstance(instanceId, itemId, itemName, itemAmount, itemType, dueDay) {
    const result = await ajax(`/api/past-due/${instanceId}`, 'DELETE');
    if (result) {
        // Reopen the modal to show updated list
        managePastDue(itemId, itemName, itemAmount, itemType, dueDay);
    }
}

// ==================== V6 NEW FEATURES ====================

// Modal Management
function closeModal() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => modal.remove());
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Settings Management
function openSettingsModal() {
    closeModal(); // Clear any existing modals
    fetch('/api/settings')
        .then(response => response.json())
        .then(settings => {
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.innerHTML = `
                <div class="modal-content">
                    <h2>⚙️ Settings</h2>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                        <div>
                            <label>Monthly Income</label>
                            <input type="number" id="monthly_income" value="${settings.monthly_income}" step="0.01">
                        </div>
                        <div>
                            <label>Cushion Amount</label>
                            <input type="number" id="cushion_amount" value="${settings.cushion_amount}" step="0.01">
                        </div>
                    </div>
                    
                    <div style="margin-top: 20px;">
                        <label>Checkpoint Mode</label>
                        <select id="checkpoint_mode" onchange="toggleCheckpointSettings()">
                            <option value="1-10-20" ${settings.checkpoint_mode === '1-10-20' ? 'selected' : ''}>1st, 10th, 20th</option>
                            <option value="nys-payroll" ${settings.checkpoint_mode === 'nys-payroll' ? 'selected' : ''}>NYS Payroll Calendar</option>
                            <option value="custom" ${settings.checkpoint_mode === 'custom' ? 'selected' : ''}>Custom Days</option>
                        </select>
                    </div>
                    
                    <div style="margin-top: 20px;">
                        <label>Number of Checkpoints</label>
                        <input type="number" id="checkpoint_count" value="${settings.checkpoint_count}" min="1" max="10">
                    </div>
                    
                    <div id="custom_days_div" style="margin-top: 20px; display: ${settings.checkpoint_mode === 'custom' ? 'block' : 'none'};">
                        <label>Custom Days (comma separated)</label>
                        <input type="text" id="custom_checkpoint_days" value="${settings.custom_checkpoint_days || ''}" placeholder="5, 15, 25">
                    </div>
                    
                    <div style="margin-top: 20px;">
                        <label>
                            <input type="checkbox" id="dark_mode" ${settings.dark_mode ? 'checked' : ''}>
                            Dark Mode
                        </label>
                    </div>
                    
                    <div class="modal-buttons">
                        <button onclick="saveSettings()">Save Settings</button>
                        <button onclick="closeModal()" style="background: #6c757d;">Cancel</button>
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
        });
}

function toggleCheckpointSettings() {
    const mode = document.getElementById('checkpoint_mode').value;
    document.getElementById('custom_days_div').style.display = mode === 'custom' ? 'block' : 'none';
}

function saveSettings() {
    const settings = {
        monthly_income: parseFloat(document.getElementById('monthly_income').value),
        cushion_amount: parseFloat(document.getElementById('cushion_amount').value),
        checkpoint_mode: document.getElementById('checkpoint_mode').value,
        checkpoint_count: parseInt(document.getElementById('checkpoint_count').value),
        custom_checkpoint_days: document.getElementById('custom_checkpoint_days').value,
        dark_mode: document.getElementById('dark_mode').checked ? 1 : 0
    };
    
    fetch('/api/settings', {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(settings)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            if (settings.dark_mode) {
                document.body.classList.add('dark-mode');
            } else {
                document.body.classList.remove('dark-mode');
            }
            alert('Settings saved!');
            closeModal();
            location.reload();
        }
    });
}

// Recurring Income Management
function openRecurringIncomeModal() {
    fetch('/api/recurring-income')
        .then(response => response.json())
        .then(income => {
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.innerHTML = `
                <div class="modal-content" style="max-width: 700px;">
                    <h2>💰 Recurring Income</h2>
                    
                    <button onclick="addRecurringIncome()" style="margin-bottom: 20px;">➕ Add Income Source</button>
                    
                    <table style="width: 100%;">
                        <thead>
                            <tr>
                                <th>Source</th>
                                <th>Amount</th>
                                <th>Frequency</th>
                                <th>Start Date</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${income.map(inc => `
                                <tr>
                                    <td>${inc.source}</td>
                                    <td>${formatCurrency(inc.amount)}</td>
                                    <td>${inc.frequency}</td>
                                    <td>${inc.start_date}</td>
                                    <td>
                                        <button onclick="editRecurringIncome(${inc.id})">✏️</button>
                                        <button onclick="deleteRecurringIncome(${inc.id})">🗑️</button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                    
                    <div class="modal-buttons">
                        <button onclick="closeModal()" style="background: #6c757d;">Close</button>
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
        });
}

// Batch Operations
function markPeriodPaid(startDate, endDate) {
    if (!confirm(`Mark all bills from ${startDate} to ${endDate} as paid?`)) return;
    
    fetch('/api/batch/mark-period-paid', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({start_date: startDate, end_date: endDate})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`${data.count} bills marked as paid!`);
            location.reload();
        }
    });
}

function clearPaidBills() {
    if (!confirm('Clear all paid one-time bills?')) return;
    
    fetch('/api/batch/clear-paid', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`${data.count} bills cleared!`);
            location.reload();
        }
    });
}

function resetMonthlyBills() {
    if (!confirm('Reset all monthly bills to pending?')) return;
    
    fetch('/api/batch/reset-monthly', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`${data.count} bills reset!`);
            location.reload();
        }
    });
}

// Export Functions
function exportData(type) {
    window.location.href = `/api/export/${type}`;
}

// Export full database
function exportFullDatabase() {
    window.location.href = '/api/export/full';
}

// Import data
function importData() {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.csv';
    input.onchange = function(e) {
        const file = e.target.files[0];
        if (!file) return;
        
        const formData = new FormData();
        formData.append('file', file);
        
        fetch('/api/import', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('Data imported successfully!');
                location.reload();
            } else {
                alert('Import failed: ' + data.message);
            }
        });
    };
    input.click();
}

// Missing recurring income functions
function saveRecurringIncome() {
    const data = {
        source: document.getElementById('income_source').value,
        amount: parseFloat(document.getElementById('income_amount').value),
        frequency: document.getElementById('income_frequency').value,
        start_date: document.getElementById('income_start_date').value
    };
    
    fetch('/api/recurring-income', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Income source added!');
            closeModal();
            openRecurringIncomeModal();
        }
    });
}

function deleteRecurringIncome(incomeId) {
    if (!confirm('Delete this income source?')) return;
    
    fetch(`/api/recurring-income/${incomeId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            closeModal();
            openRecurringIncomeModal();
        }
    });
}

function editRecurringIncome(incomeId) {
    alert('To edit, please delete and re-add the income source.');
}

function addRecurringIncome() {
    closeModal();
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <h2>➕ Add Recurring Income</h2>
            
            <div>
                <label>Source</label>
                <input type="text" id="income_source" placeholder="e.g., Paycheck">
            </div>
            
            <div style="margin-top: 15px;">
                <label>Amount</label>
                <input type="number" id="income_amount" step="0.01">
            </div>
            
            <div style="margin-top: 15px;">
                <label>Frequency</label>
                <select id="income_frequency">
                    <option value="bi-weekly">Bi-Weekly</option>
                    <option value="monthly">Monthly</option>
                    <option value="weekly">Weekly</option>
                </select>
            </div>
            
            <div style="margin-top: 15px;">
                <label>Start Date</label>
                <input type="date" id="income_start_date">
            </div>
            
            <div class="modal-buttons">
                <button onclick="saveRecurringIncome()">Save</button>
                <button onclick="closeModal()" style="background: #6c757d;">Cancel</button>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

// Missing category functions
function addCategory() {
    const name = prompt('Category name:');
    if (!name) return;
    const emoji = prompt('Emoji (optional):', '📁');
    
    fetch('/api/categories', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name, emoji: emoji || '📁'})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            closeModal();
            openCategoriesModal();
        }
    });
}

function deleteCategory(catId) {
    if (!confirm('Delete this category?')) return;
    
    fetch(`/api/categories/${catId}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            closeModal();
            openCategoriesModal();
        } else {
            alert(data.message || 'Category is in use');
        }
    });
}

function editCategory(catId, oldName, oldEmoji) {
    const name = prompt('Category name:', oldName);
    if (!name) return;
    const emoji = prompt('Emoji:', oldEmoji);
    
    fetch(`/api/categories/${catId}`, {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name, emoji: emoji})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            closeModal();
            openCategoriesModal();
        }
    });
}

// Search/Filter Functions
function setupSearch() {
    const searchBar = document.getElementById('searchBar');
    if (searchBar) {
        searchBar.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const rows = document.querySelectorAll('.searchable-row');
            
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(query) ? '' : 'none';
            });
        });
    }
}

// Dark Mode Toggle
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    
    // Update button text
    const darkModeButtons = document.querySelectorAll('[onclick="toggleDarkMode()"]');
    darkModeButtons.forEach(btn => {
        btn.innerHTML = isDark ? '☀️ Light Mode' : '🌙 Dark Mode';
    });
    
    fetch('/api/settings', {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({dark_mode: isDark ? 1 : 0})
    });
}

// Initialize V6 features on page load
document.addEventListener('DOMContentLoaded', function() {
    setupSearch();
    
    // Load dark mode setting
    fetch('/api/settings')
        .then(response => response.json())
        .then(settings => {
            if (settings.dark_mode) {
                document.body.classList.add('dark-mode');
            }
        })
        .catch(() => {}); // Ignore errors if settings not initialized
});
