# API Catalog

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Target API catalog

| Method | Path | Purpose |
| --- | --- | --- |
| POST | /api/v1/auth/register | Create user account; return verification next step. |
| POST | /api/v1/auth/login | Create session; support MFA challenge when enabled. |
| GET | /api/v1/auth/me | Return current user profile, roles, verification state. |
| POST | /api/v1/consents | Record purpose-specific consent with versioned text. |
| GET | /api/v1/onboarding/state | Return onboarding/KYC/broker/funds readiness state. |
| POST | /api/v1/kyc/applications | Start KYC provider flow. |
| POST | /api/v1/kyc/webhooks/provider | Receive KYC provider callback; verify signature and idempotency. |
| POST | /api/v1/broker/connections | Start broker OAuth/linking flow. |
| GET | /api/v1/broker/connections/current | Return broker connection health and permissions. |
| GET | /api/v1/market/instruments | Search and filter tradable/searchable instruments. |
| GET | /api/v1/market/instruments/{symbol} | Return instrument detail, quote, fundamentals and risk flags. |
| GET | /api/v1/market/indices | Return index cards and movement. |
| GET | /api/v1/news | Return market and portfolio-aware news feed. |
| POST | /api/v1/demo/orders | Place simulated order in paper-trading account. |
| GET | /api/v1/demo/portfolio | Return simulated cash, holdings and P/L. |
| POST | /api/v1/orders | Place live order after validation and explicit confirmation. |
| PATCH | /api/v1/orders/{order_id} | Modify open order when broker allows it. |
| DELETE | /api/v1/orders/{order_id} | Cancel open order. |
| GET | /api/v1/orders | Order book with normalized status. |
| GET | /api/v1/trades | Trade book and execution records. |
| POST | /api/v1/payments/orders | Create add-funds payment order. |
| POST | /api/v1/payments/webhooks/razorpay | Verify payment webhook and post ledger entries. |
| GET | /api/v1/ledger | Cash ledger and reconciliation status. |
| GET | /api/v1/portfolio/summary | Portfolio positions, allocation and performance. |
| POST | /api/v1/ai/chat | Guarded financial assistant response with citations and action boundaries. |
| GET | /api/v1/ai/conversations | Conversation list and metadata. |
| POST | /api/v1/financial-health/reports | Generate financial health report. |
| GET | /api/v1/financial-health/reports/{id} | Fetch report result and recommendations. |
| POST | /api/v1/financial-brain/memories | Add behavioral financial memory. |
| POST | /api/v1/simulations/decisions | Run digital twin decision simulation. |
| GET | /api/v1/admin/audit-events | Admin audit export/search with strict permissions. |


## Prototype endpoint inventory for inspiration only

