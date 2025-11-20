import stripe
from fastapi import APIRouter, Request, HTTPException
from config.config import settings
from config.supabase_client import supabase

router = APIRouter()
stripe.api_key = settings.STRIPE_SECRET_KEY
WEBHOOK_SECRET = settings.STRIPE_WEBHOOK_SECRET

@router.post("/payments/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(payload=payload, sig_header=sig_header, secret=WEBHOOK_SECRET)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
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

    return {"received": True}
