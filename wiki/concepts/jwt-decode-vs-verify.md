# JWT decode() vs verify()

## Overview

JSON Web Tokens (JWTs) provide two primary methods for reading token contents: `decode()` and `verify()`. Understanding the critical difference between these operations is essential for secure authentication implementation.

## The Critical Distinction

### decode()

`decode()` reads the JWT payload **without validating the cryptographic signature**. This operation:

- Extracts claims from the token
- Does NOT verify token authenticity
- Does NOT check if the token was signed with the correct secret
- Leaves applications vulnerable to token tampering

### verify()

`verify()` validates the token against a secret key before reading contents. This operation:

- Cryptographically validates the signature
- Confirms the token was issued by a trusted source
- Detects any modifications to the payload
- Rejects tampered or forged tokens

## Security Implications

Using `decode()` instead of `verify()` creates a critical security vulnerability:

1. **Token forgery**: Attackers can create arbitrary tokens with any claims
2. **Privilege escalation**: Users can modify their own tokens to gain elevated permissions
3. **Identity spoofing**: Attackers can impersonate other users by editing the user ID in the payload

## Common Mistake Pattern

```python
# VULNERABLE - reads payload without validation
payload = jwt.decode(token, options={"verify_signature": False})

# SECURE - validates signature before reading
payload = jwt.decode(token, secret_key, algorithms=["HS256"])
```

The vulnerability often occurs when:

- Developers misunderstand JWT security model
- Code is copied from examples that disable verification for debugging
- API library defaults are misused
- Signature verification is intentionally disabled for performance (incorrect optimization)

## Best Practices

1. **Always use verify()** or equivalent signature validation in production code
2. **Never disable signature verification** except in isolated development/testing contexts
3. **Use strong secret keys** - weak secrets can be brute-forced
4. **Rotate keys regularly** to limit exposure window
5. **Implement token expiration** (`exp` claim) as defense-in-depth
6. **Use appropriate algorithms** - prefer RS256 for public/private key scenarios

## Detection

Signs that an application may be vulnerable:

- Authentication succeeds with manually edited tokens
- Changing user_id or role claims in token grants unauthorized access
- Token validation happens client-side only
- Backend logs show signature verification disabled

## Related Concepts

- **JWT structure**: Header, payload, signature components
- **HMAC vs RSA signing**: Symmetric vs asymmetric key approaches
- **Token-based authentication**: Stateless authentication patterns
- **API security**: Authentication and authorization best practices

## References

- [JWT.io](https://jwt.io) - JWT specification and debugger
- [RFC 7519](https://tools.ietf.org/html/rfc7519) - JSON Web Token standard
- OWASP Authentication Cheat Sheet