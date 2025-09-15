
import csv
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import io

app = FastAPI()

@app.post("/cross-verify-balances/")
async def cross_verify_balances_api(file: UploadFile = File(...)):
    contents = await file.read()
    results = []
    csvfile = io.StringIO(contents.decode("utf-8"))
    reader = csv.DictReader(csvfile)
    for row in reader:
        balances = [float(row.get(col, 0)) for col in ['bank_balance', 'sms_balance', 'passbook_balance'] if col in row]
        mismatch = len(set(balances)) > 1 if balances else False
        results.append({
            'transaction_id': row.get('transaction_id', ''),
            'bank_balance': row.get('bank_balance', ''),
            'sms_balance': row.get('sms_balance', ''),
            'passbook_balance': row.get('passbook_balance', ''),
            'mismatch': mismatch
        })
    return JSONResponse(content=results)
