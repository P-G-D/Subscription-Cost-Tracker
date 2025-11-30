const API_BASE = '/api';

let pieChart, barChart, trendChart;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadSubscriptions();
    loadTotals();
    loadCharts();
});

// Load subscriptions
async function loadSubscriptions() {
    try {
        const response = await fetch(`${API_BASE}/subscriptions/`);
        const subscriptions = await response.json();
        displaySubscriptions(subscriptions);
    } catch (error) {
        console.error('Error loading subscriptions:', error);
    }
}

// Display subscriptions
function displaySubscriptions(subscriptions) {
    const container = document.getElementById('subscriptions-list');
    
    if (subscriptions.length === 0) {
        container.innerHTML = '<p>No subscriptions yet. Add your first subscription!</p>';
        return;
    }
    
    container.innerHTML = subscriptions.map(sub => {
        const escapedName = sub.name.replace(/'/g, "\\'").replace(/"/g, '&quot;');
        return `
        <div class="subscription-card">
            <h3>${sub.name}</h3>
            <div class="details">
                <div class="detail-item"><strong>Price:</strong> ${sub.currency} ${sub.price}</div>
                <div class="detail-item"><strong>Interval:</strong> ${sub.interval_value} ${sub.interval_unit}</div>
                <div class="detail-item"><strong>Daily:</strong> ${sub.currency} ${sub.daily_cost.toFixed(2)}</div>
                <div class="detail-item"><strong>Monthly:</strong> ${sub.currency} ${sub.monthly_cost.toFixed(2)}</div>
                <div class="detail-item"><strong>Yearly:</strong> ${sub.currency} ${sub.yearly_cost.toFixed(2)}</div>
                <div class="detail-item"><strong>Total Spent:</strong> ${sub.currency} ${sub.total_spent.toFixed(2)}</div>
                ${sub.category ? `<div class="detail-item"><strong>Category:</strong> ${sub.category}</div>` : ''}
            </div>
            <div class="actions">
                <button class="btn-edit" onclick="editSubscription(${sub.id})">Edit</button>
                <button class="btn-pause" onclick="showPauseModal(${sub.id})">Pause</button>
                <button class="btn-payment" onclick="showPaymentModal(${sub.id}, ${sub.price})">Record Payment</button>
                <button class="btn-view-payments" onclick="showTransactionsModal(${sub.id}, '${escapedName}')">View Payments</button>
                <button class="btn-delete" onclick="deleteSubscription(${sub.id})">Delete</button>
            </div>
        </div>
        `;
    }).join('');
}

// Load totals
async function loadTotals() {
    try {
        const response = await fetch(`${API_BASE}/analytics/totals`);
        const totals = await response.json();
        
        // Display first currency (or INR if available)
        const currency = totals.daily.INR !== undefined ? 'INR' : Object.keys(totals.daily)[0];
        
        if (currency) {
            document.getElementById('total-daily').textContent = `₹${totals.daily[currency].toFixed(2)}`;
            document.getElementById('total-weekly').textContent = `₹${totals.weekly[currency].toFixed(2)}`;
            document.getElementById('total-monthly').textContent = `₹${totals.monthly[currency].toFixed(2)}`;
            document.getElementById('total-yearly').textContent = `₹${totals.yearly[currency].toFixed(2)}`;
        } else {
            // No data - show zeros
            document.getElementById('total-daily').textContent = '₹0.00';
            document.getElementById('total-weekly').textContent = '₹0.00';
            document.getElementById('total-monthly').textContent = '₹0.00';
            document.getElementById('total-yearly').textContent = '₹0.00';
        }
    } catch (error) {
        console.error('Error loading totals:', error);
    }
}

// Load charts
async function loadCharts() {
    try {
        // Pie chart
        const pieResponse = await fetch(`${API_BASE}/analytics/charts/pie`);
        const pieData = await pieResponse.json();
        renderPieChart(pieData);
        
        // Bar chart
        const barResponse = await fetch(`${API_BASE}/analytics/charts/bar`);
        const barData = await barResponse.json();
        renderBarChart(barData);
        
        // Trend chart
        const trendResponse = await fetch(`${API_BASE}/analytics/charts/trend`);
        const trendData = await trendResponse.json();
        renderTrendChart(trendData);
    } catch (error) {
        console.error('Error loading charts:', error);
    }
}

