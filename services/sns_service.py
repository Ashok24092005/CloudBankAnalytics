import boto3
from botocore.exceptions import ClientError

from config import AWS_REGION, SNS_TOPIC_ARN

sns_client = boto3.client("sns", region_name=AWS_REGION)


def send_suspicious_alert(email, transaction_type, amount):
    """
    Send an SNS email alert for a suspicious transaction.
    """

    message = (
        "CloudBank Suspicious Transaction Alert\n\n"
        f"Customer Account: {email}\n"
        f"Transaction Type: {transaction_type}\n"
        f"Transaction Amount: {amount}\n\n"
        "Please review this transaction."
    )

    try:
        response = sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="CloudBank Suspicious Transaction Alert",
            Message=message
        )

        print("SNS alert sent successfully:", response["MessageId"])
        return True

    except ClientError as error:
        print("SNS notification failed:", error)
        return False
