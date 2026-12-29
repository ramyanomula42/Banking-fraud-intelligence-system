 Fraud Nexa – Testing Guide
Objective:
Verify the correctness, reliability and security of the Fraud Nexa application.
Unit Testing:
- Behavioural feature calculations
- Transaction risk score calculation
- Anomaly detection output
- Shared device identification
- Shared beneficiary identification
   Database Testing :
- Saving investigation decisions
- Retrieving investigation records
- Handling invalid and missing data
- Database initialization
   Security Testing:
- Password validation
- Role-based access control
- Unauthorized access prevention
- Session timeout behaviour
 Integration Testing :
- Dashboard and fraud engine integration
- Behavioural analysis and transaction data integration
- Network analysis and transaction integration
- Investigation assistant and evidence integration
  Regression Testing :
Verify that the existing application continues to work after code changes.
  Test Execution :
Tests should be executed using pytest.
  Current Status:
This document defines the testing strategy. Individual tests should be marked as completed only after successful execution.
