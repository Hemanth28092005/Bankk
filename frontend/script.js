function toggleDisputeForm() {
    const form = document.getElementById('disputeForm');
    form.style.display = form.style.display === 'none' ? 'block' : 'none';
}

async function submitDispute() {
    const fileInput = document.getElementById('disputeFile');
    if (!fileInput.files.length) {
        showNotifications(['Please select a CSV file for dispute check.']);
        return;
    }
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    try {
        const res = await fetch(BASE_URL + '/auto-generate-disputes/', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        showOutput(data);
        showNotifications(['Auto dispute check complete.']);
    } catch (e) {
        showNotifications(['Error: ' + e]);
    }
}

async function crossVerification() {
    // For demo, use the small CSV file if available
    try {
        const response = await fetch('../upi_transactions_small (1).csv');
        const blob = await response.blob();
        const formData = new FormData();
        formData.append('file', blob, 'upi_transactions_small (1).csv');
        const res = await fetch(BASE_URL + '/cross-verify-balances/', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        showOutput(data);
        showNotifications(['Cross verification complete.']);
    } catch (e) {
        showNotifications(['Error: ' + e]);
    }
}
// Update these URLs to match your FastAPI backend endpoints/ports
const BASE_URL = "http://localhost:8000";

// Default payer info (simulate logged-in user)
const DEFAULT_PAYER_ID = '1';
const DEFAULT_PAYER_NAME = 'Steven Le';
const DEFAULT_PAYER_UPI = 'fmendez@upi';


function showOutput(data) {
    document.getElementById('output').textContent = typeof data === 'string' ? data : JSON.stringify(data, null, 2);
}

function showNotifications(notifications) {
    const notifDiv = document.getElementById('notifications');
    if (!notifications || notifications.length === 0) {
        notifDiv.textContent = '';
        return;
    }
    notifDiv.innerHTML = notifications.map(n => `<div>🔔 ${n}</div>`).join('');
}

async function pay() {
    const receiverUpiId = document.getElementById('receiverInput').value.trim();
    const amount = document.getElementById('amountInput').value.trim();
    if (!receiverUpiId) {
        showOutput('Please enter or scan a Receiver UPI ID.');
        return;
    }
    if (!amount) {
        showOutput('Please enter an amount.');
        return;
    }
    const formData = new FormData();
    formData.append('receiver_id', receiverUpiId); // treat UPI ID as receiver_id for demo
    formData.append('amount', amount);
    formData.append('payer_id', DEFAULT_PAYER_ID);
    formData.append('payer_name', DEFAULT_PAYER_NAME);
    formData.append('payer_upi_id', DEFAULT_PAYER_UPI);
    formData.append('receiver_name', 'Receiver');
    formData.append('receiver_upi_id', receiverUpiId);
    try {
        const res = await fetch(BASE_URL + '/process-payment/', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        let notifications = [];
        if (data.overpayment && data.overpayment.status === 'flagged') notifications.push('Overpayment detected!');
        if (data.refund_dispute && data.refund_dispute.status) notifications.push('Refund dispute auto-generated and sent to receiver!');
        if (data.negative_balance) notifications.push('Negative balance simulated!');
        showNotifications(notifications);
        showOutput({
            transaction: data.transaction
        });
    } catch (e) {
        showNotifications(['Error: ' + e]);
        showOutput('Error: ' + e);
    }
}

async function checkNotifications() {
    // This can be expanded to fetch notifications from backend if needed
    showNotifications(['Click Pay to check for overpayment, refund dispute, and negative balance notifications.']);
}

function pressKey(num) {
    const input = document.getElementById('amountInput');
    if (input.value.length < 8) input.value += num;
}

function clearAmount() {
    document.getElementById('amountInput').value = '';
}

function backspaceAmount() {
    const input = document.getElementById('amountInput');
    input.value = input.value.slice(0, -1);
}

function simulatePayment() {
    const amount = document.getElementById('amountInput').value;
    if (!amount) {
        showOutput("Please enter an amount to simulate payment.");
        return;
    }
    showOutput(`Simulating payment of ₹${amount}... (implement backend call if needed)`);
}

function fetchOverpayment() {
    fetch(BASE_URL + '/automatic-overpayment-detection/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchRefund() {
    fetch(BASE_URL + '/refund-auto-tracking/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchCrossVerification() {
    fetch(BASE_URL + '/cross-verification-of-balances/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchPredictiveAlerts() {
    fetch(BASE_URL + '/predictive-alerts/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchNegativeBalance() {
    fetch(BASE_URL + '/negative-balance-simulation/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchUnusualSpending() {
    fetch(BASE_URL + '/real-time-unusual-spending-alerts/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}

function fetchReceipt() {
    fetch(BASE_URL + '/transaction-receipt/')
        .then(res => res.json())
        .then(showOutput)
        .catch(e => showOutput('Error: ' + e));
}
