from decimal import Decimal
from datetime import datetime, timezone
import uuid

from botocore.exceptions import ClientError

from services.dynamodb_service import (
    get_user,
    create_user,
    get_transactions,
    deposit_balance,
    withdraw_balance,
    transfer_balances
)

from services.sns_service import send_suspicious_alert


# Transactions equal to or above this amount trigger an SNS alert
SUSPICIOUS_AMOUNT_THRESHOLD = Decimal("5000.00")


def register_user(name, email, password_hash):
    user = {
        "email": email,
        "name": name,
        "password": password_hash,
        "balance": Decimal("1000.00")
    }

    create_user(user)
    return user


def authenticate_user(email, password, check_password_hash):
    user = get_user(email)

    if user and check_password_hash(user["password"], password):
        return user

    return None


def deposit_money(email, amount):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if not get_user(email):
        raise ValueError("User not found.")

    transaction = {
        "transaction_id": str(uuid.uuid4()),
        "email": email,
        "type": "Deposit",
        "amount": amount,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    deposit_balance(email, amount, transaction)

    # Send SNS alert for large deposits
    if amount >= SUSPICIOUS_AMOUNT_THRESHOLD:
        send_suspicious_alert(email, "Deposit", amount)

    user = get_user(email)
    return user["balance"]


def withdraw_money(email, amount):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if not get_user(email):
        raise ValueError("User not found.")

    transaction = {
        "transaction_id": str(uuid.uuid4()),
        "email": email,
        "type": "Withdrawal",
        "amount": amount,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    try:
        withdraw_balance(email, amount, transaction)

    except ClientError as error:
        if error.response["Error"]["Code"] == "TransactionCanceledException":
            raise ValueError("Insufficient balance.")
        raise

    # Send SNS alert for large withdrawals
    if amount >= SUSPICIOUS_AMOUNT_THRESHOLD:
        send_suspicious_alert(email, "Withdrawal", amount)

    user = get_user(email)
    return user["balance"]


def transfer_money(sender_email, recipient_email, amount):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if sender_email == recipient_email:
        raise ValueError("You cannot transfer money to yourself.")

    sender = get_user(sender_email)
    recipient = get_user(recipient_email)

    if not sender or not recipient:
        raise ValueError("Account not found.")

    transaction_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()

    sender_transaction = {
        "transaction_id": transaction_id + "-S",
        "email": sender_email,
        "type": "Transfer Sent",
        "amount": amount,
        "recipient": recipient_email,
        "timestamp": timestamp
    }

    recipient_transaction = {
        "transaction_id": transaction_id + "-R",
        "email": recipient_email,
        "type": "Transfer Received",
        "amount": amount,
        "sender": sender_email,
        "timestamp": timestamp
    }

    try:
        transfer_balances(
            sender_email,
            recipient_email,
            amount,
            sender_transaction,
            recipient_transaction
        )

    except ClientError as error:
        if error.response["Error"]["Code"] == "TransactionCanceledException":
            raise ValueError(
                "Transfer failed. Check your balance and try again."
            )
        raise

    # Send SNS alert for large transfers
    if amount >= SUSPICIOUS_AMOUNT_THRESHOLD:
        send_suspicious_alert(
            sender_email,
            "Transfer Sent",
            amount
        )

    updated_sender = get_user(sender_email)
    return updated_sender["balance"]


def get_account_details(email):
    return get_user(email)


def get_account_transactions(email):
    return get_transactions(email)
