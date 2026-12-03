# CloudBank Analytics
### Cloud-Hosted Banking Data Analytics and Reporting System on AWS

## 1. Project Overview

CloudBank Analytics is a cloud-hosted banking web application developed using Python, Flask, and Amazon Web Services (AWS).

The project demonstrates how cloud technologies can be used to build a banking-style application with account management, transaction processing, data storage, analytics, and suspicious transaction notifications.

The application is deployed on an Amazon EC2 instance and uses Amazon DynamoDB to store customer and transaction information.

**Note:** This is an educational prototype. It is not a real banking system and must not be used to store real financial information or process real money.

## 2. Project Objectives

- Develop a responsive banking web application.
- Host the application on AWS EC2.
- Store customer and transaction information in Amazon DynamoDB.
- Use IAM roles to control AWS service access.
- Implement banking operations such as deposits, withdrawals, and transfers.
- Generate transaction analytics and reports.
- Send suspicious transaction notifications using Amazon SNS.
- Demonstrate cloud deployment and service integration.

## 3. Technologies Used

### Programming and Web Technologies
- Python 3.11
- Flask
- HTML5
- CSS3
- JavaScript
- Chart.js

### AWS Services
- Amazon EC2 – Application hosting.
- Amazon DynamoDB – NoSQL database.
- AWS IAM – Identity and access management.
- Amazon SNS – Notification service.
- AWS Systems Manager Session Manager – Instance access and administration.

### Additional Tools
- Gunicorn – Python application server.
- Nginx – Web server and reverse proxy.
- Boto3 – AWS SDK for Python.
- Git and GitHub – Version control and source code management.

## 4. Main Features

### Customer Management
- Customer registration.
- Secure password hashing.
- Customer login and logout.
- Session-based authentication.

### Banking Operations
- View account balance.
- Deposit money.
- Withdraw money.
- Transfer money between registered accounts.
- Prevent withdrawals and transfers exceeding the available balance.

### Transaction Management
- Store transaction records in DynamoDB.
- View recent transaction history.
- Display transaction dates and times in Indian Standard Time (IST).
- Track deposits, withdrawals, and transfers.

### Analytics and Reporting
- Total deposits.
- Total withdrawals.
- Transfers sent and received.
- Total transaction count.
- Interactive charts using Chart.js.

### Suspicious Transaction Notifications
- Detect transactions exceeding a configured threshold.
- Publish notification messages through Amazon SNS.
- Deliver notifications to subscribed email addresses.

## 5. AWS Architecture

The application follows this basic architecture:

```text
             Customer
                |
                v
          Web Browser
                |
                v
          Amazon EC2
                |
                v
          Nginx Server
                |
                v
        Gunicorn Application
                |
                v
          Flask Backend
          /     |      \
         /      |       \
        v       v        v
   DynamoDB    IAM       SNS
   Database   Role    Notifications
        |
        v
  Customer and
  Transaction Data
```

The EC2 instance uses an IAM role to access the required AWS services without storing AWS access keys in the application.

## 6. DynamoDB Database Design

The project uses two DynamoDB tables.

### Users Table

| Attribute | Description |
|---|---|
| email | Customer email address (partition key) |
| name | Customer name |
| password | Hashed customer password |
| balance | Account balance |

### Transactions Table

| Attribute | Description |
|---|---|
| transaction_id | Unique transaction identifier (partition key) |
| email | Customer email |
| type | Transaction type |
| amount | Transaction amount |
| timestamp | Transaction date and time |
| sender | Sender information, when applicable |
| recipient | Recipient information, when applicable |

## 7. Project Structure

```text
CloudBankAnalytics/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── services/
│   ├── __init__.py
│   ├── dynamodb_service.py
│   ├── banking_service.py
│   └── sns_service.py
│
├── templates/
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── analytics.html
│   ├── deposit.html
│   ├── withdraw.html
│   ├── transfer.html
│   └── transactions.html
│
└── static/
    ├── css/
    └── js/
```

## 8. Application Deployment

The application is hosted on an Amazon Linux EC2 instance.

Deployment components:

1. Amazon EC2 provides the cloud computing environment.
2. Python 3.11 runs the Flask application.
3. Gunicorn serves the Flask application.
4. Nginx acts as a reverse proxy.
5. DynamoDB stores customer and transaction information.
6. IAM provides controlled AWS permissions.
7. SNS sends suspicious transaction notifications.

The Gunicorn application is managed using a systemd service so that it can restart automatically when required.

## 9. Installation and Configuration

### Prerequisites

- Python 3.11
- AWS account
- AWS CLI
- Git
- Required AWS resources and IAM permissions

### Clone the Repository

```bash
git clone https://github.com/Ashok24092005/CloudBankAnalytics.git
cd CloudBankAnalytics
```

### Create a Virtual Environment

```bash
python3.11 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file for local development:

```env
SECRET_KEY=replace_with_a_secure_random_secret
```

Do not commit `.env` files, passwords, private keys, or other credentials to GitHub.

### Run the Application

```bash
python app.py
```

The application can then be accessed locally through:

```text
http://127.0.0.1:5000
```

AWS resources must be configured in the selected AWS region, and the application must have appropriate IAM permissions.

## 10. Testing

The following functionality has been tested:

- Customer registration and login.
- Dashboard loading.
- Account balance display.
- Deposit transactions.
- Withdrawal transactions.
- Money transfers between accounts.
- Insufficient balance protection.
- Transaction history retrieval.
- Analytics calculations and charts.
- DynamoDB integration.
- SNS notification publishing.
- EC2 deployment and application availability.
- Transaction date and time display in IST.

## 11. Security Considerations and Limitations

This project demonstrates basic cloud application security practices, including:

- Password hashing using Werkzeug.
- Session-based authentication.
- IAM role-based AWS access.
- Environment-based secret configuration.
- Exclusion of sensitive files through `.gitignore`.

This prototype is not production-ready. Additional security and reliability improvements would be required before any real financial application could be deployed, including CSRF protection, stronger authentication, secure HTTPS configuration, audit controls, monitoring, rate limiting, and comprehensive transaction safeguards.

The deployed demonstration currently uses HTTP rather than HTTPS.

## 12. Future Enhancements

- Implement HTTPS with a custom domain and valid TLS certificate.
- Add advanced transaction filtering and search.
- Improve database query efficiency using suitable DynamoDB indexes.
- Add downloadable transaction reports.
- Introduce stronger authentication and security controls.
- Add more advanced financial analytics.
- Improve monitoring and application logging.

## 13. Author

**Project:** Cloud-hosted Banking Data Analytics and Reporting System on AWS

**GitHub Repository:**  
https://github.com/Ashok24092005/CloudBankAnalytics

## 14. Disclaimer

This application is developed for academic and educational purposes only. It does not represent a real financial institution and must not be used for actual banking transactions.
