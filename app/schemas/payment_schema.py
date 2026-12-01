from pydantic import BaseModel, Field


class CreateOrderRequest(BaseModel):
    amount: int = Field(gt=0, description="Amount in paise")
    currency: str = "INR"


class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class CreateOrderResponse(BaseModel):
    order_id: str
    amount: int
    currency: str
    key_id: str


class VerifyPaymentResponse(BaseModel):
    verified: bool
    message: str