from fastapi import APIRouter
import os
import stripe
from payments.schemas import CreatePaymentRequest
from payments.service import create_checkout_session
from payments.utils import normalize_amount_to_cents


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-checkout-session")
async def checkout(data: CreatePaymentRequest):
    # Normalize the provided amount to integer cents via shared helper
    try:
        amount_cents = normalize_amount_to_cents(data.amount)
    except ValueError as ve:
        return {"error": str(ve)}

    session = create_checkout_session(data.request_id, amount_cents)

    result = {"sessionId": getattr(session, "id", None), "url": getattr(session, "url", None), "amount_sent_cents": amount_cents}

    # If configured, fetch the Stripe session to confirm recorded amount
    if os.getenv("STRIPE_SECRET_KEY"):
        try:
            s = stripe.checkout.Session.retrieve(session.id)
            result["stripe_amount_total"] = getattr(s, "amount_total", None)
            result["stripe_currency"] = getattr(s, "currency", None)
        except Exception as e:
            result["stripe_retrieve_error"] = str(e)

    return result


@router.get("/success")
async def payment_success(session_id: str):
    session = stripe.checkout.Session.retrieve(session_id)
    return {
        "message": "Payment successful",
        "session_id": session_id,
        "amount_total": session.amount_total,
        "currency": session.currency,
        "payment_status": session.payment_status,
    }


@router.get("/cancel")
async def payment_cancel():
    return {"message": "Payment cancelled by user"}
