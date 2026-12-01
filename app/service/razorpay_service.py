import os
import hmac
import hashlib

import razorpay
from dotenv import load_dotenv

load_dotenv()

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
    raise RuntimeError("Razorpay credentials are missing from environment variables")

client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
)


def create_order(amount: int, currency: str = "INR"):
    """Amount must be provided in paise."""
    return client.order.create({
        "amount": amount,
        "currency": currency,
        "receipt": None,
    })


def verify_payment_signature(
    order_id: str,
    payment_id: str,
    signature: str,
) -> bool:
    message = f"{order_id}|{payment_id}"

    generated_signature = hmac.new(
        RAZORPAY_KEY_SECRET.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(generated_signature, signature)