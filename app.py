from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from decimal import Decimal, InvalidOperation
import os
import uuid

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "temporary-development-key")

# Temporary storage (will be replaced with AWS DynamoDB)
users = {}
balances = {}
transactions = {}

print("CloudBank Analytics started!")
print("Temporary storage initialized.")


# Validate amount
def get_amount(value):
    try:
        amount = Decimal(value).quantize(Decimal("0.01"))
        if not amount.is_finite():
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

        if not name or not email or len(password) < 8:
            flash("Please enter valid registration details.")
            return redirect(url_for("register"))

        if email in users:
            flash("Email already registered. Please login.")
            return redirect(url_for("login"))

        users[email] = {
            "name": name,
            "password": generate_password_hash(password)
        }

        balances[email] = Decimal("1000.00")
        transactions[email] = []

        print("Registration successful:", email)
        print("Registered users:", list(users.keys()))

        flash("Registration successful! Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")


# CUSTOMER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        session.clear()

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = users.get(email)

        if user and check_password_hash(user["password"], password):

            session["email"] = email
            session["name"] = user["name"]

            print("Login successful:", email)
            if user and check_password_hash(user["password"], password):
                session["email"] = email
                session["name"] = user["name"]
                
                print("Login successful:", email)
                print("Logged-in customer name:", user["name"])

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# CUSTOMER DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "email" not in session:
        return redirect(url_for("login"))

    email = session["email"]

    if email not in users:
        session.clear()
        flash("Please login again.")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=users[email]["name"],
        balance=balances[email],
        transactions=transactions[email]
    )


# DEPOSIT MONEY
@app.route("/deposit", methods=["POST"])
def deposit():

    if "email" not in session:
        return redirect(url_for("login"))

    email = session["email"]
    amount = get_amount(request.form.get("amount", ""))

    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid deposit amount.")
        return redirect(url_for("dashboard"))

    balances[email] += amount

    transactions[email].append({
        "id": str(uuid.uuid4()),
        "type": "Deposit",
        "amount": amount
    })

    flash("Deposit successful!")
    return redirect(url_for("dashboard"))


# WITHDRAW MONEY
@app.route("/withdraw", methods=["POST"])
def withdraw():

    if "email" not in session:
        return redirect(url_for("login"))

    email = session["email"]
    amount = get_amount(request.form.get("amount", ""))

    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid withdrawal amount.")
        return redirect(url_for("dashboard"))

    if amount > balances[email]:
        flash("Insufficient balance.")
        return redirect(url_for("dashboard"))

    balances[email] -= amount

    transactions[email].append({
        "id": str(uuid.uuid4()),
        "type": "Withdrawal",
        "amount": amount
    })

    flash("Withdrawal successful!")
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

    # Validate amount
    if amount is None or amount <= 0 or amount > Decimal("100000"):
        flash("Enter a valid transfer amount.")
        return redirect(url_for("dashboard"))

    # Prevent transferring to yourself
    if recipient_email == sender_email:
        flash("You cannot transfer money to yourself.")
        return redirect(url_for("dashboard"))

    # Check recipient
    if recipient_email not in users:
        flash("Recipient account not found.")
        return redirect(url_for("dashboard"))

    # Check sender balance
    if amount > balances[sender_email]:
        flash("Insufficient balance.")
        return redirect(url_for("dashboard"))

    # Generate transaction ID
    transaction_id = str(uuid.uuid4())

    # Deduct from sender
    balances[sender_email] -= amount

    # Add to recipient
    balances[recipient_email] += amount

    # Sender transaction history
    transactions[sender_email].append({
        "id": transaction_id,
        "type": "Transfer Sent",
        "amount": amount,
        "recipient": recipient_email
    })

    # Recipient transaction history
    transactions[recipient_email].append({
        "id": transaction_id,
        "type": "Transfer Received",
        "amount": amount,
        "sender": sender_email
    })

    print("Transfer successful!")
    print("Sender:", sender_email)
    print("Recipient:", recipient_email)
    print("Amount:", amount)
    print("Sender balance:", balances[sender_email])
    print("Recipient balance:", balances[recipient_email])

    flash("Money transferred successfully!")

    return redirect(url_for("dashboard"))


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
        "status": "CloudBank Analytics is running!"
    }


# RUN APPLICATION
if __name__ == "__main__":

    app.run(debug=True)