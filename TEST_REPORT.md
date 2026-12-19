# MEMORA AI — Demo improvement verification
Date: 18 December 2026

## Results
| Test group | Result |
|---|---|
| Original backend unit tests | 2/2 passed |
| API and provider-mock checks | 41/41 passed |
| New demo security, validation and duplicate checks | 20/20 passed |
| Real Chromium browser checks | 22/22 passed |
| Total executed checks | 85/85 passed |
| Frontend TypeScript + Vite build | Passed |
| Frontend lint | Passed, zero lint warnings (previously 5) |
| Live Groq production | Not run: no API key |
| Live Hindsight Cloud | Not run: no API key/base URL |
| PostgreSQL/Docker, Windows application-control policy | Not tested on this Linux execution host |

## Scope
The original walkthrough design and seeded dashboard totals (6, 4, 10, 10) remain. All twelve requested demo-level tasks have been addressed: responsive checks at 768x1024 and 390x844; loading indicators and toasts; five React warning fixes; form validation; 15-second dashboard refresh; API validation; duplicate active tickets/exchanges and successful chat request replay prevention; sanitized error logs; HttpOnly and SameSite session cookie; API traffic limits; temporary login throttling; basic AI prompt screening and authenticated tool scope.

The security controls are intentionally basic: HTTP local demo cookies use COOKIE_SECURE=false, HTTPS deployments must enable Secure. Rate limits and locks are per process, not distributed, and login throttles reset on restart. The request replay record is persisted after successful chat completion, not a distributed exactly-once transaction. Prompt screening is heuristic and cannot guarantee resistance to all injection techniques. Live cloud functionality was not verified without keys. No provider credentials or customer database are bundled. The existing schema from the previously fixed ZIP is compatible with the additional chat_requests table created at startup; earlier original schemas still require a fresh database or migration.

The existing API test concerning offline exchange confirmation now uses a different size from the already-confirmed exchange, so it continues testing a distinct valid request rather than creating a duplicate. The new tests verify both pending and confirmed exchange deduplication.

## API checks
- PASS API login valid (all 3 roles/accounts) 
- PASS Login invalid password 
- PASS Auth me 
- PASS Unauthenticated protected API 
- PASS Invalid JWT 
- PASS Expired JWT 
- PASS Customer order isolation 
- PASS Customer ticket isolation 
- PASS Admin overview authorized 
- PASS Admin overview customer forbidden 
- PASS Cross-customer memory forbidden 
- PASS Invalid chat payload 
- PASS Register with mocked Hindsight 
- PASS Duplicate registration 
- PASS Ticket creation 
- PASS Ticket escalation 
- PASS Exchange stock eligibility & pending 
- PASS Undelivered order exchange denied 
- PASS Cross-customer ticket creation denied 
- PASS Cross-customer escalation denied 
- PASS Cross-customer confirmation denied 
- PASS Confirm exchange (mock memory) 
- PASS Duplicate confirmation denied 
- PASS Admin memory lookup (mock provider) 
- PASS Chat and mood (mock providers) 
- PASS Chat history persisted 
- PASS Frontend chat fields actual=['reply', 'answer', 'memories', 'sentiment', 'intent', 'urgency', 'tools', 'conversation_id', 'memory_error', 'ai_error', 'memory_retrieved']
- PASS Frontend login fields actual=['token', 'access_token', 'customer']
- PASS Frontend route /api/admin/analytics HTTP 200
- PASS Frontend route /api/customers HTTP 200
- PASS Frontend route /api/products HTTP 200
- PASS Frontend route /api/admin/sentiment HTTP 200
- PASS Frontend route /api/search?q=A HTTP 200
- PASS Frontend route /api/customers/A/timeline HTTP 200
- PASS Frontend order fields actual=['product', 'size', 'status', 'color', 'total', 'payment', 'id', 'customer_id', 'created', 'external_id', 'selected_size', 'selected_color', 'payment_status', 'shipping_status', 'order_total']
- PASS Frontend ticket fields actual=['order_id', 'issue', 'category', 'priority', 'status', 'id', 'customer_id', 'created', 'external_id', 'subject', 'issue_category', 'updated_at']
- PASS Browser CORS preflight HTTP 200
- PASS Registration without cloud credentials handles gracefully HTTP 201
- PASS Chat without cloud credentials handles gracefully HTTP 200
- PASS Memory without cloud credentials handles gracefully HTTP 200
- PASS Exchange confirmation without cloud credentials consistent HTTP 200; persisted ['exchange_requested']
- TOTALS {'PASS': 41, 'FAIL': 0}

## Basic security and duplicate checks
- PASS Browser login succeeds without exposing JWT in response
- PASS Cookie has HttpOnly, Secure and SameSite=Strict
- PASS Authenticated cookie request
- PASS Cookie request with missing origin rejected
- PASS Cross-origin mutation rejected
- PASS Whitespace-only chat rejected
- PASS Oversized chat rejected
- PASS Basic prompt-injection block before cloud calls
- PASS Stored injection text excluded from recall context
- PASS Duplicate unresolved ticket returns existing ticket
- PASS Duplicate pending exchange returns existing action
- PASS Duplicate confirmed exchange returns the existing request
- PASS Invalid tool input rejected
- PASS Identical request key replays response without duplicate messages
- PASS Request key reused with different text rejected
- PASS Logout clears browser session
- PASS Invalid registration email rejected
- PASS Blank registration name rejected
- PASS Brute-force threshold temporarily blocks subsequent login
- PASS General API request limit returns 429 and Retry-After
- TOTAL 20 passed

## Chromium checks
- PASS login screen
- PASS admin login and dashboard totals (6, 4, 10, 10)
- PASS browser HttpOnly session; no JWT in localStorage
- PASS sign-in toast
- PASS responsive navigation and layout at 768x1024
- PASS responsive navigation and layout at 390x844
- PASS automatic dashboard refresh
- PASS customer directory
- PASS Rahul memory timeline and local records
- PASS tickets
- PASS orders
- PASS product catalog
- PASS settings
- PASS search
- PASS browser logout clears session cookie
- PASS customer login
- PASS role navigation
- PASS complaint and explicit offline service status
- PASS saved conversation after reload
- PASS video sentiment classification
- PASS registration
- PASS no uncaught browser runtime errors

## Reproduce
See README.md for Windows setup, login accounts and test commands.
