import stripe
from config.config import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request_id: int, amount_dollars: float, currency: str = "usd"):
    unit_amount = int(round(amount_dollars * 100))
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": currency,
                "product_data": {"name": f"Test Product #{request_id}"},
                "unit_amount": unit_amount,
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url="http://localhost:8000/api/payments/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url="http://localhost:8000/api/payments/cancel",
    )
    return session
