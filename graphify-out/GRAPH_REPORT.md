# Graph Report - Grip  (2026-12-02)

## Corpus Check
- 214 files · ~173,210 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .xml 10, (none) 9, .example 3)

## Summary
- 1998 nodes · 5442 edges · 134 communities (71 shown, 63 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 335 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b9679b07`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- More.tsx
- TransactionService
- CreditCardService
- Dashboard.tsx
- typing
- User
- SettleUpService
- transactions/router.py
- Transactions.tsx
- get_billing_cycle_dates
- anomaly/router.py
- App.tsx
- Loader
- wealth/schemas.py
- NotificationService
- check_goal_feasibility
- bills/router.py
- BillService
- webauthn_service.py
- UUID
- portfolio_statement.py
- .get_holding_investment_history
- haptics.ts
- AnomalyService
- email.py
- credit_cards/router.py
- InvestmentHolding
- AssistantService
- get_spend_trends
- SettleUp.tsx
- Apple Design
- wealth/service.py
- dependencies
- Sync.tsx
- compilerOptions
- LocalLLMEngine
- compilerOptions
- GoalService
- wealth/router.py
- .import_cams_statement
- .__init__
- analytics/service.py
- AsyncSession
- export_portfolio_statement
- @capacitor/cli
- forecasting/service.py
- get_sync_history
- ✨ Key Features
- package.json
- GripRadar.tsx
- Colors
- manifest.json
- Key Endpoints
- ExampleInstrumentedTest.java
- Assistant.tsx
- InvestmentSnapshot
- GRIP
- Improve UI
- 🚀 Deployment
- Antigravity UI & Motion Design Expert
- 2. Sections in `README.md` to Check & Update
- MainActivity.java
- UUID
- interface
- Color usage
- Palette generation
- vite.config.ts
- ⚡ Quick Start
- 🌟 What Makes Grip Different
- Contrast
- Palette structure
- Token naming
- Grip UI Design System
- global_exception_handler
- anomaly/types.ts
- Color formats
- scripts
- Skeleton.tsx
- interface
- EmailService/vercel.json
- 🛠️ Technology Stack
- 🔒 Privacy & Data Handling
- 🛠️ Environment & Security Configuration
- firebase.ts
- vite-env.d.ts
- tsconfig.json
- Frontend/vercel.json
- sw.js
- Grip
- generate_portfolio_statement_excel
- AuthenticationMiddleware

## God Nodes (most connected - your core abstractions)
1. `User` - 128 edges
2. `get_current_user()` - 100 edges
3. `get_db()` - 74 edges
4. `WealthService` - 71 edges
5. `react` - 71 edges
6. `lucide-react` - 59 edges
7. `Transaction` - 46 edges
8. `BillService` - 41 edges
9. `TransactionService` - 40 edges
10. `haptics` - 39 edges

## Surprising Connections (you probably didn't know these)
- `🔐 Security Measures` --references--> `PIISanitizingFormatter`  [INFERRED]
  README.md → Backend/app/core/logging_config.py
- `get_sync_trends()` --uses--> `SyncService`  [INFERRED]
  Backend/app/features/sync/router.py → Backend/app/features/sync/service.py
- `manual_sync()` --uses--> `SyncService`  [INFERRED]
  Backend/app/features/sync/router.py → Backend/app/features/sync/service.py
- `webhook_ingress()` --uses--> `SyncService`  [INFERRED]
  Backend/app/features/sync/router.py → Backend/app/features/sync/service.py
- `SyncService` --uses--> `LLMService`  [INFERRED]
  Backend/app/features/sync/service.py → Backend/app/core/llm.py

## Import Cycles
- None detected.

## Communities (134 total, 63 thin omitted)

### Community 0 - "More.tsx"
Cohesion: 0.06
Nodes (53): Footer(), FooterProps, Layout(), DockItem(), NAV_ITEMS, Navbar(), NavItem, Sidebar() (+45 more)

### Community 1 - "TransactionService"
Cohesion: 0.10
Nodes (16): CategoriesResponse, ManualTransactionCreate, Config, TagSummary, TransactionBase, Config, TransactionCreate, TransactionResponse (+8 more)

### Community 2 - "CreditCardService"
Cohesion: 0.12
Nodes (11): CreditCard, CardGraceEvaluation, CreditCardBase, CreditCardCreate, CreditCardCycleInfo, CreditCardResponse, Config, CreditCardUpdate (+3 more)

### Community 3 - "Dashboard.tsx"
Cohesion: 0.06
Nodes (57): CategoryTrendEvolution(), CategoryTrendEvolutionProps, PALETTE, MonthlyExpenseCalendar(), MonthlyExpenseCalendarProps, SpendTrendChart(), SpendTrendChartProps, AIForecast (+49 more)

### Community 4 - "typing"
Cohesion: 0.15
Nodes (9): Base, Category, SubCategory, SettleUpEntry, SettleUpPeerContact, AccountType, MerchantMapping, TransactionStatus (+1 more)

### Community 5 - "User"
Cohesion: 0.11
Nodes (26): send_otp_email(), create_access_token(), get_password_hash(), verify_password(), BiometricsAssertionPayload, BiometricsLoginOptionsPayload, BiometricsLoginVerifyPayload, BiometricsRegisterVerifyPayload (+18 more)

### Community 6 - "SettleUpService"
Cohesion: 0.07
Nodes (25): create_ledger_entry(), delete_settle_up_entry(), get_all_contacts(), get_peer_balances(), get_peer_contact(), get_peer_history(), send_email_reminder(), update_settle_up_entry() (+17 more)

### Community 7 - "transactions/router.py"
Cohesion: 0.16
Nodes (22): get_current_user(), User, create_category(), create_sub_category(), delete_category(), delete_sub_category(), get_categories(), update_category() (+14 more)

### Community 8 - "Transactions.tsx"
Cohesion: 0.09
Nodes (47): SliceState, SplitTransactionModal(), SplitTransactionModalProps, CalculatorDrawer(), CalculatorDrawerProps, evaluateExpression(), CATEGORIZED_LUCIDE_ICONS, CategoryIcon() (+39 more)

### Community 9 - "get_billing_cycle_dates"
Cohesion: 0.29
Nodes (4): get_billing_cycle_dates(), check_upcoming_billing_cycles(), check_upcoming_bills(), get_notification_summary()

### Community 10 - "anomaly/router.py"
Cohesion: 0.20
Nodes (7): dismiss_all_flags(), dismiss_flag(), get_anomaly_flags(), scan_anomalies(), AnomalyFlagResponse, AnomalyListResponse, AnomalyScanResponse

### Community 11 - "App.tsx"
Cohesion: 0.08
Nodes (38): AddEntry, Analytics, AnomalyRadar, App(), Assistant, Bills, CardOptimizer, Categories (+30 more)

### Community 12 - "Loader"
Cohesion: 0.11
Nodes (32): GripFistMark(), Loader(), LoaderProps, BILL_CATEGORIES, BillsPage(), getCategoryMeta(), TabFilter, Bill (+24 more)

### Community 13 - "wealth/schemas.py"
Cohesion: 0.08
Nodes (33): AssetType, AutoDetectResponse, BatchMapRecurringRequest, BatchMapResponse, CAMSImportResponse, CAMSTransaction, ForecastPoint, ForecastRequest (+25 more)

### Community 14 - "NotificationService"
Cohesion: 0.08
Nodes (11): send_email(), run_daily_anomaly_scan(), run_daily_price_sync(), run_inactivity_contingency_check(), run_lifestyle_insights(), run_monthly_report(), run_settle_up_email_reminders(), run_surety_reminders() (+3 more)

### Community 15 - "check_goal_feasibility"
Cohesion: 0.33
Nodes (4): check_goal_feasibility(), create_goal(), delete_goal(), get_my_goals()

### Community 16 - "bills/router.py"
Cohesion: 0.19
Nodes (10): get_db(), create_bill(), create_exclusion(), delete_bill(), get_bill(), get_upcoming_bills(), list_bills(), list_sureties() (+2 more)

### Community 17 - "BillService"
Cohesion: 0.12
Nodes (11): Bill, BillExclusion, BillBase, BillCreate, BillResponse, Config, BillUpdate, MarkPaidRequest (+3 more)

### Community 18 - "webauthn_service.py"
Cohesion: 0.19
Nodes (8): PasskeyCredential, _cleanup_challenges(), get_rp_info(), _is_localhost_allowed(), _is_trusted_origin(), pop_challenge(), store_challenge(), WebAuthnService

### Community 19 - "UUID"
Cohesion: 0.06
Nodes (23): run_db_maintenance(), run_gmail_sync(), EmergencyContactResponse, EmergencyContactUpdate, PasswordVerification, Token, TokenData, UserBase (+15 more)

### Community 21 - "portfolio_statement.py"
Cohesion: 0.15
Nodes (5): auto_fit_columns(), build_banner(), generate_portfolio_statement_workbook(), get_type_str(), AssetType

### Community 23 - "haptics.ts"
Cohesion: 0.07
Nodes (42): PasswordVerifyModal(), PasswordVerifyModalProps, AddHoldingModal(), HoldingDetailsModal(), InvestmentSimulatorModal(), SIPAnalysisData, SIPDateAnalysis(), SIPDateAnalysisProps (+34 more)

### Community 25 - "email.py"
Cohesion: 0.20
Nodes (4): EmailAttachment, EmailRequest, read_root(), send_email()

### Community 26 - "credit_cards/router.py"
Cohesion: 0.15
Nodes (8): create_credit_card(), deactivate_credit_card(), get_billing_cycle_info(), get_card_exposure(), get_credit_card(), get_grace_period_optimizer(), list_credit_cards(), update_credit_card()

### Community 31 - "get_spend_trends"
Cohesion: 0.17
Nodes (8): get_burden_calculation(), get_category_trends(), get_monthly_summary(), get_safe_to_spend(), get_spend_trends(), get_variance_analysis(), AssistantQueryRequest, AssistantQueryResponse

### Community 33 - "SettleUp.tsx"
Cohesion: 0.18
Nodes (22): LedgerEntry, LedgerEntryCreate, PeerBalance, PeerContactUpdate, useAddLedgerEntry(), useDeleteSettleUpEntry(), usePeerBalances(), usePeerHistory() (+14 more)

### Community 34 - "Apple Design"
Cohesion: 0.09
Nodes (21): 10. Gesture design details (the "feel" checklist), 11. Frame-level smoothness, 12. Materials & depth — translucency conveys hierarchy, 13. Multimodal feedback — motion + sound + haptics, 14. Reduced motion & accessibility, 15. Typography — optical sizing, tracking, leading, 16. Design foundations — the eight principles, 17. Process (+13 more)

### Community 35 - "wealth/service.py"
Cohesion: 0.08
Nodes (5): get_settings(), Settings, PIISanitizingFormatter, setup_logging(), clean_pycache()

### Community 36 - "dependencies"
Cohesion: 0.08
Nodes (26): dependencies, axios@^1.13.2, @capacitor/android@^8.6.2, @capacitor/core@^8.6.2, @capacitor/network@^8.0.1, date-fns@^4.1.0, framer-motion@^12.26.2, lucide-react@^0.562.0 (+18 more)

### Community 37 - "Sync.tsx"
Cohesion: 0.18
Nodes (20): SyncTrendChartProps, useAutoSync(), useConnectGmail(), useDisconnectGmail(), useGmailStatus(), useManualSync(), useSyncHistory(), GmailStatus (+12 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection, moduleResolution (+13 more)

### Community 40 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, moduleResolution, noEmit (+11 more)

### Community 41 - "GoalService"
Cohesion: 0.16
Nodes (8): Goal, FeasibilityCheck, GoalBase, GoalCreate, GoalResponse, Config, GoalUpdate, GoalService

### Community 42 - "wealth/router.py"
Cohesion: 0.15
Nodes (21): analyze_sip_date_performance(), auto_detect_portfolio(), batch_map_recurring(), create_holding(), delete_holding(), get_forecast(), get_holding_details(), get_holding_investment_history() (+13 more)

### Community 45 - "analytics/service.py"
Cohesion: 0.07
Nodes (29): AccrualBurnSummary, AssetMovement, CardExposureItem, CardExposureSummary, CategoryTrendMonth, CategoryTrendsResponse, CategoryVariance, FrozenFundsBreakdown (+21 more)

### Community 46 - "AsyncSession"
Cohesion: 0.21
Nodes (10): get_financial_forecast(), get_investments_dashboard(), get_liquidity_dashboard(), get_category_daily_expenses(), get_category_expenses_history(), get_daily_expenses(), get_discretionary_daily_expenses(), get_monthly_category_breakdown() (+2 more)

### Community 47 - "export_portfolio_statement"
Cohesion: 0.22
Nodes (3): export_portfolio_statement(), export_transactions_csv(), generate_csv_export()

### Community 48 - "@capacitor/cli"
Cohesion: 0.50
Nodes (3): config, @capacitor/cli@^8.6.2, @capacitor/cli

### Community 49 - "forecasting/service.py"
Cohesion: 0.06
Nodes (12): get_llm_service(), LLMService, CategoryForecast, ForecastResponse, ForecastingService, is_recurring(), LightGBMForecaster, generate() (+4 more)

### Community 50 - "get_sync_history"
Cohesion: 0.18
Nodes (10): SyncLog, disconnect_gmail(), get_google_flow(), get_sync_history(), get_sync_status(), get_sync_trends(), google_auth(), google_callback() (+2 more)

### Community 51 - "✨ Key Features"
Cohesion: 0.12
Nodes (16): 📊 Advanced Analytics, 🏷️ Advanced Organization & Metadata, 🧠 AI-Powered Intelligence, 🔄 Automated Email Sync, 📋 Bill Management & "Surety" Intelligence, 💳 Credit Card Lifecycle Management, 🎨 Design & Theme Parity, 🧪 Experimental Intelligence Hub (+8 more)

### Community 52 - "package.json"
Cohesion: 0.08
Nodes (35): @aparajita/capacitor-biometric-auth@^10.0.0, devDependencies, autoprefixer@^10.4.23, eslint@^9.39.1, @eslint/js@^9.39.1, eslint-plugin-react-hooks@^7.0.1, eslint-plugin-react-refresh@^0.4.24, globals@^16.5.0 (+27 more)

### Community 57 - "GripRadar.tsx"
Cohesion: 0.12
Nodes (24): ColorSelectorProps, PRESET_COLORS, getAnomalyMeta(), GripRadar, GripRadarProps, AnomalyFlag, useDismissAllAnomalies(), useDismissAnomaly() (+16 more)

### Community 58 - "Colors"
Cohesion: 0.15
Nodes (13): A system is ramps, not colors, Before you finish, Colors, Every step has a job, Fill exactly one action per view, Hold the hue across the ramp, Match the project's color system, Measure the rendered pair, then report (+5 more)

### Community 60 - "manifest.json"
Cohesion: 0.15
Nodes (12): background_color, description, display, display_override, icons, id, name, orientation (+4 more)

### Community 61 - "Key Endpoints"
Cohesion: 0.15
Nodes (13): Analytics, 🔌 API Documentation, Authentication, Export, Financial Goals & Targets, Forecasting, Gmail Sync, Interactive Docs (+5 more)

### Community 64 - "Assistant.tsx"
Cohesion: 0.30
Nodes (9): useAssistantQuery(), AssistantQueryRequest, AssistantQueryResponse, AssistantQueryResultItem, ChatMessage, Assistant(), formatTime(), SUGGESTIONS (+1 more)

### Community 65 - "InvestmentSnapshot"
Cohesion: 0.09
Nodes (3): InvestmentSnapshot, xnpv(), xnpv_prime()

### Community 67 - "GRIP"
Cohesion: 0.17
Nodes (11): 🙏 Acknowledgments, 🤝 Contributing, Daily Workflow, 📚 Documentation, First-Time Setup, GRIP, 🚀 How It Works, 📝 License (+3 more)

### Community 68 - "Improve UI"
Cohesion: 0.18
Nodes (9): Design plan template, 1. Select the surface, 2. Reconstruct the local system, 3. Prove findings, 4. Vet findings, 5. Report, 6. Specify selected changes, Boundaries (+1 more)

### Community 70 - "🚀 Deployment"
Cohesion: 0.13
Nodes (15): 1. Deploy to Vercel, 1. Initial Setup, 2. Environment Variables, 2. Environment Variables, 3. Generate Domain, 3. Update Google OAuth, Backend Deployment (Railway), Cost Breakdown (+7 more)

### Community 71 - "Antigravity UI & Motion Design Expert"
Cohesion: 0.20
Nodes (9): Antigravity UI & Motion Design Expert, 📐 Design Principles (The "Antigravity" Vibe), Example, 🚧 Execution Constraints, Limitations, 🎬 Motion & Animation Rules, 🛠️ Preferred Tech Stack, 🎯 Role Overview (+1 more)

### Community 72 - "2. Sections in `README.md` to Check & Update"
Cohesion: 0.22
Nodes (8): 1. Trigger Conditions, 2. Sections in `README.md` to Check & Update, 3. Strict Rules & Anti-Patterns, A. Key USPs & Feature Highlights (`## 🌟 What Makes Grip Different` / `## ✨ Key Features`), B. Pipeline Diagrams (`## 🚀 How It Works`), C. Technology Stack (`## 🛠️ Technology Stack`), D. Environment Configuration (`## ⚡ Quick Start` -> `Backend/.env`), README Updater & Documentation Sync Rule

### Community 76 - "interface"
Cohesion: 0.25
Nodes (7): interface, default_prompt, display_name, short_description, policy, allow_implicit_invocation, products

### Community 79 - "Color usage"
Cohesion: 0.29
Nodes (7): Color across cultures, Color usage, Gradients, Light, dark and increased contrast, One color, one meaning, One colored action per view, Use tokens in their role

### Community 80 - "Palette generation"
Cohesion: 0.29
Nodes (7): Choosing the switching mechanism, Dark mode, Palette generation, Several hues at once, Start from the brand color, Use a color library, What a correct ramp looks like

### Community 82 - "vite.config.ts"
Cohesion: 0.29
Nodes (6): @tailwindcss/vite@^4.3.3, vite@^7.2.4, @vitejs/plugin-react@^5.1.1, @tailwindcss/vite, vite, @vitejs/plugin-react

### Community 83 - "⚡ Quick Start"
Cohesion: 0.29
Nodes (7): 1. Clone & Install, 2. Configure Environment, 3. Initialize Database, 4. Run Development Servers, 5. Set Up Gmail Sync (Optional), Prerequisites, ⚡ Quick Start

### Community 84 - "🌟 What Makes Grip Different"
Cohesion: 0.29
Nodes (7): 🛡️ Frictionless, Private Onboarding, 🤖 Hybrid Intelligence — Fast, Private, Reliable, 💰 Know Your True Spending Power, 🔒 Privacy Built-In, Not Bolted-On, 📊 Professional-Grade Portfolio Simulation, 🎯 Timing Alpha: The Only Platform for Precision Wealth Analytics, 🌟 What Makes Grip Different

### Community 85 - "Contrast"
Cohesion: 0.33
Nodes (6): APCA thresholds (recommended), Contrast, Fixing a failing pair (on request), Quick approximations, WCAG 2 thresholds (for legal compliance), What to check

### Community 86 - "Palette structure"
Cohesion: 0.33
Nodes (6): Auditing an existing palette, Every step has a job, Neutrals, Palette structure, Status colors, What a system needs

### Community 87 - "Token naming"
Cohesion: 0.33
Nodes (6): Anti-patterns, In Tailwind projects, Naming grammar, The role inventory, Token naming, Two tiers

### Community 88 - "Grip UI Design System"
Cohesion: 0.33
Nodes (5): 1. Tokens & Theme Parity (`Frontend/src/index.css`), 2. Color Semantics (Strict Financial Meaning), 3. Forbidden Anti-Patterns, 4. Icon & Typography Scale, Grip UI Design System

### Community 92 - "anomaly/types.ts"
Cohesion: 0.33
Nodes (5): AnomalyFlag, AnomalyListResponse, AnomalyScanResponse, AnomalySeverity, AnomalyType

### Community 93 - "Color formats"
Cohesion: 0.40
Nodes (5): Choosing a notation, Color formats, Converting, Gamut, Modern CSS worth knowing

### Community 94 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, preview

### Community 96 - "interface"
Cohesion: 0.50
Nodes (3): interface, display_name, short_description

### Community 98 - "EmailService/vercel.json"
Cohesion: 0.50
Nodes (3): builds, devCommand, routes

### Community 102 - "🛠️ Technology Stack"
Cohesion: 0.50
Nodes (4): Backend, Frontend, Infrastructure, 🛠️ Technology Stack

### Community 103 - "🔒 Privacy & Data Handling"
Cohesion: 0.50
Nodes (4): Data Flow, 🔒 Privacy & Data Handling, What We DON'T Store, What We Store

### Community 104 - "🛠️ Environment & Security Configuration"
Cohesion: 0.50
Nodes (4): 📧 Email Connection Modes, 🛠️ Environment & Security Configuration, 🤖 LLM Intelligence & Fallbacks, 🔐 Security Measures

## Knowledge Gaps
- **1 isolated node(s):** `Grip`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 744 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PIISanitizingFormatter` connect `wealth/service.py` to `🛠️ Environment & Security Configuration`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `User` (e.g. with `run_daily_anomaly_scan()` and `run_gmail_sync()`) actually correct?**
  _`User` has 95 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Grip` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `More.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.05878332194121668 - nodes in this community are weakly interconnected._
- **Why does `GRIP` connect `GRIP` to `🚀 Deployment`, `🔒 Privacy & Data Handling`, `🛠️ Environment & Security Configuration`, `🛠️ Technology Stack`, `✨ Key Features`, `⚡ Quick Start`, `🌟 What Makes Grip Different`, `Key Endpoints`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `WealthService` (e.g. with `TransactionService` and `analyze_sip_date_performance()`) actually correct?**
  _`WealthService` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Should `TransactionService` be split into smaller, more focused modules?**
  _Cohesion score 0.10083256244218317 - nodes in this community are weakly interconnected._