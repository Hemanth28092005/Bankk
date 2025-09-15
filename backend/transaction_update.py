# Endpoint to get payer account info and generate CSV
@app.get('/account-info/')
async def account_info(payer_id: str = '1'):
    # Read all transactions for this payer
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        rows = list(csv.DictReader(csvfile))
    payer_rows = [r for r in rows if r.get('payer_id') == payer_id]
    if not payer_rows:
        return JSONResponse(content={"error": "No transactions found for this payer."}, status_code=404)
    # Get latest transaction for balance
    latest = payer_rows[-1]
    account_info = {
        'payer_id': payer_id,
        'payer_name': latest.get('payer_name', ''),
        'payer_upi_id': latest.get('payer_upi_id', ''),
        'balance': latest.get('payer_balance_after', ''),
        'last_transaction': latest
    }
    # Write to CSV
    csv_out_path = f"account_info_{payer_id}.csv"
    with open(csv_out_path, 'w', newline='', encoding='utf-8') as outcsv:
        writer = csv.DictWriter(outcsv, fieldnames=account_info.keys())
        writer.writeheader()
        writer.writerow(account_info)
    return JSONResponse(content=account_info)

import csv
import uuid
from datetime import datetime
from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse

app = FastAPI()
# Endpoint to get payer account info and generate CSV
@app.get('/account-info/')
async def account_info(payer_id: str = '1'):
    # Read all transactions for this payer
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        rows = list(csv.DictReader(csvfile))
    payer_rows = [r for r in rows if r.get('payer_id') == payer_id]
    if not payer_rows:
        return JSONResponse(content={"error": "No transactions found for this payer."}, status_code=404)
    # Get latest transaction for balance
    latest = payer_rows[-1]
    account_info = {
        'payer_id': payer_id,
        'payer_name': latest.get('payer_name', ''),
        'payer_upi_id': latest.get('payer_upi_id', ''),
        'balance': latest.get('payer_balance_after', ''),
        'last_transaction': latest
    }
    # Write to CSV
    csv_out_path = f"account_info_{payer_id}.csv"
    with open(csv_out_path, 'w', newline='', encoding='utf-8') as outcsv:
        writer = csv.DictWriter(outcsv, fieldnames=account_info.keys())
        writer.writeheader()
        writer.writerow(account_info)
    return JSONResponse(content=account_info)

