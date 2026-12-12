from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash
from decimal import Decimal, InvalidOperation
from botocore.exceptions import ClientError
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import os
import re
from config import SECRET_KEY

from services.banking_service import (
    register_user,
    authenticate_user,
    deposit_money,
    withdraw_money,
    transfer_money,
    get_account_details,
    get_account_transactions
)


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", SECRET_KEY)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
csrf = CSRFProtect(app)
print("CloudBank Analytics started!")
print("DynamoDB storage enabled.")


# VALIDATE AMOUNT
def get_amount(value):
    try:
        amount = Decimal(value)

        if not amount.is_finite():
            return None

        if amount <= 0:
            return None

        if amount > Decimal("100000"):
            return None

        if amount != amount.quantize(Decimal("0.01")):
            return None

        return amount

    except (InvalidOperation, ValueError, TypeError):
        return None

# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# CUSTOMER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Validate name
        if len(name) < 2 or len(name) > 60:
            flash("Name must be between 2 and 60 characters.")
            return redirect(url_for("register"))

        # Validate email
        if len(email) > 254 or not re.match(
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
            email
        ):
            flash("Please enter a valid email address.")
            return redirect(url_for("register"))

        # Validate password
        if len(password) < 8 or len(password) > 128:
            flash("Password must be between 8 and 128 characters.")
            return redirect(url_for("register"))

        try:
            register_user(
                name,
                email,
                generate_password_hash(password)
            )

            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except ClientError as error:

            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                flash("Email already registered. Please login.")
                return redirect(url_for("login"))

            raise

    return render_template("register.html")

# CUSTOMER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        session.clear()

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = authenticate_user(
            email,
            password,
            lambda stored, entered: __import__(
                "werkzeug.security",
                fromlist=["check_password_hash"]
            ).check_password_hash(stored, entered)
        )

        if user:

            session["email"] = email
            session["name"] = user["name"]

            print("Login successful:", email)

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# CUSTOMER DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "email" not in session:
        return redirect(url_for("login"))

    email = session["email"]

    user = get_account_details(email)

    if not user:
        session.clear()
        flash("Please login again.")
        return redirect(url_for("login"))

    transactions = get_account_transactions(email)

    for transaction in transactions:
        timestamp = transaction.get("timestamp")

        if timestamp:
            dt = datetime.fromisoformat(timestamp)
            dt = dt.astimezone(ZoneInfo("Asia/Kolkata"))

            transaction["display_date"] = dt.strftime("%d-%m-%Y")
            transaction["display_time"] = dt.strftime("%I:%M:%S %p")

    transactions.sort(
        key=lambda item: item.get("timestamp", ""),
        reverse=True
    )

    return render_template(
        "dashboard.html",
        name=user["name"],
        balance=user["balance"],
        transactions=transactions
    )



# DEPOSIT MONEY
@app.route("/deposit", methods=["POST"])
def deposit():

    if "email" not in session:
        return redirect(url_for("login"))

    amount = get_amount(request.form.get("amount", ""))

    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid deposit amount.")
        return redirect(url_for("dashboard"))

    try:
        deposit_money(session["email"], amount)
        flash("Deposit successful!")

    except ValueError as error:
        flash(str(error))

    return redirect(url_for("dashboard"))


# WITHDRAW MONEY
@app.route("/withdraw", methods=["POST"])
def withdraw():

    if "email" not in session:
        return redirect(url_for("login"))

    amount = get_amount(request.form.get("amount", ""))

    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid withdrawal amount.")
        return redirect(url_for("dashboard"))

    try:
        withdraw_money(session["email"], amount)
        flash("Withdrawal successful!")

    except ValueError as error:
        flash(str(error))

    return redirect(url_for("dashboard"))


# TRANSFER MONEY
@app.route("/transfer", methods=["POST"])
def transfer():

    if "email" not in session:
        return redirect(url_for("login"))

    sender_email = session["email"]

    recipient_email = request.form.get(
        "recipient_email", ""
    ).strip().lower()

    amount = get_amount(request.form.get("amount", ""))

    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid transfer amount.")
        return redirect(url_for("dashboard"))

    if not recipient_email or not re.match(
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
        recipient_email
    ):
        flash("Please enter a valid recipient email address.")
        return redirect(url_for("dashboard"))

    if recipient_email == sender_email:
        flash("You cannot transfer money to your own account.")
        return redirect(url_for("dashboard"))

    try:
        transfer_money(
            sender_email,
            recipient_email,
            amount
        )

        flash("Money transferred successfully!")

    except ValueError as error:
        flash(str(error))

    except ClientError:
        app.logger.exception("DynamoDB error during money transfer")
        flash("Transfer failed due to a banking service error. Please try again.")

    except Exception:
        app.logger.exception("Unexpected error during money transfer")
        flash("Transfer failed. Please try again later.")

    return redirect(url_for("dashboard"))

# BANKING ANALYTICS
@app.route("/analytics")
def analytics():

    if "email" not in session:
        return redirect(url_for("login"))

    transactions = get_account_transactions(session["email"])

    total_deposits = Decimal("0.00")
    total_withdrawals = Decimal("0.00")
    total_transfers_sent = Decimal("0.00")
    total_transfers_received = Decimal("0.00")

    for transaction in transactions:
        amount = Decimal(str(transaction.get("amount", "0")))
        transaction_type = transaction.get("type", "")

        if transaction_type == "Deposit":
            total_deposits += amount

        elif transaction_type == "Withdrawal":
            total_withdrawals += amount

        elif transaction_type == "Transfer Sent":
            total_transfers_sent += amount

        elif transaction_type == "Transfer Received":
            total_transfers_received += amount

    transactions.sort(
        key=lambda item: item.get("timestamp", ""),
        reverse=True
    )

    return render_template(
        "analytics.html",
        name=session.get("name", "Customer"),
        total_deposits=total_deposits,
        total_withdrawals=total_withdrawals,
        total_transfers_sent=total_transfers_sent,
        total_transfers_received=total_transfers_received,
        transaction_count=len(transactions),
        transactions=transactions,
        chart_data={
            "deposits": float(total_deposits),
            "withdrawals": float(total_withdrawals),
            "transfers_sent": float(total_transfers_sent),
            "transfers_received": float(total_transfers_received)
        }
    )


# CUSTOMER LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    flash("You have logged out successfully.")

    return redirect(url_for("login"))


# HEALTH CHECK
@app.route("/health")
def health():

    return {
        "status": "CloudBank Analytics is running!",
        "storage": "Amazon DynamoDB"
    }

# GLOBAL ERROR HANDLER
@app.errorhandler(500)
def internal_server_error(error):

    app.logger.error("Internal server error: %s", error)

    return """
    <html>
        <head>
            <title>CloudBank - Server Error</title>
        </head>
        <body style="font-family: Arial; text-align: center; padding: 50px;">
            <h1>Something went wrong!</h1>
            <p>We're unable to process your request right now.</p>
            <p>Please try again later.</p>
            <a href="/">Return to Home</a>
        </body>
    </html>
    """, 500

# RUN APPLICATION
if __name__ == "__main__":

    app.run(debug=False)