| Module | Method | Prototype path | Handler | Description |
| --- | --- | --- | --- | --- |
| ai_chat | POST | /ai/chat | ai_chat | Send a message to the AI assistant and get a response |
| ai_chat | POST | /ai/chat/clear | clear_chat | Clear chat history for a session |
| ai_chat | GET | /ai/chat/history | get_chat_history | Get chat history for a session |
| ai_chat | POST | /ai/analyze-stock | analyze_stock | Get AI analysis for a specific stock |
| ai_chat | GET | /ai/quick-help | quick_help | Get quick help topics |
| ai_chat | GET | /ai/quick-help/<topic_id> | get_help_topic | Get detailed help for a specific topic |
| ai_chat | POST | /ai/rag/init | initialize_rag | Initialize or reinitialize the RAG system. |
| ai_chat | POST | /ai/rag/reload-datasets | reload_datasets | Reload CSV datasets from rag_data/datasets/ folder. |
| ai_chat | GET | /ai/rag/status | rag_status | Get status of the RAG system |
| angel_auth | GET | /angel/login-url | get_login_url | Generate Angel One login URL for frontend redirect |
| angel_auth | POST | /angel/generate-session | generate_session | Generate Angel One session using request_token from OAuth callback |
| angel_auth | GET | /angel/session-status | check_session_status | Check if user has active Angel One session |
| angel_auth | POST | /angel/logout | logout_session | Logout and clear Angel One session |
| auth | POST | /auth/register | register | Endpoint for user registration. |
| auth | POST | /auth/login | login | Endpoint for user login. |
| auth | GET | /auth/me | get_current_user | Get current authenticated user's information. |
| auth | POST | /auth/logout | logout | Logout endpoint (client-side should discard the token). |
| dashboard | GET | /dashboard/summary | get_summary |  |
| dashboard | GET | /dashboard/chart | get_chart |  |
| dashboard | GET | /dashboard/watchlist | get_watchlist |  |
| dashboard | GET | /dashboard/activity | get_activity |  |
| demo | POST | /demo/toggle | toggle_demo_mode | Toggle demo mode on/off |
| demo | GET | /demo/status | get_demo_status | Get current demo account status |
| demo | POST | /demo/topup | topup_balance | Add funds to demo account |
| demo | POST | /demo/reset | reset_demo_account | Reset demo account to initial state |
| demo | GET | /demo/portfolio/holdings | get_demo_holdings | Get all holdings in demo portfolio |
| demo | GET | /demo/portfolio/transactions | get_demo_transactions | Get transaction history for demo account |
| demo | POST | /demo/trade | execute_demo_trade | Execute a buy/sell trade in demo account |
| financial_brain | POST | /brain/initialize | initialize_brain | Initialize financial brain for a user (first time setup) |
| financial_brain | GET | /brain/profile | get_brain_profile | Get complete financial brain profile |
| financial_brain | PATCH | /brain/update | update_brain | Update financial brain with new insights |
| financial_brain | POST | /brain/memory | add_memory | Add a financial memory/event |
| financial_brain | GET | /brain/memories | get_memories | Get all financial memories with filtering |
| financial_brain | GET | /brain/behavioral-profile | get_behavioral_profile | Get comprehensive behavioral and psychological profile |
| financial_brain | POST | /brain/personalized-message | get_personalized_message | Get personalized message based on behavioral profile and context |
| financial_brain | GET | /brain/insights | get_insights | Generate intelligent insights from the financial brain |
| financial_brain | POST | /brain/predict-net-worth | predict_net_worth | Predict user's net worth in X years based on current trajectory |
| financial_brain | POST | /brain/compare-scenarios | compare_scenarios | Compare current trajectory vs optimized vs worst case |
| financial_brain | POST | /brain/predict-goal-outcome | predict_goal_outcome | Predict if user will reach a specific goal and what needs to change |
| financial_brain | POST | /brain/decision-impact | calculate_decision_impact | Show long-term impact of a financial decision |
| financial_brain | GET | /brain/behavioral-outcomes | get_behavioral_outcomes | Predict outcomes based on behavioral patterns |
| financial_brain | POST | /twin/simulate-decision | simulate_decision | Simulate any financial decision using digital twin |
| financial_brain | POST | /twin/stress-test-crash | stress_test_crash | Stress test user's finances against market crash |
| financial_brain | POST | /twin/stress-test-income-loss | stress_test_income_loss | Stress test user's finances against income loss |
| financial_brain | POST | /twin/stress-test-lifestyle-inflation | stress_test_lifestyle_inflation | Stress test user's finances against lifestyle inflation |
| financial_brain | POST | /twin/parallel-universes | run_parallel_universes | Run multiple scenarios in parallel to see all possible futures |
| financial_health | POST | /financial-health/analyze | analyze_financial_health | API endpoint to receive financial data, analyze it, and return a comprehensive report. |
| financial_health | POST | /financial-health/quick-score | quick_risk_score | Quick endpoint to get just the risk score without full report. |
| firebase_auth | POST | /auth/firebase-login | firebase_login | Endpoint for Firebase Social Login (Google/Microsoft). |
| funds | POST | /funds/create-order | create_order |  |
| funds | POST | /funds/verify-payment | verify_payment |  |
| get_chat | GET | /conversations/<conversation_id> | get_chat | Endpoint to get all messages of conversation. |
| get_conversations | GET | /conversations/ | get_conversations | Endpoint to fetch all conversations. |
| join_waitlist | POST | /join-waitlist/ | join_waitlist | Endpoint to join waitlist for fien.si. |
| kyc | GET | /kyc/user-status/<int:user_id> | get_user_kyc_status | Check if user has already completed KYC (ONE-TIME check) |
| kyc | POST | /kyc/initiate | initiate_kyc | Initiate KYC process with Angel One |
| kyc | POST | /kyc/callback | kyc_callback | Handle callback from Angel One after KYC completion |
| kyc | GET | /kyc/status/<session_token> | check_kyc_status | Check KYC status for a session |
| kyc | POST | /funds/add | add_funds | Initiate funds addition process |
| kyc | POST | /funds/withdraw | withdraw_funds | Initiate funds withdrawal process |
| login | POST | /login/ | login | Endpoint for user login. |
| market | GET | /market/stocks | get_all_stocks | Get all NSE equity stocks from Angel One |
| market | GET | /market/stocks/popular | get_popular_stocks | Get popular/blue-chip stocks with real-time prices |
| market | GET | /market/stock/<symbol>/quote | get_stock_quote | Get real-time quote for a specific stock |
| market | GET | /market/indices | get_indices |  |
| market | GET | /market/trending | get_trending |  |
| market | GET | /market/movers | get_movers |  |
| market | GET | /market/mutual-funds | get_mutual_funds | Get mutual funds list. |
| news | GET | /news | get_news |  |
| orders | POST | /orders/place | place_order | Place a new order |
| orders | PUT | /orders/modify | modify_order | Modify an existing order |
| orders | DELETE | /orders/cancel | cancel_order | Cancel an existing order |
| orders | GET | /orders | get_orders | Get order book |
| orders | GET | /trades | get_trades | Get trade book |
| orders | GET | /funds | get_funds | Get available funds (RMS limits) |
| portfolio | GET | /portfolio/holdings | get_holdings |  |
| portfolio | GET | /portfolio/allocation | get_allocation |  |
| portfolio | GET | /portfolio/performance | get_performance |  |
| post_chat | POST | /conversations/<conversation_id> | post_chat | Endpoint to add new message to conversation. |
| post_conversations | POST | /conversations/ | post_conversations | Endpoint to create new conversation. |
| register | POST | /register/ | register | Endpoint for user registration. |
| save_preferences | POST | /save-preferences | save_preferences | Endpoint to save user preferences in database. |
| stocks | GET | /stocks/search | search_stocks | Search for stocks by query string |
| stocks | GET | /stocks/<symbol> | get_stock_detail | Get detailed information for a specific stock with REAL data |
| stocks | GET | /stocks/<symbol>/chart | get_stock_chart | Get REAL chart data for a specific stock from Angel One |
| stocks | GET | /stocks/<symbol>/quote | get_stock_quote | Get real-time quote with bid/ask and depth |
| stocks | GET | /stocks | get_all_stocks | Get list of all popular stocks with REAL prices |


## Required API metadata per endpoint

- Auth type and required role.
- Request schema, response schema and error codes.
- Idempotency requirement.
- Audit events emitted.
- Rate limits.
- Privacy/security classification.
- Provider dependencies and fallback behavior.
