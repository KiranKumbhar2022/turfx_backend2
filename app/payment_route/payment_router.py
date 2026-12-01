from fastapi import APIRouter, HTTPException

from app.schemas.payment_schema import (
    CreateOrderRequest,
    CreateOrderResponse,
    VerifyPaymentRequest,
    VerifyPaymentResponse,
)

from app.service.razorpay_service import (
    RAZORPAY_KEY_ID,
    create_order,
    verify_payment_signature,
)

router = APIRouter(
    prefix="/payment",
    tags=["Payment"],
)


@router.post("/create-order", status_code=201)
def create_payment_order(request: CreateOrderRequest):

    try:
        order = create_order(
            amount=request.amount,
            currency=request.currency,
        )

        return {
            "status_code": 201,
            "success": True,
            "message": "Razorpay order created successfully",
            "data": {
                "order_id": order["id"],
                "amount": order["amount"],
                "currency": order["currency"],
                "key_id": RAZORPAY_KEY_ID,
            }
        }

    except Exception as e:
        print("Create Razorpay Order Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail={
                "status_code": 500,
                "success": False,
                "message": "Unable to create Razorpay order"
            }
        )

@router.post("/verify", response_model=VerifyPaymentResponse)
def verify_payment(request: VerifyPaymentRequest):

    try:
        is_valid = verify_payment_signature(
            order_id=request.razorpay_order_id,
            payment_id=request.razorpay_payment_id,
            signature=request.razorpay_signature,
        )

        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail="Invalid payment signature",
            )

        # TODO:
        # 1. Find the matching TurfX booking.
        # 2. Ensure the booking belongs to the current user.
        # 3. Ensure the Razorpay order is associated with that booking.
        # 4. Confirm payment status/amount from Razorpay.
        # 5. Update payment & booking status in PostgreSQL.
        # 6. Avoid confirming the same payment twice.

        return VerifyPaymentResponse(
            verified=True,
            message="Payment signature verified successfully",
        )

    except HTTPException:
        raise

    except Exception as e:
        print("Payment Verification Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Unable to verify payment",
        )