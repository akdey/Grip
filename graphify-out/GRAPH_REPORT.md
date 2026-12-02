# Graph Report - Grip  (2026-12-02)

## Corpus Check
- 214 files · ~173,208 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .xml 10, (none) 9, .example 3)

## Summary
- 1999 nodes · 5468 edges · 141 communities (80 shown, 61 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 346 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7fafa087`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- More.tsx
- start_scheduler
- CreditCardService
- Dashboard.tsx
- typing
- User
- SettleUpService
- Transaction
- Transactions.tsx
- OfflineGame.tsx
- get_current_user
- App.tsx
- sqlalchemy_ext_asyncio
- wealth/schemas.py
- NotificationService
- GoalService
- bills/router.py
- BillService
- UUID
- User
- BillsPage.tsx
- portfolio_statement.py
- categories/schemas.py
- haptics.ts
- AnomalyService
- transactions/schemas.py
- finance_utils.py
- WealthService
- Loader
- .calculate_xirr
- AssistantService
- get_spend_trends
- get_current_user
- SettleUp.tsx
- Apple Design
- app/main.py
- dependencies
- Sync.tsx
- compilerOptions
- LocalLLMEngine
- compilerOptions
- sync/service.py
- wealth/router.py
- WealthService
- analytics/service.py
- AsyncSession
- export_portfolio_statement
- UUID
- .train_and_forecast_next_month
- get_sync_history
- ✨ Key Features
- devDependencies
- InvestmentHolding
- GripRadar.tsx
- Colors
- eslint.config.js
- manifest.json
- Key Endpoints
- ExampleInstrumentedTest.java
- Assistant.tsx
- email.py
- auth/schemas.py
- GRIP
- Improve UI
- package.json
- 🚀 Deployment
- Antigravity UI & Motion Design Expert
- 2. Sections in `README.md` to Check & Update
- MainActivity.java
- wealth/service.py
- interface
- .import_cams_statement
- Color usage
- Palette generation
- get_financial_forecast
- vite.config.ts
- ⚡ Quick Start
- 🌟 What Makes Grip Different
- Contrast
- Palette structure
- Token naming
- Grip UI Design System
- @capacitor/cli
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

## God Nodes (most connected - your core abstractions)
1. `User` - 128 edges
2. `get_current_user()` - 100 edges
3. `get_db()` - 74 edges
4. `WealthService` - 73 edges
5. `react` - 71 edges
6. `lucide-react` - 59 edges
7. `Transaction` - 58 edges
8. `TransactionService` - 49 edges
9. `BillService` - 41 edges
10. `haptics` - 39 edges

## Surprising Connections (you probably didn't know these)
- `🔐 Security Measures` --references--> `PIISanitizingFormatter`  [INFERRED]
  README.md → Backend/app/core/logging_config.py
- `TransactionService` --uses--> `WealthService`  [INFERRED]
  Backend/app/features/transactions/service.py → Backend/app/features/wealth/service.py
- `analyze_sip_date_performance()` --uses--> `WealthService`  [INFERRED]
  Backend/app/features/wealth/router.py → Backend/app/features/wealth/service.py
- `auto_detect_portfolio()` --uses--> `WealthService`  [INFERRED]
  Backend/app/features/wealth/router.py → Backend/app/features/wealth/service.py
- `batch_map_recurring()` --uses--> `WealthService`  [INFERRED]
  Backend/app/features/wealth/router.py → Backend/app/features/wealth/service.py

## Import Cycles
- None detected.

## Communities (141 total, 61 thin omitted)

### Community 0 - "More.tsx"
Cohesion: 0.10
Nodes (35): Sidebar(), SyncTrendChart(), Button(), ButtonProps, Card(), CardProps, ColorSelectorProps, PRESET_COLORS (+27 more)

### Community 1 - "start_scheduler"
Cohesion: 0.33
Nodes (3): run_inactivity_contingency_check(), run_weekly_insights(), start_scheduler()

### Community 2 - "CreditCardService"
Cohesion: 0.08
Nodes (15): create_credit_card(), deactivate_credit_card(), get_billing_cycle_info(), get_credit_card(), update_credit_card(), CardGraceEvaluation, CreditCardBase, CreditCardCreate (+7 more)

### Community 3 - "Dashboard.tsx"
Cohesion: 0.06
Nodes (58): CategoryTrendEvolution(), CategoryTrendEvolutionProps, PALETTE, MonthlyExpenseCalendar(), MonthlyExpenseCalendarProps, SpendTrendChart(), SpendTrendChartProps, AIForecast (+50 more)

### Community 4 - "typing"
Cohesion: 0.16
Nodes (12): Base, run_settle_up_email_reminders(), AnomalyFlag, PasskeyCredential, Category, SubCategory, SettleUpEntry, SettleUpPeerContact (+4 more)

### Community 5 - "User"
Cohesion: 0.09
Nodes (33): send_otp_email(), create_access_token(), get_password_hash(), verify_password(), BiometricsAssertionPayload, BiometricsLoginOptionsPayload, BiometricsLoginVerifyPayload, BiometricsRegisterVerifyPayload (+25 more)

### Community 6 - "SettleUpService"
Cohesion: 0.07
Nodes (15): PeerBalance, Config, PeerContactOut, Config, PeerContactUpdate, Config, SendEmailReminderRequest, SendEmailReminderResponse (+7 more)

### Community 8 - "Transactions.tsx"
Cohesion: 0.10
Nodes (40): SliceState, SplitTransactionModal(), SplitTransactionModalProps, CalculatorDrawer(), CalculatorDrawerProps, evaluateExpression(), CATEGORIZED_LUCIDE_ICONS, CategoryIcon() (+32 more)

### Community 9 - "OfflineGame.tsx"
Cohesion: 0.09
Nodes (23): Footer(), FooterProps, Layout(), DockItem(), NAV_ITEMS, Navbar(), NavItem, ErrorBoundary (+15 more)

### Community 10 - "get_current_user"
Cohesion: 0.14
Nodes (12): dismiss_all_flags(), get_current_user(), create_category(), create_sub_category(), delete_category(), delete_sub_category(), get_categories(), update_category() (+4 more)

### Community 11 - "App.tsx"
Cohesion: 0.09
Nodes (33): AddEntry, Analytics, AnomalyRadar, App(), Assistant, Bills, CardOptimizer, Categories (+25 more)

### Community 12 - "sqlalchemy_ext_asyncio"
Cohesion: 0.19
Nodes (5): AnomalyFlagResponse, AnomalyListResponse, AnomalyScanResponse, AssistantQueryRequest, AssistantQueryResponse

### Community 13 - "wealth/schemas.py"
Cohesion: 0.08
Nodes (37): AssetType, AutoDetectResponse, BatchMapRecurringRequest, BatchMapResponse, CAMSImportResponse, CAMSTransaction, ForecastPoint, ForecastRequest (+29 more)

### Community 14 - "NotificationService"
Cohesion: 0.14
Nodes (4): send_email(), run_lifestyle_insights(), run_surety_reminders(), NotificationService

### Community 15 - "GoalService"
Cohesion: 0.13
Nodes (12): Goal, check_goal_feasibility(), create_goal(), delete_goal(), get_my_goals(), FeasibilityCheck, GoalBase, GoalCreate (+4 more)

### Community 16 - "bills/router.py"
Cohesion: 0.19
Nodes (10): get_db(), create_bill(), create_exclusion(), delete_bill(), get_bill(), get_upcoming_bills(), list_bills(), list_sureties() (+2 more)

### Community 17 - "BillService"
Cohesion: 0.11
Nodes (11): Bill, BillExclusion, BillBase, BillCreate, BillResponse, Config, BillUpdate, MarkPaidRequest (+3 more)

### Community 18 - "UUID"
Cohesion: 0.11
Nodes (3): run_db_maintenance(), run_gmail_sync(), SyncService

### Community 19 - "User"
Cohesion: 0.26
Nodes (11): User, create_ledger_entry(), delete_settle_up_entry(), get_all_contacts(), get_peer_balances(), get_peer_contact(), get_peer_history(), send_email_reminder() (+3 more)

### Community 20 - "BillsPage.tsx"
Cohesion: 0.12
Nodes (25): BILL_CATEGORIES, BillsPage(), getCategoryMeta(), TabFilter, Bill, Surety, suretyQueryKey, useAddBill() (+17 more)

### Community 21 - "portfolio_statement.py"
Cohesion: 0.11
Nodes (7): auto_fit_columns(), build_banner(), generate_portfolio_statement_workbook(), get_type_str(), generate_csv_export(), generate_portfolio_statement_excel(), generate_transactions_excel()

### Community 22 - "categories/schemas.py"
Cohesion: 0.27
Nodes (10): CategoryBase, CategoryCreate, CategoryResponse, Config, CategoryUpdate, SubCategoryBase, SubCategoryCreate, SubCategoryResponse (+2 more)

### Community 23 - "haptics.ts"
Cohesion: 0.07
Nodes (50): PasswordVerifyModal(), PasswordVerifyModalProps, AddHoldingModal(), AddHoldingModalProps, HoldingDetailsModal(), HoldingDetailsModalProps, InvestmentSimulatorModal(), InvestmentSimulatorModalProps (+42 more)

### Community 24 - "AnomalyService"
Cohesion: 0.09
Nodes (5): run_daily_anomaly_scan(), dismiss_flag(), get_anomaly_flags(), scan_anomalies(), AnomalyService

### Community 25 - "transactions/schemas.py"
Cohesion: 0.18
Nodes (15): CategoriesResponse, ManualTransactionCreate, Config, TagSummary, TransactionBase, Config, TransactionCreate, TransactionResponse (+7 more)

### Community 26 - "finance_utils.py"
Cohesion: 0.12
Nodes (11): CreditCard, classify_transaction(), get_billing_cycle_dates(), get_current_date(), get_month_date_range(), get_previous_month_date_range(), get_year_date_range(), TransactionBehavior (+3 more)

### Community 28 - "Loader"
Cohesion: 0.18
Nodes (19): GripFistMark(), Loader(), LoaderProps, CreditCardDetailsPage(), CreditCardsPage(), CycleInfoCard(), Props, GraceOptimizerView() (+11 more)

### Community 31 - "get_spend_trends"
Cohesion: 0.23
Nodes (6): get_burden_calculation(), get_category_trends(), get_monthly_summary(), get_safe_to_spend(), get_spend_trends(), get_variance_analysis()

### Community 32 - "get_current_user"
Cohesion: 0.22
Nodes (12): create_manual_transaction(), delete_transaction(), get_all_transactions(), get_categories(), get_pending_transactions(), get_split_group(), get_tags_summary(), get_transaction() (+4 more)

### Community 33 - "SettleUp.tsx"
Cohesion: 0.18
Nodes (22): LedgerEntry, LedgerEntryCreate, PeerBalance, PeerContactUpdate, useAddLedgerEntry(), useDeleteSettleUpEntry(), usePeerBalances(), usePeerHistory() (+14 more)

### Community 34 - "Apple Design"
Cohesion: 0.09
Nodes (21): 10. Gesture design details (the "feel" checklist), 11. Frame-level smoothness, 12. Materials & depth — translucency conveys hierarchy, 13. Multimodal feedback — motion + sound + haptics, 14. Reduced motion & accessibility, 15. Typography — optical sizing, tracking, leading, 16. Design foundations — the eight principles, 17. Process (+13 more)

### Community 35 - "app/main.py"
Cohesion: 0.08
Nodes (7): get_settings(), Settings, PIISanitizingFormatter, setup_logging(), AuthenticationMiddleware, SyncLog, clean_pycache()

### Community 36 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, axios@^1.13.2, @capacitor/core@^8.6.2, @capacitor/network@^8.0.1, date-fns@^4.1.0, framer-motion@^12.26.2, lucide-react@^0.562.0, react@^19.2.0 (+13 more)

### Community 37 - "Sync.tsx"
Cohesion: 0.19
Nodes (20): SyncTrendChartProps, useAutoSync(), useConnectGmail(), useDisconnectGmail(), useGmailStatus(), useManualSync(), useSyncHistory(), GmailStatus (+12 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection, moduleResolution (+13 more)

### Community 40 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, moduleResolution, noEmit (+11 more)

### Community 41 - "sync/service.py"
Cohesion: 0.09
Nodes (9): get_llm_service(), LLMService, generate(), GenerateRequest, GenerateResponse, get_sanitizer_service(), SanitizerService, lifespan() (+1 more)

### Community 42 - "wealth/router.py"
Cohesion: 0.13
Nodes (20): analyze_sip_date_performance(), auto_detect_portfolio(), batch_map_recurring(), create_holding(), delete_holding(), get_forecast(), get_holding_details(), get_holding_investment_history() (+12 more)

### Community 43 - "WealthService"
Cohesion: 0.10
Nodes (3): run_daily_price_sync(), InvestmentSnapshot, WealthService

### Community 45 - "analytics/service.py"
Cohesion: 0.08
Nodes (24): run_monthly_report(), AccrualBurnSummary, AssetMovement, CardExposureItem, CardExposureSummary, CategoryTrendMonth, CategoryTrendsResponse, CategoryVariance (+16 more)

### Community 46 - "AsyncSession"
Cohesion: 0.23
Nodes (6): get_category_daily_expenses(), get_category_expenses_history(), get_daily_expenses(), get_discretionary_daily_expenses(), get_monthly_category_breakdown(), get_raw_transactions_for_forecasting()

### Community 49 - ".train_and_forecast_next_month"
Cohesion: 0.13
Nodes (5): CategoryForecast, ForecastResponse, ForecastingService, is_recurring(), LightGBMForecaster

### Community 50 - "get_sync_history"
Cohesion: 0.17
Nodes (9): disconnect_gmail(), get_google_flow(), get_sync_history(), get_sync_status(), get_sync_trends(), google_auth(), google_callback(), manual_sync() (+1 more)

### Community 51 - "✨ Key Features"
Cohesion: 0.12
Nodes (16): 📊 Advanced Analytics, 🏷️ Advanced Organization & Metadata, 🧠 AI-Powered Intelligence, 🔄 Automated Email Sync, 📋 Bill Management & "Surety" Intelligence, 💳 Credit Card Lifecycle Management, 🎨 Design & Theme Parity, 🧪 Experimental Intelligence Hub (+8 more)

### Community 52 - "devDependencies"
Cohesion: 0.12
Nodes (17): devDependencies, autoprefixer@^10.4.23, postcss@^8.5.6, @resvg/resvg-js@^2.6.2, tailwindcss@^4.1.18, @types/node@^24.10.1, @types/react@^19.2.5, @types/react-dom@^19.2.3 (+9 more)

### Community 56 - "InvestmentHolding"
Cohesion: 0.20
Nodes (4): InvestmentHolding, update_holding(), InvestmentHoldingUpdate, TaxEngine

### Community 57 - "GripRadar.tsx"
Cohesion: 0.27
Nodes (11): getAnomalyMeta(), GripRadar, GripRadarProps, AnomalyFlag, AnomalyListResponse, AnomalyScanResponse, useAnomalyFlags(), useDismissAllAnomalies() (+3 more)

### Community 58 - "Colors"
Cohesion: 0.15
Nodes (13): A system is ramps, not colors, Before you finish, Colors, Every step has a job, Fill exactly one action per view, Hold the hue across the ramp, Match the project's color system, Measure the rendered pair, then report (+5 more)

### Community 59 - "eslint.config.js"
Cohesion: 0.15
Nodes (12): eslint@^9.39.1, @eslint/js@^9.39.1, eslint-plugin-react-hooks@^7.0.1, eslint-plugin-react-refresh@^0.4.24, globals@^16.5.0, typescript-eslint@^8.46.4, eslint, @eslint/js (+4 more)

### Community 60 - "manifest.json"
Cohesion: 0.15
Nodes (12): background_color, description, display, display_override, icons, id, name, orientation (+4 more)

### Community 61 - "Key Endpoints"
Cohesion: 0.15
Nodes (13): Analytics, 🔌 API Documentation, Authentication, Export, Financial Goals & Targets, Forecasting, Gmail Sync, Interactive Docs (+5 more)

### Community 64 - "Assistant.tsx"
Cohesion: 0.30
Nodes (9): useAssistantQuery(), AssistantQueryRequest, AssistantQueryResponse, AssistantQueryResultItem, ChatMessage, Assistant(), formatTime(), SUGGESTIONS (+1 more)

### Community 65 - "email.py"
Cohesion: 0.17
Nodes (4): EmailAttachment, EmailRequest, read_root(), send_email()

### Community 66 - "auth/schemas.py"
Cohesion: 0.29
Nodes (10): EmergencyContactResponse, EmergencyContactUpdate, PasswordVerification, Token, TokenData, UserBase, UserCreate, UserResponse (+2 more)

### Community 67 - "GRIP"
Cohesion: 0.17
Nodes (11): 🙏 Acknowledgments, 🤝 Contributing, Daily Workflow, 📚 Documentation, First-Time Setup, GRIP, 🚀 How It Works, 📝 License (+3 more)

### Community 68 - "Improve UI"
Cohesion: 0.18
Nodes (9): Design plan template, 1. Select the surface, 2. Reconstruct the local system, 3. Prove findings, 4. Vet findings, 5. Report, 6. Specify selected changes, Boundaries (+1 more)

### Community 69 - "package.json"
Cohesion: 0.18
Nodes (10): @aparajita/capacitor-biometric-auth@^10.0.0, @capacitor/android@^8.6.2, @simplewebauthn/browser@^14.0.0, name, private, type, version, @aparajita/capacitor-biometric-auth (+2 more)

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

### Community 81 - "get_financial_forecast"
Cohesion: 0.60
Nodes (3): get_financial_forecast(), get_investments_dashboard(), get_liquidity_dashboard()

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

### Community 89 - "@capacitor/cli"
Cohesion: 0.50
Nodes (3): config, @capacitor/cli@^8.6.2, @capacitor/cli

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 743 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **61 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `User` to `start_scheduler`, `CreditCardService`, `typing`, `User`, `get_current_user`, `sqlalchemy_ext_asyncio`, `NotificationService`, `GoalService`, `bills/router.py`, `UUID`, `portfolio_statement.py`, `AnomalyService`, `get_spend_trends`, `get_current_user`, `app/main.py`, `sync/service.py`, `wealth/router.py`, `analytics/service.py`, `AsyncSession`, `export_portfolio_statement`, `get_sync_history`, `get_financial_forecast`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `User` (e.g. with `run_daily_anomaly_scan()` and `run_gmail_sync()`) actually correct?**
  _`User` has 95 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Grip` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `More.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.0975177304964539 - nodes in this community are weakly interconnected._
- **Why does `PIISanitizingFormatter` connect `app/main.py` to `🛠️ Environment & Security Configuration`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `WealthService` (e.g. with `TransactionService` and `analyze_sip_date_performance()`) actually correct?**
  _`WealthService` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `CreditCardService` be split into smaller, more focused modules?**
  _Cohesion score 0.08490566037735849 - nodes in this community are weakly interconnected._