import boto3
from decimal import Decimal
from boto3.dynamodb.conditions import Key
from boto3.dynamodb.types import TypeSerializer
from config import AWS_REGION, USERS_TABLE, TRANSACTIONS_TABLE

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
client = boto3.client("dynamodb", region_name=AWS_REGION)
serializer = TypeSerializer()

users_table = dynamodb.Table(USERS_TABLE)
transactions_table = dynamodb.Table(TRANSACTIONS_TABLE)


def serialize_item(item):
    return {
        key: serializer.serialize(value)
        for key, value in item.items()
    }


def get_user(email):
    response = users_table.get_item(Key={"email": email})
    return response.get("Item")


def create_user(user):
    users_table.put_item(
        Item=user,
        ConditionExpression="attribute_not_exists(email)"
    )


def get_transactions(email):
    response = transactions_table.query(
        IndexName="email-timestamp-index",
        KeyConditionExpression=Key("email").eq(email),
        ScanIndexForward=False
    )

    items = response.get("Items", [])

    while "LastEvaluatedKey" in response:
        response = transactions_table.query(
            IndexName="email-timestamp-index",
            KeyConditionExpression=Key("email").eq(email),
            ScanIndexForward=False,
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response.get("Items", []))

    return items


def deposit_balance(email, amount, transaction):
    client.transact_write_items(
        TransactItems=[
            {
                "Update": {
                    "TableName": USERS_TABLE,
                    "Key": serialize_item({"email": email}),
                    "UpdateExpression": "SET balance = balance + :amount",
                    "ConditionExpression": "attribute_exists(email)",
                    "ExpressionAttributeValues": serialize_item({
                        ":amount": amount
                    })
                }
            },
            {
                "Put": {
                    "TableName": TRANSACTIONS_TABLE,
                    "Item": serialize_item(transaction)
                }
            }
        ]
    )


def withdraw_balance(email, amount, transaction):
    client.transact_write_items(
        TransactItems=[
            {
                "Update": {
                    "TableName": USERS_TABLE,
                    "Key": serialize_item({"email": email}),
                    "UpdateExpression": "SET balance = balance - :amount",
                    "ConditionExpression": "balance >= :amount",
                    "ExpressionAttributeValues": serialize_item({
                        ":amount": amount
                    })
                }
            },
            {
                "Put": {
                    "TableName": TRANSACTIONS_TABLE,
                    "Item": serialize_item(transaction)
                }
            }
        ]
    )


def transfer_balances(sender_email, recipient_email, amount,
                      sender_transaction, recipient_transaction):
    client.transact_write_items(
        TransactItems=[
            {
                "Update": {
                    "TableName": USERS_TABLE,
                    "Key": serialize_item({"email": sender_email}),
                    "UpdateExpression": "SET balance = balance - :amount",
                    "ConditionExpression": "balance >= :amount",
                    "ExpressionAttributeValues": serialize_item({
                        ":amount": amount
                    })
                }
            },
            {
                "Update": {
                    "TableName": USERS_TABLE,
                    "Key": serialize_item({"email": recipient_email}),
                    "UpdateExpression": "ADD balance :amount",
                    "ConditionExpression": "attribute_exists(email)",
                    "ExpressionAttributeValues": serialize_item({
                        ":amount": amount
                    })
                }
            },
            {
                "Put": {
                    "TableName": TRANSACTIONS_TABLE,
                    "Item": serialize_item(sender_transaction)
                }
            },
            {
                "Put": {
                    "TableName": TRANSACTIONS_TABLE,
                    "Item": serialize_item(recipient_transaction)
                }
            }
        ]
    )
