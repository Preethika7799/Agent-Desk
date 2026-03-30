from __future__ import annotations

import os
from dataclasses import asdict, dataclass

import stripe

from agentdesk.config import get_settings
from agentdesk.exceptions import ToolError


@dataclass
class BalanceInfo:
    patient_id: str
    outstanding_cents: int
    currency: str


_LEDGER: dict[str, int] = {"u123": 150000, "u456": 20000, "u789": 5000}


def _init_stripe() -> None:
    key = os.environ.get("STRIPE_SECRET_KEY")
    if not key:
        raise ToolError("STRIPE_SECRET_KEY is not set")
    stripe.api_key = key


def lookup_balance(patient_id: str) -> dict:
    cents = _LEDGER.get(patient_id, 0)
    return asdict(BalanceInfo(patient_id=patient_id, outstanding_cents=cents, currency=get_settings().tools.stripe_currency))


def create_payment_link(patient_id: str, amount_cents: int) -> dict:
    _init_stripe()
    settings = get_settings()
    try:
        product = stripe.Product.create(name=f"Balance payment {patient_id}")
        price = stripe.Price.create(unit_amount=amount_cents, currency=settings.tools.stripe_currency, product=product.id)
        link = stripe.PaymentLink.create(line_items=[{"price": price.id, "quantity": 1}])
    except Exception as exc:
        raise ToolError(f"Stripe payment link creation failed: {exc}") from exc
    return {"url": link.url, "payment_link_id": link.id, "amount_cents": amount_cents}


def check_payment_status(payment_link_id: str) -> dict:
    _init_stripe()
    try:
        link = stripe.PaymentLink.retrieve(payment_link_id)
    except Exception as exc:
        raise ToolError(f"Stripe payment status failed: {exc}") from exc
    return {"payment_link_id": payment_link_id, "active": bool(link.active), "status": "pending" if link.active else "closed"}


def create_payment_plan(patient_id: str, total_cents: int, installments: int) -> dict:
    if installments <= 0:
        raise ToolError("installments must be > 0")
    amount_each = total_cents // installments
    return {"patient_id": patient_id, "total_cents": total_cents, "installments": installments, "installment_cents": amount_each}
