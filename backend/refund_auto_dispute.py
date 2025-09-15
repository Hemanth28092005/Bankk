import csv
from datetime import datetime, timedelta
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import io

app = FastAPI()

@app.post("/auto-generate-disputes/")
async def auto_generate_disputes_api(file: UploadFile = File(...)):
    contents = await file.read()
    results = []
    today = datetime.now().date()
    csvfile = io.StringIO(contents.decode("utf-8"))
    reader = csv.DictReader(csvfile)
    for row in reader:
        txn_date = datetime.strptime(row['transaction_date'], '%Y-%m-%d').date()
        refund_pending = row['refund_status'].lower() != 'completed'
        days_since = (today - txn_date).days
        dispute_generated = refund_pending and days_since > 3
        dispute_message = None
        if dispute_generated:
            dispute_message = f"Dispute auto-generated and sent to receiver (ID: {row.get('receiver_id', 'N/A')}) for transaction {row.get('transaction_id', '')} due to refund pending for more than 3 days."
        results.append({
            'transaction_id': row.get('transaction_id', ''),
            'refund_status': row['refund_status'],
            'transaction_date': row['transaction_date'],
            'dispute_generated': dispute_generated,
            'receiver_id': row.get('receiver_id', ''),
            'dispute_message': dispute_message
        })
    return JSONResponse(content=results)
