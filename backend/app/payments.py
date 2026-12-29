import stripe
from app.config import STRIPE_SECRET_KEY
from app.models import Order
stripe.api_key=STRIPE_SECRET_KEY
def cobrar_pedido(order:Order)->str:
    try:
        intent = stripe.PaymentIntent.create(
            amount=order.total_cents,
            currency="eur",
            description=f"Order {order.id}",
            metadata={"order_id": order.id}, #type:ignore
            receipt_email=order.customer_email,
            payment_method="pm_card_visa",        # tarjeta de prueba (4242...)
            confirm=True,
            automatic_payment_methods={"enabled": True, "allow_redirects": "never"},
        )
    except stripe.CardError as e:
        raise
    return intent.id