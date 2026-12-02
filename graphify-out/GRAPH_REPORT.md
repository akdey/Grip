# Graph Report - Grip  (2026-12-02)

## Corpus Check
- 214 files · ~173,175 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: .xml 10, (none) 9, .example 3)

## Summary
- 1996 nodes · 5472 edges · 137 communities (75 shown, 62 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 353 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6e6ec140`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- analytics/service.py
- Transaction
- CreditCardService
- Dashboard.tsx
- typing
- User
- SettleUpService
- Transaction
- Transactions.tsx
- OfflineGame.tsx
- middleware.py
- App.tsx
- More.tsx
- wealth/schemas.py
- NotificationService
- GoalService
- bills/router.py
- BillService
- SyncService
- get_billing_cycle_dates
- BillsPage.tsx
- dashboard/router.py
- CategoryService
- haptics.ts
- AnomalyService
- transactions/schemas.py
- anomaly/router.py
- WealthService
- Loader
- .calculate_xirr
- AssistantService
- dismiss_flag
- get_current_user
- SettleUp.tsx
- Apple Design
- clean_pycache
- dependencies
- Sync.tsx
- compilerOptions
- toast.ts
- compilerOptions
- User
- wealth/router.py
- WealthService
- generate
- finance_utils.py
- AsyncSession
- start_scheduler
- .import_cams_statement
- LLMService
- .__init__
- ✨ Key Features
- devDependencies
- taxation.py
- update_holding
- GripRadar.tsx
- Colors
- eslint.config.js
- manifest.json
- Key Endpoints
- ExampleInstrumentedTest.java
- Assistant.tsx
- auth/schemas.py
- .get_holding_investment_history
- GRIP
- Improve UI
- package.json
- 🚀 Deployment
- Antigravity UI & Motion Design Expert
- 2. Sections in `README.md` to Check & Update
- MainActivity.java
- @capacitor/cli
- Settings
- interface
- PIISanitizingFormatter
- Color usage
- Palette generation
- SpendTrendFrequency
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

## God Nodes (most connected - your core abstractions)
1. `User` - 128 edges
2. `get_current_user()` - 100 edges
3. `WealthService` - 78 edges
4. `get_db()` - 74 edges
5. `react` - 71 edges
6. `lucide-react` - 59 edges
7. `Transaction` - 58 edges
8. `TransactionService` - 49 edges
9. `BillService` - 41 edges
10. `haptics` - 39 edges

## Surprising Connections (you probably didn't know these)
- `🔐 Security Measures` --references--> `PIISanitizingFormatter`  [INFERRED]
  README.md → Backend/app/core/logging_config.py
- `get_burden_calculation()` --uses--> `AnalyticsService`  [INFERRED]
  Backend/app/features/analytics/router.py → Backend/app/features/analytics/service.py
- `get_category_trends()` --uses--> `AnalyticsService`  [INFERRED]
  Backend/app/features/analytics/router.py → Backend/app/features/analytics/service.py
- `get_monthly_summary()` --uses--> `AnalyticsService`  [INFERRED]
  Backend/app/features/analytics/router.py → Backend/app/features/analytics/service.py
- `get_safe_to_spend()` --uses--> `AnalyticsService`  [INFERRED]
  Backend/app/features/analytics/router.py → Backend/app/features/analytics/service.py

## Import Cycles
- None detected.

## Communities (137 total, 62 thin omitted)

### Community 0 - "analytics/service.py"
Cohesion: 0.12
Nodes (19): run_monthly_report(), AccrualBurnSummary, AssetMovement, CardExposureItem, CardExposureSummary, CategoryTrendMonth, CategoryTrendsResponse, CategoryVariance (+11 more)

### Community 1 - "Transaction"
Cohesion: 0.09
Nodes (8): run_inactivity_contingency_check(), auto_fit_columns(), build_banner(), generate_portfolio_statement_workbook(), get_type_str(), generate_csv_export(), generate_portfolio_statement_excel(), AssetType

### Community 2 - "CreditCardService"
Cohesion: 0.08
Nodes (18): create_credit_card(), deactivate_credit_card(), get_billing_cycle_info(), get_card_exposure(), get_credit_card(), get_grace_period_optimizer(), list_credit_cards(), update_credit_card() (+10 more)

### Community 3 - "Dashboard.tsx"
Cohesion: 0.07
Nodes (49): CategoryTrendEvolution(), CategoryTrendEvolutionProps, PALETTE, MonthlyExpenseCalendar(), SpendTrendChart(), SpendTrendChartProps, AIForecast, AIForecastProps (+41 more)

### Community 4 - "typing"
Cohesion: 0.08
Nodes (17): get_settings(), Base, get_llm_service(), setup_logging(), run_settle_up_email_reminders(), AssistantQueryRequest, AssistantQueryResponse, SubCategory (+9 more)

### Community 5 - "User"
Cohesion: 0.08
Nodes (34): send_otp_email(), create_access_token(), get_password_hash(), verify_password(), PasskeyCredential, BiometricsAssertionPayload, BiometricsLoginOptionsPayload, BiometricsLoginVerifyPayload (+26 more)

### Community 6 - "SettleUpService"
Cohesion: 0.07
Nodes (25): create_ledger_entry(), delete_settle_up_entry(), get_all_contacts(), get_peer_balances(), get_peer_contact(), get_peer_history(), send_email_reminder(), update_settle_up_entry() (+17 more)

### Community 8 - "Transactions.tsx"
Cohesion: 0.10
Nodes (44): MonthlyExpenseCalendarProps, SliceState, SplitTransactionModal(), SplitTransactionModalProps, CalculatorDrawer(), CalculatorDrawerProps, evaluateExpression(), CATEGORIZED_LUCIDE_ICONS (+36 more)

### Community 9 - "OfflineGame.tsx"
Cohesion: 0.08
Nodes (29): Footer(), FooterProps, Layout(), DockItem(), NAV_ITEMS, Navbar(), NavItem, ErrorBoundary (+21 more)

### Community 11 - "App.tsx"
Cohesion: 0.10
Nodes (32): AddEntry, Analytics, AnomalyRadar, App(), Assistant, Bills, CardOptimizer, Categories (+24 more)

### Community 12 - "More.tsx"
Cohesion: 0.10
Nodes (38): Sidebar(), SyncTrendChart(), Button(), ButtonProps, Card(), CardProps, ColorSelectorProps, PRESET_COLORS (+30 more)

### Community 13 - "wealth/schemas.py"
Cohesion: 0.08
Nodes (35): AssetType, AutoDetectResponse, BatchMapRecurringRequest, BatchMapResponse, CAMSImportResponse, CAMSTransaction, ForecastPoint, ForecastRequest (+27 more)

### Community 14 - "NotificationService"
Cohesion: 0.07
Nodes (9): send_email(), run_lifestyle_insights(), run_weekly_insights(), generate_transactions_excel(), NotificationService, EmailAttachment, EmailRequest, read_root() (+1 more)

### Community 15 - "GoalService"
Cohesion: 0.22
Nodes (3): Goal, GoalCreate, GoalService

### Community 16 - "bills/router.py"
Cohesion: 0.13
Nodes (17): create_bill(), create_exclusion(), delete_bill(), get_bill(), get_upcoming_bills(), list_bills(), list_sureties(), mark_bill_paid() (+9 more)

### Community 17 - "BillService"
Cohesion: 0.14
Nodes (4): run_surety_reminders(), Bill, BillExclusion, BillService

### Community 19 - "get_billing_cycle_dates"
Cohesion: 0.16
Nodes (7): get_billing_cycle_dates(), get_current_date(), get_previous_month_date_range(), get_year_date_range(), check_upcoming_billing_cycles(), check_upcoming_bills(), get_notification_summary()

### Community 20 - "BillsPage.tsx"
Cohesion: 0.20
Nodes (15): BILL_CATEGORIES, BillsPage(), getCategoryMeta(), TabFilter, Bill, Surety, suretyQueryKey, useAddBill() (+7 more)

### Community 21 - "dashboard/router.py"
Cohesion: 0.32
Nodes (5): get_financial_forecast(), get_investments_dashboard(), get_liquidity_dashboard(), get_monthly_category_breakdown(), get_raw_transactions_for_forecasting()

### Community 22 - "CategoryService"
Cohesion: 0.11
Nodes (19): Category, create_category(), create_sub_category(), delete_category(), delete_sub_category(), get_categories(), update_category(), update_sub_category() (+11 more)

### Community 23 - "haptics.ts"
Cohesion: 0.09
Nodes (38): AddHoldingModal(), AddHoldingModalProps, HoldingDetailsModal(), HoldingDetailsModalProps, InvestmentSimulatorModal(), InvestmentSimulatorModalProps, SimulationResult, SIPAnalysisData (+30 more)

### Community 25 - "transactions/schemas.py"
Cohesion: 0.18
Nodes (15): CategoriesResponse, ManualTransactionCreate, Config, TagSummary, TransactionBase, Config, TransactionCreate, TransactionResponse (+7 more)

### Community 26 - "anomaly/router.py"
Cohesion: 0.23
Nodes (8): AnomalyFlagResponse, AnomalyListResponse, AnomalyScanResponse, FeasibilityCheck, GoalBase, GoalResponse, Config, GoalUpdate

### Community 28 - "Loader"
Cohesion: 0.18
Nodes (19): GripFistMark(), Loader(), LoaderProps, CreditCardDetailsPage(), CreditCardsPage(), CycleInfoCard(), Props, GraceOptimizerView() (+11 more)

### Community 31 - "dismiss_flag"
Cohesion: 0.22
Nodes (4): dismiss_all_flags(), dismiss_flag(), get_anomaly_flags(), scan_anomalies()

### Community 32 - "get_current_user"
Cohesion: 0.22
Nodes (12): create_manual_transaction(), delete_transaction(), get_all_transactions(), get_categories(), get_pending_transactions(), get_split_group(), get_tags_summary(), get_transaction() (+4 more)

### Community 33 - "SettleUp.tsx"
Cohesion: 0.18
Nodes (22): LedgerEntry, LedgerEntryCreate, PeerBalance, PeerContactUpdate, useAddLedgerEntry(), useDeleteSettleUpEntry(), usePeerBalances(), usePeerHistory() (+14 more)

### Community 34 - "Apple Design"
Cohesion: 0.09
Nodes (21): 10. Gesture design details (the "feel" checklist), 11. Frame-level smoothness, 12. Materials & depth — translucency conveys hierarchy, 13. Multimodal feedback — motion + sound + haptics, 14. Reduced motion & accessibility, 15. Typography — optical sizing, tracking, leading, 16. Design foundations — the eight principles, 17. Process (+13 more)

### Community 36 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, axios@^1.13.2, @capacitor/core@^8.6.2, @capacitor/network@^8.0.1, date-fns@^4.1.0, framer-motion@^12.26.2, lucide-react@^0.562.0, react@^19.2.0 (+13 more)

### Community 37 - "Sync.tsx"
Cohesion: 0.19
Nodes (20): SyncTrendChartProps, useAutoSync(), useConnectGmail(), useDisconnectGmail(), useGmailStatus(), useManualSync(), useSyncHistory(), GmailStatus (+12 more)

### Community 38 - "compilerOptions"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection, moduleResolution (+13 more)

### Community 39 - "toast.ts"
Cohesion: 0.24
Nodes (9): badgeClasses, iconColors, icons, ToastContainer(), DEFAULT_DURATIONS, ToastItem, ToastStore, ToastType (+1 more)

### Community 40 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, moduleResolution, noEmit (+11 more)

### Community 41 - "User"
Cohesion: 0.09
Nodes (25): get_db(), get_burden_calculation(), get_category_trends(), get_monthly_summary(), get_safe_to_spend(), get_spend_trends(), get_variance_analysis(), get_current_user() (+17 more)

### Community 42 - "wealth/router.py"
Cohesion: 0.13
Nodes (20): analyze_sip_date_performance(), auto_detect_portfolio(), batch_map_recurring(), create_holding(), delete_holding(), get_forecast(), get_holding_details(), get_holding_investment_history() (+12 more)

### Community 43 - "WealthService"
Cohesion: 0.08
Nodes (4): run_daily_price_sync(), InvestmentHolding, InvestmentSnapshot, WealthService

### Community 44 - "generate"
Cohesion: 0.40
Nodes (3): generate(), GenerateRequest, GenerateResponse

### Community 45 - "finance_utils.py"
Cohesion: 0.18
Nodes (7): calculate_frozen_funds(), calculate_safe_to_spend(), calculate_variance_percentage(), classify_transaction(), get_trend_indicator(), to_decimal(), TransactionBehavior

### Community 46 - "AsyncSession"
Cohesion: 0.22
Nodes (4): get_category_daily_expenses(), get_category_expenses_history(), get_daily_expenses(), get_discretionary_daily_expenses()

### Community 47 - "start_scheduler"
Cohesion: 0.33
Nodes (3): run_daily_anomaly_scan(), run_db_maintenance(), start_scheduler()

### Community 49 - "LLMService"
Cohesion: 0.06
Nodes (7): LLMService, LocalLLMEngine, CategoryForecast, ForecastResponse, ForecastingService, is_recurring(), LightGBMForecaster

### Community 51 - "✨ Key Features"
Cohesion: 0.12
Nodes (16): 📊 Advanced Analytics, 🏷️ Advanced Organization & Metadata, 🧠 AI-Powered Intelligence, 🔄 Automated Email Sync, 📋 Bill Management & "Surety" Intelligence, 💳 Credit Card Lifecycle Management, 🎨 Design & Theme Parity, 🧪 Experimental Intelligence Hub (+8 more)

### Community 52 - "devDependencies"
Cohesion: 0.12
Nodes (17): devDependencies, autoprefixer@^10.4.23, postcss@^8.5.6, @resvg/resvg-js@^2.6.2, tailwindcss@^4.1.18, @types/node@^24.10.1, @types/react@^19.2.5, @types/react-dom@^19.2.3 (+9 more)

### Community 57 - "GripRadar.tsx"
Cohesion: 0.14
Nodes (21): getAnomalyMeta(), GripRadar, GripRadarProps, AnomalyFlag, AnomalyListResponse, AnomalyScanResponse, useAnomalyFlags(), useDismissAllAnomalies() (+13 more)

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

### Community 65 - "auth/schemas.py"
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

### Community 74 - "@capacitor/cli"
Cohesion: 0.50
Nodes (3): config, @capacitor/cli@^8.6.2, @capacitor/cli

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 740 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **62 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `WealthService` connect `WealthService` to `Transaction`, `.get_holding_investment_history`, `typing`, `Transaction`, `wealth/router.py`, `wealth/schemas.py`, `.import_cams_statement`, `SyncService`, `.__init__`, `update_holding`, `WealthService`, `.calculate_xirr`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `User` (e.g. with `run_daily_anomaly_scan()` and `run_gmail_sync()`) actually correct?**
  _`User` has 95 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Grip` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `analytics/service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11839323467230443 - nodes in this community are weakly interconnected._
- **Why does `User` connect `User` to `analytics/service.py`, `Transaction`, `CreditCardService`, `get_current_user`, `typing`, `User`, `SettleUpService`, `wealth/router.py`, `NotificationService`, `start_scheduler`, `bills/router.py`, `BillService`, `SyncService`, `dashboard/router.py`, `CategoryService`, `anomaly/router.py`, `dismiss_flag`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `WealthService` (e.g. with `TransactionService` and `analyze_sip_date_performance()`) actually correct?**
  _`WealthService` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `Transaction` be split into smaller, more focused modules?**
  _Cohesion score 0.09333333333333334 - nodes in this community are weakly interconnected._