# Unified UPI processing endpoint
@app.post('/process-payment/')
async def process_payment(
    receiver_id: str = Form(...),
    amount: float = Form(...),
    payer_id: str = Form('1'),
    payer_name: str = Form('Steven Le'),
    payer_upi_id: str = Form('fmendez@upi'),
    receiver_name: str = Form('New Receiver'),
    receiver_upi_id: str = Form('new@upi')
):
    # --- Transaction logic (same as add-transaction) ---
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        rows = list(csv.DictReader(csvfile))
        fieldnames = rows[0].keys() if rows else []

    payer_balance = None
    receiver_balance = None
    for row in reversed(rows):
        if row['payer_id'] == payer_id and payer_balance is None:
            payer_balance = float(row['payer_balance_after'])
        if row['receiver_id'] == receiver_id and receiver_balance is None:
            receiver_balance = float(row['receiver_balance_after'])
        if payer_balance is not None and receiver_balance is not None:
            break
    if payer_balance is None:
        payer_balance = 20000.0
    if receiver_balance is None:
        receiver_balance = 20000.0

    # Always use the payer_id from the input for every transaction
    new_row = {
        'transaction_id': get_next_transaction_id(),
        'utr_number': str(uuid.uuid4()),
        'date': datetime.now().strftime('%Y-%m-%d'),
        'time': datetime.now().isoformat(),
        'category': 'Demo',
        'purpose_notes': 'Demo transaction',
        'status': 'Success',
        'amount': str(amount),
        'expected_amount': str(amount),
        'payer_id': payer_id,  # Always from input
        'payer_name': payer_name,
        'payer_upi_id': payer_upi_id,
        'payer_balance_before': str(payer_balance),
        'payer_balance_after': str(payer_balance - amount),
        'receiver_id': receiver_id,
        'receiver_name': receiver_name,
        'receiver_upi_id': receiver_upi_id,
        'receiver_balance_before': str(receiver_balance),
        'receiver_balance_after': str(receiver_balance + amount),
    }
    for key in fieldnames:
        if key not in new_row:
            new_row[key] = ''
    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writerow(new_row)

    # --- Overpayment detection (simple: check for duplicate amount to same receiver today) ---
    today = datetime.now().strftime('%Y-%m-%d')
    duplicate_txns = [r for r in rows if r['receiver_id'] == receiver_id and r['amount'] == str(amount) and r['date'] == today]
    overpayment_status = 'flagged' if len(duplicate_txns) > 0 else 'ok'

    # --- Negative balance simulation ---
    negative_balance = (payer_balance - amount) < 0

    # --- Refund auto-dispute (auto check for this receiver, no file upload needed) ---
    refund_dispute = False
    refund_dispute_message = None
    for r in rows:
        if r.get('receiver_id') == receiver_id and r.get('refund_status', '').lower() != 'completed':
            try:
                txn_date = datetime.strptime(r['date'], '%Y-%m-%d')
                if (datetime.now() - txn_date).days > 3:
                    refund_dispute = True
                    refund_dispute_message = f"Dispute auto-generated and sent to receiver (ID: {receiver_id}) for transaction {r.get('transaction_id', '')} due to refund pending for more than 3 days."
                    # Write the message to a CSV for later display
                    with open('dispute_messages.csv', 'a', newline='', encoding='utf-8') as msgfile:
                        import csv as _csv
                        writer = _csv.DictWriter(msgfile, fieldnames=['receiver_id', 'transaction_id', 'message'])
                        if msgfile.tell() == 0:
                            writer.writeheader()
                        writer.writerow({'receiver_id': receiver_id, 'transaction_id': r.get('transaction_id', ''), 'message': refund_dispute_message})
                    break
            except Exception:
                continue
# Endpoint to get all dispute messages
@app.get('/dispute-messages/')
async def get_dispute_messages():
    import os
    if not os.path.exists('dispute_messages.csv'):
        return JSONResponse(content=[])
    with open('dispute_messages.csv', newline='', encoding='utf-8') as msgfile:
        reader = csv.DictReader(msgfile)
        messages = list(reader)
    return JSONResponse(content=messages)

    # --- Response ---
    response = {
        'transaction': new_row,
        'overpayment': {
            'status': overpayment_status,
            'duplicates_today': [
                {'transaction_id': r['transaction_id'], 'amount': r['amount'], 'date': r['date']}
                for r in duplicate_txns
            ]
        },
        'negative_balance': negative_balance,
        'refund_dispute': {
            'status': refund_dispute,
            'message': refund_dispute_message
        }
    }
    return JSONResponse(content=response)
import csv
import uuid
from datetime import datetime
from fastapi import FastAPI, Form

from fastapi.responses import JSONResponse

app = FastAPI()


# Automatic Overpayment Detection
@app.get('/automatic-overpayment-detection/')
async def automatic_overpayment_detection():
    response = {
        "status": "flagged",  # or "ok"
        "details": {
            "expected_amount": 1000,
            "actual_amount": 2000,
            "duplicate_transactions": [
                {"transaction_id": "123", "amount": 1000, "date": "2025-09-10"},
                {"transaction_id": "124", "amount": 1000, "date": "2025-09-10"}
            ]
        }
    }
    return JSONResponse(content=response)

# Refund Auto-Tracking + Auto-Dispute Generation
@app.get('/refund-auto-tracking/')
async def refund_auto_tracking():
    response = {
        "status": "dispute_raised",  # or "pending"
        "details": {
            "refund_amount": 500,
            "refund_date": "2025-09-12",
            "dispute_id": "D-001"
        }
    }
    return JSONResponse(content=response)

