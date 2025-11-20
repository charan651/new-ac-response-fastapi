from fastapi import APIRouter, HTTPException
from payments.schemas import CreatePaymentRequest
from payments.service import create_checkout_session
import stripe
from config.config import settings
from config.supabase_client import supabase

router = APIRouter(prefix="/payments", tags=["Payments"])
stripe.api_key = settings.STRIPE_SECRET_KEY

@router.post("/create-checkout-session")
async def create_session_endpoint(data: CreatePaymentRequest):
    try:
        session = create_checkout_session(data.request_id, data.amount)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stripe error: {e}")

    return {
        "sessionId": session.id,
        "url": session.url,
        "amount_sent": data.amount,
        "unit_amount_used": session.amount_total / 100 if getattr(session, "amount_total", None) else None
    }

@router.get("/success")
async def payment_success(session_id: str):
    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid session_id: {e}")

    amount = (session.get("amount_total") or 0) / 100.0
    record = {
        "request_id": None,
        "amount": amount,
        "payment_method": "card",
        "payment_status": session.get("payment_status"),
        "stripe_session_id": session.get("id"),
        "failure_message": None,
        "payment_intent_id": session.get("payment_intent"),
    }

    try:
        supabase.from_("payments").upsert(record, on_conflict="stripe_session_id").execute()
    except Exception:
        try:
            supabase.table("payments").upsert(record, on_conflict="stripe_session_id").execute()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Supabase upsert failed: {e}")

    return {
        "message": "Payment successful and recorded",
        "session_id": session_id,
        "amount_total": amount,
        "currency": session.get("currency"),
        "payment_status": session.get("payment_status"),
    }

@router.get("/cancel")
async def payment_cancel():
    return {"message": "Payment cancelled by the user"}
