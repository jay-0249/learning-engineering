---
doc_id: two-factor
title: Two-factor authentication
area: security
audience: public
updated: 2026-02-09
---
# Two-factor authentication

Two-factor authentication (2FA) adds a one-time code from an authenticator app to your password sign-in.

## Turn on 2FA for yourself

Go to **Profile → Security → Two-factor authentication**, scan the QR code with an authenticator app (1Password, Google Authenticator, Authy or similar) and enter the 6-digit code. Larkspur then shows **10 recovery codes**. Each recovery code works once. Store them somewhere safe.

## Require 2FA for the workspace

Owners and admins can require 2FA for everyone with a web login under **Settings → Security → Require two-factor**. People without 2FA are asked to set it up the next time they sign in. Kiosk PIN clock-ins do not use 2FA.

## Lost your phone?

Sign in with a recovery code, then set up 2FA again on your new phone. If you have no recovery codes left, ask a workspace admin to reset your 2FA from **People → (person) → Reset two-factor**. The owner's 2FA can only be reset by Larkspur support after identity verification.

SMS codes are not supported as a second factor.