# Cross Verification of Balances
@app.get('/cross-verification-of-balances/')
async def cross_verification_of_balances():
    response = {
        "status": "mismatch",  # or "verified"
        "details": {
            "upi_app_balance": 15000,
            "sms_balance": 14800,
            "passbook_balance": 15000
        }
    }
    return JSONResponse(content=response)

# Predictive Alerts (AI-Powered)
@app.get('/predictive-alerts/')
async def predictive_alerts():
    response = [
        {"message": "Your monthly Netflix ₹499 payment is due tomorrow."},
        {"message": "Your daily food spend is 2× higher than usual."}
    ]
    return JSONResponse(content=response)

# Negative Balance Simulation
@app.get('/negative-balance-simulation/')
async def negative_balance_simulation():
    response = {
        "status": "simulated",  # or "not_allowed"
        "details": {
            "simulated_balance": -500
        }
    }
    return JSONResponse(content=response)

# Real-Time Unusual Spending Alerts
@app.get('/real-time-unusual-spending-alerts/')
async def real_time_unusual_spending_alerts():
    response = [
        {"message": "Your payment to Nandini is 40% higher than average this month."}
    ]
    return JSONResponse(content=response)

# Transaction Receipt Generation
@app.get('/transaction-receipt/')
async def transaction_receipt():
    response = {
        "receipt_url": "https://example.com/receipt/123.pdf"
    }
    return JSONResponse(content=response)

CSV_PATH = '../upi_transactions_small (1).csv'

app = FastAPI()

def get_next_transaction_id():
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        ids = [int(row['transaction_id']) for row in reader if row['transaction_id'].isdigit()]
        return str(max(ids) + 1) if ids else '1'

@app.post('/add-transaction/')
async def add_transaction(
    receiver_id: str = Form(...),
    amount: float = Form(...),
    payer_id: str = Form('1'),
    payer_name: str = Form('Steven Le'),
    payer_upi_id: str = Form('fmendez@upi'),
    receiver_name: str = Form('New Receiver'),
    receiver_upi_id: str = Form('new@upi')
):
    # Read all rows
    with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
        rows = list(csv.DictReader(csvfile))
        fieldnames = rows[0].keys() if rows else []

    # Get payer and receiver balances from last transaction
    payer_balance = None
    receiver_balance = None
    for row in reversed(rows):
        if row['payer_id'] == payer_id and payer_balance is None:
            payer_balance = float(row['payer_balance_after'])
        if row['receiver_id'] == receiver_id and receiver_balance is None:
            receiver_balance = float(row['receiver_balance_after'])
        if payer_balance is not None and receiver_balance is not None:
            break
    if payer_balance is None:
        payer_balance = 20000.0  # default
    if receiver_balance is None:
        receiver_balance = 20000.0  # default

    # Prepare new transaction
    new_row = {
        'transaction_id': get_next_transaction_id(),
        'utr_number': str(uuid.uuid4()),
        'date': datetime.now().strftime('%Y-%m-%d'),
        'time': datetime.now().isoformat(),
        'category': 'Demo',
        'purpose_notes': 'Demo transaction',
        'status': 'Success',
        'amount': str(amount),
        'expected_amount': str(amount),
        'payer_id': payer_id,
        'payer_name': payer_name,
        'payer_upi_id': payer_upi_id,
        'payer_balance_before': str(payer_balance),
        'payer_balance_after': str(payer_balance - amount),
        'receiver_id': receiver_id,
        'receiver_name': receiver_name,
        'receiver_upi_id': receiver_upi_id,
        'receiver_balance_before': str(receiver_balance),
        'receiver_balance_after': str(receiver_balance + amount),
        # ...other fields...
    }
    # Fill missing fields with empty string
    for key in fieldnames:
        if key not in new_row:
            new_row[key] = ''
    # Write back to CSV
    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writerow(new_row)
    return JSONResponse(content={"message": "Transaction added successfully", "transaction": new_row})
