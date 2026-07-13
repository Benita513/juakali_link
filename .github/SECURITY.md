# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in JuaKali Link, please:

1. **Do NOT** disclose it publicly
2. **Email**: security@juakali.link
3. **Wait** for acknowledgment (within 48 hours)
4. **Collaborate** with us on a fix

## Security Measures

- All passwords are hashed using bcrypt
- JWT tokens for authentication
- Environment variables for secrets
- SQL injection prevention with SQLAlchemy
- CORS protection
- Rate limiting (coming soon)

## Disclosure Policy

- We will acknowledge receipt within 48 hours
- We will provide regular updates
- We will credit reporters when a fix is released
- Full disclosure within 30 days of fix