// Render pie chart
function renderPieChart(data) {
    const ctx = document.getElementById('pie-chart').getContext('2d');
    
    if (pieChart) {
        pieChart.destroy();
    }
    
    pieChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.datasets[0].data,
                backgroundColor: [
                    '#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
                    '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#d35400'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Render bar chart
function renderBarChart(data) {
    const ctx = document.getElementById('bar-chart').getContext('2d');
    
    if (barChart) {
        barChart.destroy();
    }
    
    barChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{
                label: 'Monthly Cost',
                data: data.datasets[0].data,
                backgroundColor: '#3498db'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Render trend chart
function renderTrendChart(data) {
    const ctx = document.getElementById('trend-chart').getContext('2d');
    
    if (trendChart) {
        trendChart.destroy();
    }
    
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [{
                label: 'Total Spending',
                data: data.datasets[0].data,
                borderColor: '#3498db',
                backgroundColor: 'rgba(52, 152, 219, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Show add subscription form
function showAddSubscriptionForm() {
    document.getElementById('add-subscription-form').style.display = 'block';
}

// Close add subscription form
function closeAddSubscriptionForm() {
    document.getElementById('add-subscription-form').style.display = 'none';
}

// Add subscription
async function addSubscription(event) {
    event.preventDefault();
    
    const data = {
        name: document.getElementById('sub-name').value,
        price: parseFloat(document.getElementById('sub-price').value),
        interval_value: parseInt(document.getElementById('sub-interval-value').value),
        interval_unit: document.getElementById('sub-interval-unit').value,
        category: document.getElementById('sub-category').value || null,
        payment_method: document.getElementById('sub-payment-method').value || null,
        currency: document.getElementById('sub-currency').value,
        tax_rate: parseFloat(document.getElementById('sub-tax-rate').value)
    };
    
    try {
        const response = await fetch(`${API_BASE}/subscriptions/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closeAddSubscriptionForm();
            loadSubscriptions();
            loadTotals();
            loadCharts();
            event.target.reset();
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to add subscription'));
        }
    } catch (error) {
        console.error('Error adding subscription:', error);
        alert('Failed to add subscription');
    }
}

// Delete subscription
async function deleteSubscription(id) {
    if (!confirm('Are you sure you want to delete this subscription?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            loadSubscriptions();
            loadTotals();
            loadCharts();
        } else {
            alert('Failed to delete subscription');
        }
    } catch (error) {
        console.error('Error deleting subscription:', error);
        alert('Failed to delete subscription');
    }
}

// Search subscriptions
async function searchSubscriptions() {
    const query = document.getElementById('search-input').value;
    
    if (query.length === 0) {
        loadSubscriptions();
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/subscriptions/search?q=${encodeURIComponent(query)}`);
        const subscriptions = await response.json();
        displaySubscriptions(subscriptions);
    } catch (error) {
        console.error('Error searching subscriptions:', error);
    }
}

// Export CSV
async function exportCSV() {
    try {
        const response = await fetch(`${API_BASE}/export/csv`);
        
        if (response.headers.get('content-type').includes('application/json')) {
            const data = await response.json();
            alert(data.message);
            return;
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'subscription_export.csv';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    } catch (error) {
        console.error('Error exporting CSV:', error);
        alert('Failed to export CSV');
    }
}

// Edit subscription
async function editSubscription(id) {
    try {
        const response = await fetch(`${API_BASE}/subscriptions/${id}`);
        const sub = await response.json();
        
        document.getElementById('edit-sub-id').value = sub.id;
        document.getElementById('edit-sub-name').value = sub.name;
        document.getElementById('edit-sub-price').value = sub.price;
        document.getElementById('edit-sub-interval-value').value = sub.interval_value;
        document.getElementById('edit-sub-interval-unit').value = sub.interval_unit;
        document.getElementById('edit-sub-category').value = sub.category || '';
        document.getElementById('edit-sub-payment-method').value = sub.payment_method || '';
        document.getElementById('edit-sub-tax-rate').value = sub.tax_rate || 0;
        
        document.getElementById('edit-subscription-modal').style.display = 'block';
    } catch (error) {
        console.error('Error loading subscription:', error);
        alert('Failed to load subscription');
    }
}

// Close edit modal
function closeEditModal() {
    document.getElementById('edit-subscription-modal').style.display = 'none';
}

// Update subscription
async function updateSubscription(event) {
    event.preventDefault();
    
    const id = document.getElementById('edit-sub-id').value;
    const data = {
        name: document.getElementById('edit-sub-name').value,
        price: parseFloat(document.getElementById('edit-sub-price').value),
        interval_value: parseInt(document.getElementById('edit-sub-interval-value').value),
        interval_unit: document.getElementById('edit-sub-interval-unit').value,
        category: document.getElementById('edit-sub-category').value || null,
        payment_method: document.getElementById('edit-sub-payment-method').value || null,
        tax_rate: parseFloat(document.getElementById('edit-sub-tax-rate').value)
    };
    
    try {
        const response = await fetch(`${API_BASE}/subscriptions/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closeEditModal();
            loadSubscriptions();
            loadTotals();
            // Charts remain unchanged - only update via payment history edits
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to update subscription'));
        }
    } catch (error) {
        console.error('Error updating subscription:', error);
        alert('Failed to update subscription');
    }
}

// Show pause modal
async function showPauseModal(subscriptionId) {
    document.getElementById('pause-sub-id').value = subscriptionId;
    
    // Load existing pause periods
    try {
        const response = await fetch(`${API_BASE}/pause-periods/subscription/${subscriptionId}`);
        const pauses = await response.json();
        
        const pauseList = document.getElementById('pause-list');
        if (pauses.length === 0) {
            pauseList.innerHTML = '<p>No pause periods yet.</p>';
        } else {
            pauseList.innerHTML = '<h4>Current Pause Periods:</h4>' + pauses.map(p => `
                <div class="pause-item">
                    <p>${new Date(p.start_date).toLocaleDateString()} - ${new Date(p.end_date).toLocaleDateString()}</p>
                    <button class="btn-delete" onclick="deletePausePeriod(${p.id})">Remove</button>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading pause periods:', error);
    }
    
    document.getElementById('pause-modal').style.display = 'block';
}

// Close pause modal
function closePauseModal() {
    document.getElementById('pause-modal').style.display = 'none';
}

// Add pause period
async function addPausePeriod(event) {
    event.preventDefault();
    
    const subscriptionId = document.getElementById('pause-sub-id').value;
    const startDate = document.getElementById('pause-start-date').value;
    const endDate = document.getElementById('pause-end-date').value;
    
    const data = {
        subscription_id: parseInt(subscriptionId),
        start_date: new Date(startDate).toISOString(),
        end_date: new Date(endDate).toISOString()
    };
    
    try {
        const response = await fetch(`${API_BASE}/pause-periods/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            document.getElementById('pause-start-date').value = '';
            document.getElementById('pause-end-date').value = '';
            showPauseModal(subscriptionId);
            loadSubscriptions();
            loadTotals();
            loadCharts();
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to add pause period'));
        }
    } catch (error) {
        console.error('Error adding pause period:', error);
        alert('Failed to add pause period');
    }
}

// Delete pause period
async function deletePausePeriod(pauseId) {
    if (!confirm('Remove this pause period?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/pause-periods/${pauseId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            const subscriptionId = document.getElementById('pause-sub-id').value;
            showPauseModal(subscriptionId);
            loadSubscriptions();
            loadTotals();
            loadCharts();
        } else {
            alert('Failed to delete pause period');
        }
    } catch (error) {
        console.error('Error deleting pause period:', error);
        alert('Failed to delete pause period');
    }
}

// Show payment modal
function showPaymentModal(subscriptionId, defaultAmount) {
    document.getElementById('payment-sub-id').value = subscriptionId;
    document.getElementById('payment-amount').value = defaultAmount;
    
    // Set current date/time
    const now = new Date();
    const isoString = now.toISOString().slice(0, 16);
    document.getElementById('payment-date').value = isoString;
    
    document.getElementById('payment-modal').style.display = 'block';
}

// Close payment modal
function closePaymentModal() {
    document.getElementById('payment-modal').style.display = 'none';
}

// Record payment
async function recordPayment(event) {
    event.preventDefault();
    
    const subscriptionId = document.getElementById('payment-sub-id').value;
    const paymentDate = document.getElementById('payment-date').value;
    const amount = document.getElementById('payment-amount').value;
    
    const data = {
        subscription_id: parseInt(subscriptionId),
        date: new Date(paymentDate).toISOString(),
        amount: parseFloat(amount)
    };
    
    try {
        const response = await fetch(`${API_BASE}/transactions/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closePaymentModal();
            loadSubscriptions();
            loadTotals();
            loadCharts();
            alert('Payment recorded successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to record payment'));
        }
    } catch (error) {
        console.error('Error recording payment:', error);
        alert('Failed to record payment');
    }
}


// Show transactions modal
async function showTransactionsModal(subscriptionId, subscriptionName) {
    document.getElementById('transactions-title').textContent = `Payment History - ${subscriptionName}`;
    
    try {
        const response = await fetch(`${API_BASE}/transactions/subscription/${subscriptionId}`);
        const transactions = await response.json();
        
        const transactionsList = document.getElementById('transactions-list');
        if (transactions.length === 0) {
            transactionsList.innerHTML = '<p>No payments recorded yet.</p>';
        } else {
            const escapedName = subscriptionName.replace(/'/g, "\\'");
            transactionsList.innerHTML = `
                <table class="transactions-table">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Amount</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${transactions.map(t => `
                            <tr>
                                <td>${new Date(t.date).toLocaleString()}</td>
                                <td>${t.amount.toFixed(2)}</td>
                                <td>
                                    <button class="btn-edit-small" onclick="editTransaction(${t.id}, ${subscriptionId})">Edit</button>
                                    <button class="btn-delete-small" onclick="deleteTransaction(${t.id}, ${subscriptionId}, '${escapedName}')">Delete</button>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
        }
    } catch (error) {
        console.error('Error loading transactions:', error);
    }
    
    document.getElementById('transactions-modal').style.display = 'block';
}

// Close transactions modal
function closeTransactionsModal() {
    document.getElementById('transactions-modal').style.display = 'none';
}

// Edit transaction
async function editTransaction(transactionId, subscriptionId) {
    try {
        const response = await fetch(`${API_BASE}/transactions/${transactionId}`);
        const transaction = await response.json();
        
        document.getElementById('edit-trans-id').value = transaction.id;
        document.getElementById('edit-trans-sub-id').value = subscriptionId;
        
        // Convert ISO date to datetime-local format
        const date = new Date(transaction.date);
        const isoString = date.toISOString().slice(0, 16);
        document.getElementById('edit-trans-date').value = isoString;
        document.getElementById('edit-trans-amount').value = transaction.amount;
        
        document.getElementById('edit-transaction-modal').style.display = 'block';
    } catch (error) {
        console.error('Error loading transaction:', error);
        alert('Failed to load transaction');
    }
}

// Close edit transaction modal
function closeEditTransactionModal() {
    document.getElementById('edit-transaction-modal').style.display = 'none';
}

// Update transaction
async function updateTransaction(event) {
    event.preventDefault();
    
    const transactionId = document.getElementById('edit-trans-id').value;
    const subscriptionId = document.getElementById('edit-trans-sub-id').value;
    const date = document.getElementById('edit-trans-date').value;
    const amount = document.getElementById('edit-trans-amount').value;
    
    const data = {
        subscription_id: parseInt(subscriptionId),
        date: new Date(date).toISOString(),
        amount: parseFloat(amount)
    };
    
    try {
        const response = await fetch(`${API_BASE}/transactions/${transactionId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closeEditTransactionModal();
            
            // Reload the subscription to get updated name
            const subResponse = await fetch(`${API_BASE}/subscriptions/${subscriptionId}`);
            const sub = await subResponse.json();
            
            showTransactionsModal(subscriptionId, sub.name);
            loadSubscriptions();
            loadTotals();
            loadCharts(); // Update charts when payment history changes
            alert('Payment updated successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + (error.detail || 'Failed to update payment'));
        }
    } catch (error) {
        console.error('Error updating transaction:', error);
        alert('Failed to update payment');
    }
}

// Delete transaction
async function deleteTransaction(transactionId, subscriptionId, subscriptionName) {
    if (!confirm('Delete this payment record?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/transactions/${transactionId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            // Fetch subscription name to refresh modal
            const subResponse = await fetch(`${API_BASE}/subscriptions/${subscriptionId}`);
            const sub = await subResponse.json();
            
            showTransactionsModal(subscriptionId, sub.name);
            loadSubscriptions();
            loadTotals();
            loadCharts();
            alert('Payment deleted successfully!');
        } else {
            const error = await response.json();
            alert('Failed to delete payment: ' + (error.detail || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error deleting transaction:', error);
        alert('Failed to delete payment: ' + error.message);
    }
}


// Delete all data
async function deleteAllData() {
    const confirmation = confirm('⚠️ WARNING: This will delete ALL subscriptions, payments, and data!\n\nThis action CANNOT be undone!\n\nAre you absolutely sure?');
    if (!confirmation) return;
    
    const doubleCheck = prompt('Type "DELETE ALL" to confirm:');
    if (doubleCheck !== 'DELETE ALL') {
        alert('Deletion cancelled');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/subscriptions/all`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            alert('All data has been deleted');
            loadSubscriptions();
            loadTotals();
            loadCharts();
        } else {
            const error = await response.json();
            console.error('Delete error:', error);
            alert('Failed to delete data: ' + (error.detail || JSON.stringify(error)));
        }
    } catch (error) {
        console.error('Error deleting all data:', error);
        alert('Failed to delete data');
    }
}
