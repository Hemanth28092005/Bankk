from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse
from transaction_update import process_payment as process_payment_logic
from cross_verification import cross_verify_balances as cross_verify_balances_logic
from overpayment_negative_balance import detect_overpayments_and_negatives as overpayment_negative_logic
from refund_auto_dispute import auto_generate_disputes_api as refund_dispute_logic

app = FastAPI()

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
    # Call the main payment logic
    payment_response = await process_payment_logic(
        receiver_id=receiver_id,
        amount=amount,
        payer_id=payer_id,
        payer_name=payer_name,
        payer_upi_id=payer_upi_id,
        receiver_name=receiver_name,
        receiver_upi_id=receiver_upi_id
    )
    # You can call other feature logics here if needed and merge their results
    return payment_response
