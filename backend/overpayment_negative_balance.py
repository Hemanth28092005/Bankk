import csv
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import io

app = FastAPI()

@app.post("/detect-overpayments/")
async def detect_overpayments_and_negatives(file: UploadFile = File(...)):
    contents = await file.read()
    results = []
    csvfile = io.StringIO(contents.decode("utf-8"))
    reader = csv.DictReader(csvfile)
    for row in reader:
        overpayment = float(row['actual_amount']) > float(row['expected_amount'])
        negative_balance = float(row['balance_after']) < 0
        results.append({
            'transaction_id': row['transaction_id'],
            'merchant_name': row['merchant_name'],
            'actual_amount': row['actual_amount'],
            'expected_amount': row['expected_amount'],
            'balance_before': row['balance_before'],
            'balance_after': row['balance_after'],
            'overpayment': overpayment,
            'negative_balance': negative_balance
        })
    return JSONResponse(content=results)
