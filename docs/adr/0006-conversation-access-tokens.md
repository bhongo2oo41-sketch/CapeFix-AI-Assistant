# 0006 – Anonymous conversation access tokens

**Status:** Accepted

## Context

Customers chat without logging in, but conversations contain personal
information (names, phone numbers, addresses), which POPIA requires us to
protect. We need to make sure only the customer who started a conversation
can read or continue it.

## Options

1. **Conversation ID only.** UUIDs are hard to guess, but IDs end up in URLs,
   logs and browser history, and are not designed to be secrets.
2. **Require customer accounts.** Secure, but adds friction that would make
   many customers abandon the chat.
3. **Per-conversation secret token.** The server generates a random token
   when the conversation starts and returns it once. The client sends it in
   an `X-Conversation-Token` header. The database stores only its hash.

## Decision

**Option 3.**

- Tokens: 32 random bytes (`secrets.token_urlsafe`).
- Stored as SHA-256 hashes; compared in constant time (`hmac.compare_digest`).
  A slow password hash is unnecessary because the token is not guessable.
- A missing or wrong token returns **404**, exactly like an unknown ID, so
  responses never reveal whether a conversation exists.
- Sent in a header (not the URL), so it does not appear in access logs.

## Consequences

- No login friction for customers.
- A database leak does not expose usable tokens.
- If the customer clears browser storage, they lose access to that
  conversation and start a new one (acceptable for a support chat).
