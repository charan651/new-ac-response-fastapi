# Backup of payments/service.py
import stripe
from config.config import STRIPE_SECRET_KEY

stripe.api_key = STRIPE_SECRET_KEY


def create_checkout_session(request_id: int, amount: int):
    """Create a Stripe Checkout Session.

    In development (when `STRIPE_SECRET_KEY` is not configured), return
    a safe fake session object so tests and Postman can exercise the
    flow without calling the Stripe API.
    """
    if not STRIPE_SECRET_KEY:
        # Return a lightweight fake session object with `.id` and `.url`
        from types import SimpleNamespace

        fake_id = f"cs_test_fake_{request_id}"
        fake_url = f"https://example.local/checkout/{fake_id}"
        return SimpleNamespace(id=fake_id, url=fake_url)

    # Production path: call Stripe
    return stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": "Test Product"},
                "unit_amount": amount,
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url="http://localhost:8000/payments/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url="http://localhost:8000/payments/cancel",
        metadata={"request_id": request_id},
    )
