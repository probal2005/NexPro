# 101. Cookies, sessions, and CSRF

A cookie carries a browser token. A session ties that token to server-side data and expires. Local and session storage are browser concepts. Keep authorization decisions in the handler and store only a token in the example cookie.

Create the bootstrap account privately and sign in. Compare member and admin access. The admin logout form includes a separate CSRF token.

**Quiz.** Why rotate the session after sign-in? Why does a valid cookie alone fail the state-changing logout route? Test missing, expired and incorrect tokens.

[Admin and Signup](../examples/server-apps/admin.pa)
