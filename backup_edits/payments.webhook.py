from fastapi import APIRouter, Header, Request, HTTPException
import json
import os
import traceback
import stripe
from config.config import STRIPE_WEBHOOK_SECRET, SUPABASE_URL, SUPABASE_KEY
from config.supabase_client import supabase
from payments.utils import normalize_amount_to_cents

router = APIRouter(prefix="/payments", tags=["Stripe Webhook"])


@router.post("/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    payload = await request.body()

    # Parse and verify event: verify when we have both secret+signature, else accept JSON (dev)
    try:
        if STRIPE_WEBHOOK_SECRET and stripe_signature:
            event = stripe.Webhook.construct_event(payload, stripe_signature, STRIPE_WEBHOOK_SECRET)
            try:
                event = event if isinstance(event, dict) else json.loads(json.dumps(event, default=lambda o: getattr(o, "__dict__", str(o))))
            except Exception:
                event = {"type": getattr(event, "type", None), "data": getattr(event, "data", None)}
        else:
            event = json.loads(payload)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid signature or webhook data")

    # Only handle checkout.session.completed here
    try:
        if event.get("type") == "checkout.session.completed":
            data = event.get("data") or {}
            session = data.get("object") if isinstance(data, dict) else None
            if not session:
                session = event.get("object") or {}

            # Try to normalize amount using shared helper; fall back to None
            amount_raw = session.get("amount_total") or (session.get("metadata") or {}).get("amount")
            amount_cents = None
            try:
                amount_cents = normalize_amount_to_cents(amount_raw) if amount_raw is not None else None
            except Exception:
                # Ignore parse errors here; store raw session for manual inspection
                amount_cents = None

            record = {
                "session_id": session.get("id"),
                "payment_intent": session.get("payment_intent"),
                "amount_total": amount_cents,
                "currency": session.get("currency"),
                "payment_status": session.get("payment_status"),
                "customer_email": (session.get("customer_details") or {}).get("email"),
                "raw": json.dumps(session),
            }

            # Write to Supabase if configured; make failures non-fatal for dev
            if SUPABASE_URL and SUPABASE_KEY:
                try:
                    res = supabase.table("payments").insert(record).execute()
                    if getattr(res, "error", None):
                        try:
                            supabase.table("payments").update(record).eq("session_id", record["session_id"]).execute()
                        except Exception as ue:
                            print("Supabase update error:", ue, flush=True)
                except Exception as e:
                    print("Supabase write error:", e, flush=True)

    except Exception as exc:
        tb = traceback.format_exc()
        print(f"Webhook handler error: {exc}\n{tb}", flush=True)
        if os.getenv("DEBUG") == "1":
            raise HTTPException(status_code=500, detail=f"Internal error: {exc}\n{tb}")
        raise HTTPException(status_code=500, detail="Internal error")

    return {"status": "received"}
