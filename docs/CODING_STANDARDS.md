Fraud Nexa – Coding Standards
Python Standards:
- Follow PEP 8 naming and formatting conventions.
- Use descriptive variable and function names.
- Keep functions focused on a single responsibility.
- Avoid unnecessary code duplication.
- Use type hints where appropriate.
- Add docstrings to important functions.
- Avoid hardcoded configuration values.
- Handle exceptions appropriately.
- Validate user inputs and transaction data.
- Use parameterized SQL queries.
Code Organization:
- Keep UI code separate from business logic.
- Keep database operations in dedicated modules.
- Keep machine learning logic separate from visualization.
- Avoid circular imports.
- Use reusable functions instead of repeated logic.
 Security:
- Never commit API keys or passwords.
- Use secure configuration for secrets.
- Restrict application access based on user roles.
- Validate uploaded files.
- Avoid exposing sensitive transaction information.
 Testing:
- Add unit tests for core functionality.
- Test missing and invalid data.
- Test authentication and authorization.
- Verify application behaviour after modifications.
 Maintainability:
- Keep functions reasonably small.
- Use meaningful commit messages.
- Document architectural decisions.
- Avoid unnecessary changes to stable application code.
Review Status:
These standards are intended to guide future improvements. They do not imply that every item has already been implemented or verified.
