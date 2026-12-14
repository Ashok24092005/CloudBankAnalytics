import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

AWS_REGION = "ap-southeast-2"

USERS_TABLE = "Users"
TRANSACTIONS_TABLE = "Transactions"

SNS_TOPIC_ARN = "arn:aws:sns:ap-southeast-2:773129457843:CloudBankSuspiciousAlerts"

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable is not set.")
