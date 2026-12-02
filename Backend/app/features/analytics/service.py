import logging
import asyncio
import calendar
import time
from uuid import UUID
from decimal import Decimal
from typing import List, Optional, Dict
from datetime import date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, cast, Numeric
from app.features.transactions.models import Transaction, AccountType
from app.features.categories.models import Category
from app.features.goals.models import Goal
from app.features.analytics.schemas import (
    CategoryVariance,
    VarianceAnalysis,
    FrozenFundsBreakdown,
    SafeToSpendResponse,
    MonthlySummaryResponse,
    LiquidityBreakdown,
    LiquiditySummary,
    AccrualBurnSummary,
    AssetMovement,
    CategoryTrendMonth,
    CategoryTrendsResponse
)
from app.features.bills.service import BillService
from app.features.credit_cards.service import CreditCardService
from app.utils.finance_utils import (
    calculate_frozen_funds,
    calculate_safe_to_spend,
    calculate_variance_percentage,
    get_trend_indicator,
    get_month_date_range,
    get_previous_month_date_range,
    get_year_date_range,
    to_decimal
)

from datetime import datetime, date, timedelta
import zoneinfo
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AnalyticsService:
    
    def __init__(self):
        self.bill_service = BillService()
        self.cc_service = CreditCardService()
        self._tz = zoneinfo.ZoneInfo(settings.APP_TIMEZONE)

    def _get_today(self) -> date:
        """Get current date in the configured timezone."""
        return datetime.now(self._tz).date()
    
    async def get_variance_analysis(
        self,
        db: AsyncSession,
        user_id: UUID,
        month: Optional[int] = None,
        year: Optional[int] = None
    ) -> VarianceAnalysis:
        """Calculate period vs previous period variance."""
        target_date = self._get_today()
        if month and year:
            target_date = date(year, month, 1)
            
        current_range = get_month_date_range(target_date)
        previous_range = get_previous_month_date_range(target_date)
        
        # Prepare Current month spending query (Accrual expenses: exclude Income and Debt Transfer)
        current_stmt = (
            select(
                Transaction.category,
                func.sum(func.abs(Transaction.amount)).label("total")
            )
            .where(Transaction.user_id == user_id)
            .where(Transaction.category != "Income")
            .where(func.lower(Transaction.sub_category) != "credit card payment")
            .where(Transaction.amount < 0)
            .where(Transaction.transaction_date >= current_range["month_start"])
            .where(Transaction.transaction_date <= current_range["month_end"])
            .group_by(Transaction.category)
        )
        
        # Prepare Previous month spending query (Accrual expenses: exclude Income and Debt Transfer)
        previous_stmt = (
            select(
                Transaction.category,
                func.sum(func.abs(Transaction.amount)).label("total")
            )
            .where(Transaction.user_id == user_id)
            .where(Transaction.category != "Income")
            .where(func.lower(Transaction.sub_category) != "credit card payment")
            .where(Transaction.amount < 0)
            .where(Transaction.transaction_date >= previous_range["month_start"])
            .where(Transaction.transaction_date <= previous_range["month_end"])
            .group_by(Transaction.category)
        )
        
        # Execute sequentially to avoid "another operation is in progress" errors
        current_res = await db.execute(current_stmt)
        previous_res = await db.execute(previous_stmt)
        
        current_by_category = {row.category: abs(row.total or Decimal("0")) for row in current_res.all()}
        current_total = sum(current_by_category.values())
        
        previous_by_category = {row.category: abs(row.total or Decimal("0")) for row in previous_res.all()}
        previous_total = sum(previous_by_category.values())
        
        # Calculate category-level variance
        all_categories = set(current_by_category.keys()) | set(previous_by_category.keys())
        category_breakdown = {}
        
        for category in all_categories:
            current_amount = current_by_category.get(category, Decimal("0"))
            previous_amount = previous_by_category.get(category, Decimal("0"))
            variance_amt = current_amount - previous_amount
            variance_pct = calculate_variance_percentage(current_amount, previous_amount)
            
            category_breakdown[category] = CategoryVariance(
                current=current_amount,
                previous=previous_amount,
                variance_amount=variance_amt,
                variance_percentage=variance_pct,
                trend=get_trend_indicator(variance_pct)
            )
        
        # Overall variance
        total_variance = current_total - previous_total
        total_variance_pct = calculate_variance_percentage(
            Decimal(str(current_total)),
            Decimal(str(previous_total))
        )
        
        return VarianceAnalysis(
            current_month_total=Decimal(str(current_total)),
            last_month_total=Decimal(str(previous_total)),
            variance_amount=Decimal(str(total_variance)),
            variance_percentage=total_variance_pct,
            category_breakdown=category_breakdown
        )
    
    async def calculate_burden(
        self,
        db: AsyncSession,
        user_id: UUID
    ) -> FrozenFundsBreakdown:
        """Calculate total frozen funds (burden) with a detailed obligation ledger."""
        try:
            from app.features.analytics.schemas import IdentifiedObligation
            import calendar
            # wealth_service removed for decoupling

            
            today = self._get_today()
            _, last_day = calendar.monthrange(today.year, today.month)
            days_till_month_end = last_day - today.day
            
            goal_stmt = (
                select(Goal)
                .where(Goal.user_id == user_id)
                .where(Goal.is_active == True)
            )
            
            # 1. Execute multiple independent checks sequentially to avoid concurrency conflicts
            ledger_data = await self.bill_service.get_obligations_ledger(db, user_id, days_ahead=days_till_month_end)
            cc_exposure_data = await self.cc_service.get_card_exposure_ledger(db, user_id)
            unbilled_cc = cc_exposure_data["total_exposure"]
            goal_res = await db.execute(goal_stmt)

            # 2. Process Bill/Surety results
            unpaid_bills_total = ledger_data["unpaid_total"]
            projected_surety_bills = ledger_data["projected_total"]
            all_obligations = ledger_data["items"]
            
            # 3. Process SIP Commitments (Placeholder)
            sip_total = Decimal("0")
            total_projected_surety = projected_surety_bills + sip_total
            
            # 4. Process Goals
            active_goals_total = Decimal("0")
            goals = goal_res.scalars().all()
            for g in goals:
                amt = to_decimal(getattr(g, "monthly_contribution", 0))
                active_goals_total += amt
                # Add goals to ledger items
                all_obligations.append(IdentifiedObligation(
                    id=f"goal-{g.id}",
                    title=f"Goal: {g.name}",
                    amount=amt,
                    due_date=date.today() + timedelta(days=15),
                    type="GOAL",
                    status="PROJECTED",
                    category="Goal",
                    sub_category=getattr(g, "category", "Savings")
                ))
            
            total_frozen = calculate_frozen_funds(unpaid_bills_total, total_projected_surety, unbilled_cc, active_goals_total)
            
            return FrozenFundsBreakdown(
                unpaid_bills=unpaid_bills_total,
                projected_surety=total_projected_surety,
                unbilled_cc=unbilled_cc,
                active_goals=active_goals_total,
                total_frozen=total_frozen,
                obligations=all_obligations,
                card_exposure=cc_exposure_data["items"],
                card_breakdown=cc_exposure_data["card_breakdown"]
            )


        except Exception as e:
            logger.error(f"Error calculating burden: {e}")
            # Return safe zeros to prevent 500
            zero = Decimal("0.00")
            return FrozenFundsBreakdown(
                unpaid_bills=zero,
                projected_surety=zero,
                unbilled_cc=zero,
                active_goals=zero,
                total_frozen=zero
            )
    
    # Global memory cache for Safe-to-Spend results
    _safe_spend_cache: Dict[UUID, tuple] = {} # user_id -> (result, timestamp, cached_date)
    SAFE_SPEND_TTL = 1800 # 30 minutes (invalidated proactively on transaction/obligation changes and date rollover)

    @classmethod
    def invalidate_safe_spend_cache(cls, user_id: Optional[UUID] = None):
        """Invalidate Safe-to-Spend cache for a specific user or all users."""
        try:
            if user_id:
                cls._safe_spend_cache.pop(user_id, None)
            else:
                cls._safe_spend_cache.clear()
        except Exception as e:
            logger.warning(f"Error invalidating safe spend cache: {e}")

    async def calculate_safe_to_spend_amount(self, db: AsyncSession, user_id: UUID, days_till_salary: Optional[int] = None) -> SafeToSpendResponse:
        """Calculate the amount the user can safely spend until next salary."""
        # 0. Check Hot Cache
        now = time.time()
        today = self._get_today()
        if user_id in self._safe_spend_cache:
            entry = self._safe_spend_cache[user_id]
            if len(entry) == 3:
                res_obj, timestamp, cached_date = entry
                # Invalidate if calendar date changed (midnight rollover) or TTL expired
                if cached_date == today and (now - timestamp < self.SAFE_SPEND_TTL):
                    return res_obj
            elif len(entry) == 2:
                res_obj, timestamp = entry
                if now - timestamp < self.SAFE_SPEND_TTL:
                    return res_obj

        try:
            # Calculate days till salary (1st of next month)
            today = self._get_today()
            if today.day == 1:
                # If today is 1st, assume salary already received, buffer till next month's 1st
                days_till_salary = 30  # Approximate
            else:
                # Days remaining in current month
                import calendar
                _, last_day = calendar.monthrange(today.year, today.month)
                days_till_salary = last_day - today.day + 1
            
            # 1. Prepare combined query to fetch everything in ONE trip
            today_date = self._get_today()
            thirty_days_ago = today_date - timedelta(days=30)
            
            # Subquery for discretionary sum
            discretionary_sub = (
                select(func.sum(Transaction.amount))
                .where(Transaction.user_id == user_id)
                .where(Transaction.category.notin_(["Income", "Investment", "Housing", "Bill Payment", "Transfer", "EMI", "Loan", "Insurance", "Misc"]))
                .where(func.lower(Transaction.sub_category) != "credit card payment")
                .where(Transaction.is_surety == False)
                .where(func.abs(Transaction.amount) <= 5000)
                .where(Transaction.transaction_date >= thirty_days_ago)
                .where(Transaction.transaction_date <= today_date)
                .scalar_subquery()
            )

            # Subquery for Goals
            goal_sub = (
                select(cast(func.coalesce(func.sum(Goal.monthly_contribution), 0), Numeric(12, 2)))
                .where(Goal.user_id == user_id)
                .where(Goal.is_active == True)
                .scalar_subquery()
            )

            # Subquery for unbilled CC
            # We only count UNSETTLED and NON-SURETY transactions to avoid double counting with obligations
            unbilled_cc_sub = (
                select(func.sum(Transaction.amount))
                .where(Transaction.user_id == user_id)
                .where(Transaction.category != "Income")
                .where(Transaction.account_type == AccountType.CREDIT_CARD)
                .where(Transaction.is_settled == False)
                .where(Transaction.is_surety == False)
                .scalar_subquery()
            )

            # Mega query: Total Balance, Txn Count, Discretionary Sum, Goals, and Unbilled CC
            mega_stmt = (
                select(
                    func.sum(Transaction.amount).label("balance"),
                    func.count(Transaction.id).label("txn_count"),
                    discretionary_sub.label("discretionary_sum"),
                    goal_sub.label("goals_total"),
                    unbilled_cc_sub.label("unbilled_cc")
                )
                .where(Transaction.user_id == user_id)
                .where(Transaction.account_type.in_([AccountType.CASH, AccountType.SAVINGS]))
            )

            # 2. Execute sequentially - only 2 main hits: Mega + Ledger + CC Exposure
            mega_res = (await db.execute(mega_stmt)).one()
            # We still need the ledger for specific unpaid bills and projections
            ledger_data = await self.bill_service.get_obligations_ledger(db, user_id, days_ahead=days_till_salary)
            cc_exposure_data = await self.cc_service.get_card_exposure_ledger(db, user_id)
            
            # 3. Process results
            current_balance = to_decimal(mega_res.balance)
            total_transactions = mega_res.txn_count or 0
            is_new_user = total_transactions == 0
            total_discretionary_30d = abs(to_decimal(mega_res.discretionary_sum))
            
            # Extract combined burden components
            unpaid_bills = to_decimal(ledger_data.get("unpaid_total"))
            projected_surety = to_decimal(ledger_data.get("projected_total"))
            unbilled_cc = to_decimal(cc_exposure_data.get("total_exposure"))
            active_goals = to_decimal(mega_res.goals_total)
            
            total_frozen = unpaid_bills + projected_surety + unbilled_cc + active_goals

            all_obligations = list(ledger_data.get("items", []))
            if active_goals > 0:
                from app.features.analytics.schemas import IdentifiedObligation
                goal_stmt = (
                    select(Goal)
                    .where(Goal.user_id == user_id)
                    .where(Goal.is_active == True)
                )
                goal_res = await db.execute(goal_stmt)
                for g in goal_res.scalars().all():
                    amt = to_decimal(getattr(g, "monthly_contribution", 0))
                    all_obligations.append(IdentifiedObligation(
                        id=f"goal-{g.id}",
                        title=f"Goal: {g.name}",
                        amount=amt,
                        due_date=today + timedelta(days=15),
                        type="GOAL",
                        status="PROJECTED",
                        category="Goal",
                        sub_category=getattr(g, "category", "Savings")
                    ))
            
            frozen_breakdown = FrozenFundsBreakdown(
                unpaid_bills=unpaid_bills,
                projected_surety=projected_surety,
                unbilled_cc=unbilled_cc,
                active_goals=active_goals,
                total_frozen=total_frozen,
                obligations=all_obligations,
                card_exposure=cc_exposure_data["items"],
                card_breakdown=cc_exposure_data["card_breakdown"]
            )
            
            # Calculate average daily discretionary expense
            avg_daily_discretionary = total_discretionary_30d / Decimal("30")
            
            # Buffer = Average daily discretionary × days till salary
            buffer = avg_daily_discretionary * Decimal(str(days_till_salary))
            
            # Only enforce minimum buffer if user has positive balance
            if current_balance > 0:
                min_buffer = Decimal("500")
                buffer = max(buffer, min_buffer)
            else:
                # No/negative balance means no buffer needed
                buffer = Decimal("0")
            
            # Set method for display
            buffer_method = "average"
            buffer_confidence = "medium"
            
            # Calculate safe-to-spend
            # If balance is zero or negative, safe_to_spend should be 0 (can't spend what you don't have)
            if current_balance <= 0:
                safe_amount = Decimal("0")
            else:
                safe_amount = current_balance - frozen_breakdown.total_frozen - buffer
                # Cap at 0 minimum (can't spend negative amounts)
                safe_amount = max(Decimal("0"), safe_amount)
            
            # Calculate buffer as percentage for response (for UI display)
            buffer_percentage = float(buffer / current_balance) if current_balance > 0 else 0.0
            
            # Format salary date for display
            next_month = today.replace(day=1) + timedelta(days=32)
            salary_date = next_month.replace(day=1)
            salary_str = salary_date.strftime("%b %d")
            
            # Generate recommendation based on user state
            status = "success"
            
            if is_new_user:
                recommendation = "👋 Welcome! Add your first transaction to start tracking your finances."
                status = "success"
            elif current_balance < 0:
                deficit = abs(current_balance)
                recommendation = f"📉 Balance is ₹{deficit:.0f} in deficit. Add income to recover."
                status = "negative"
            elif current_balance == 0:
                recommendation = "⚠️ No liquid balance available. Please add income transactions."
                status = "warning"
            elif safe_amount == 0:
                overextended = frozen_breakdown.total_frozen + buffer - current_balance
                recommendation = f"🔒 Overextended by ₹{overextended:.0f}. Frozen + Buffer exceed balance."
                status = "critical"
            elif safe_amount < (current_balance * Decimal("0.20")):
                recommendation = f"⚡ Low capacity. ₹{buffer:.0f} reserved till salary ({salary_str})"
                status = "warning"
            else:
                recommendation = f"✅ Healthy! ₹{buffer:.0f} buffered till salary ({salary_str})"
                status = "success"
            
            response = SafeToSpendResponse(
                current_balance=current_balance,
                frozen_funds=frozen_breakdown,
                buffer_amount=buffer,
                buffer_percentage=buffer_percentage,
                safe_to_spend=safe_amount,
                recommendation=recommendation,
                status=status
            )
            
            # Update Hot Cache (includes calculation date to auto-invalidate on midnight rollover)
            self._safe_spend_cache[user_id] = (response, time.time(), today)
            return response
        except Exception as e:
            logger.error(f"Error calculating safe to spend: {e}")
            # ... (error handling code remains the same) ...
            # Return safe default
            zero = Decimal("0.00")
            empty_breakdown = FrozenFundsBreakdown(
                unpaid_bills=zero,
                projected_surety=zero,
                unbilled_cc=zero,
                active_goals=zero,
                total_frozen=zero
            )
            return SafeToSpendResponse(
                current_balance=zero,
                frozen_funds=empty_breakdown,
                buffer_amount=zero,
                buffer_percentage=0.0,
                safe_to_spend=zero,
                recommendation="⚠️ Unable to calculate. Please check system logs.",
                status="warning"
            )

    async def debug_buffer_Calculation(self, db: AsyncSession, user_id: UUID):
        """Debug method to show WHAT is being included in buffer calculation."""
        today_date = self._get_today()
        thirty_days_ago = today_date - timedelta(days=30)
        
        # EXACT SAME logic as calculation
        stmt = (
            select(Transaction)
            .where(Transaction.user_id == user_id)
            .where(Transaction.category.notin_(["Income", "Investment", "Housing", "Bill Payment", "Transfer", "EMI", "Loan", "Insurance", "Misc"]))
            .where(func.lower(Transaction.sub_category) != "credit card payment")
            .where(Transaction.is_surety == False)
            .where(func.abs(Transaction.amount) <= 5000)  # Exclude large one-off purchases > 5k
            .where(Transaction.transaction_date >= thirty_days_ago)
            .where(Transaction.transaction_date <= today_date)
            .order_by(Transaction.amount) # Sort by amount (negative first = biggest spenders)
        )
        
        result = await db.execute(stmt)
        txns = result.scalars().all()
        
        total = sum(abs(t.amount) for t in txns)
        
        return {
            "total_discretionary_30d": total,
            "daily_average": total / 30,
            "count": len(txns),
            "transactions": [
                {
                    "date": t.transaction_date,
                    "amount": t.amount,
                    "merchant": t.merchant_name,
                    "category": t.category,
                    "sub_category": t.sub_category
                }
                for t in txns
            ]
        }

    async def get_monthly_summary(
        self,
        db: AsyncSession,
        user_id: UUID,
        month: Optional[int] = None,
        year: Optional[int] = None,
        scope: str = "month"
    ) -> MonthlySummaryResponse:
        import datetime
        
        target_date = self._get_today()
        if month and year:
            target_date = date(year, month, 1)
        
        # Determine date range based on scope
        if scope == "day":
            start_date = target_date
            end_date = target_date
            period_label = start_date.strftime("%d %B %Y")
        elif scope == "year":
            date_range = get_year_date_range(target_date)
            start_date = date_range["year_start"]
            end_date = date_range["year_end"]
            period_label = str(start_date.year)
        elif scope == "all":
            # For all time, start from year 2000
            start_date = date(2000, 1, 1)
            end_date = date(2100, 12, 31)
            period_label = "All Time"
        else:
            # Default to month
            date_range = get_month_date_range(target_date)
            start_date = date_range["month_start"]
            end_date = date_range["month_end"]
            period_label = start_date.strftime("%B")

        # Consolidated Summary Query adhering to strict Accrual vs Cash Accounting:
        # Consolidated Summary Query adhering to strict Accrual vs Cash Accounting:
        # 1. DIRECT_EXPENSE: Outflow from liquid accounts (SAVINGS, CASH) for goods/services (strictly excluding Investments & CC payments)
        # 2. CREDIT_EXPENSE: Outflow from liability accounts (CREDIT_CARD) for goods/services (strictly excluding Investments & CC payments)
        # 3. DEBT_TRANSFER: Movement from liquid account to settle credit card liability (Sub Category = "Credit Card Payment", Account = SAVINGS/CASH)
        # 4. CAPITAL_OUTFLOW: Capital moved from liquid accounts into wealth accumulation / investments (Category = "Investment", Account = SAVINGS/CASH)
        # 5. Liquid Inflows: Inflows to SAVINGS/CASH
        is_liquid = Transaction.account_type.in_([AccountType.SAVINGS, AccountType.CASH])
        is_cc = Transaction.account_type == AccountType.CREDIT_CARD
        is_cc_payment = func.lower(Transaction.sub_category) == "credit card payment"
        is_transfer = Transaction.category == "Transfer"
        is_broker_deposit = (Transaction.category == "Transfer") & (Transaction.sub_category == "Broker Wallet Deposit")
        is_broker_withdrawal = (Transaction.category == "Transfer") & (Transaction.sub_category == "Broker Wallet Withdrawal")
        is_investment = (Transaction.category == "Investment") | Transaction.category.in_(
            select(Category.name).where(Category.type == "INVESTMENT")
        )
        is_outflow = Transaction.amount < 0
        is_inflow = (Transaction.category == "Income") | (Transaction.amount > 0)

        liquid_inflows_case = case(
            ((is_liquid & is_inflow & ~is_cc_payment & ~is_transfer), Transaction.amount),
            else_=0
        )
        direct_expense_case = case(
            ((is_liquid & (Transaction.category != "Income") & ~is_investment & ~is_cc_payment & ~is_transfer & is_outflow), func.abs(Transaction.amount)),
            else_=0
        )
        credit_expense_case = case(
            ((is_cc & (Transaction.category != "Income") & ~is_investment & ~is_cc_payment & ~is_transfer & is_outflow), func.abs(Transaction.amount)),
            else_=0
        )
        debt_transfer_case = case(
            ((is_liquid & is_cc_payment & is_outflow), func.abs(Transaction.amount)),
            else_=0
        )
        capital_outflow_case = case(
            ((is_liquid & (is_investment | is_broker_deposit) & is_outflow), func.abs(Transaction.amount)),
            ((is_liquid & is_broker_withdrawal & is_inflow), -Transaction.amount),
            else_=0
        )
        unsettled_credit_case = case(
            ((is_cc & (Transaction.category != "Income") & ~is_investment & ~is_cc_payment & ~is_transfer & is_outflow & (Transaction.is_settled == False)), func.abs(Transaction.amount)),
            else_=0
        )

        summary_stmt = (
            select(
                func.coalesce(func.sum(liquid_inflows_case), 0).label("liquid_inflows"),
                func.coalesce(func.sum(direct_expense_case), 0).label("direct_expense"),
                func.coalesce(func.sum(credit_expense_case), 0).label("credit_expense"),
                func.coalesce(func.sum(debt_transfer_case), 0).label("debt_transfer"),
                func.coalesce(func.sum(capital_outflow_case), 0).label("capital_outflow"),
                func.coalesce(func.sum(unsettled_credit_case), 0).label("unsettled_credit")
            )
            .where(Transaction.user_id == user_id)
            .where(Transaction.transaction_date >= start_date)
            .where(Transaction.transaction_date <= end_date)
        )
        
        res = (await db.execute(summary_stmt)).one()
        
        total_income = res.liquid_inflows or Decimal("0")
        direct_expense = res.direct_expense or Decimal("0")
        credit_expense = res.credit_expense or Decimal("0")
        debt_transfer = res.debt_transfer or Decimal("0")
        capital_investments = res.capital_outflow or Decimal("0")
        unsettled_credit = res.unsettled_credit or Decimal("0")
        
        # A. Accrual View ("Lifestyle Consumption Burn" / "Expenses Incurred"):
        # Formula: SUM(DIRECT_EXPENSE) + SUM(CREDIT_EXPENSE)
        # Rule: Strictly EXCLUDE all DEBT_TRANSFER (Balance sheet settlement) and CAPITAL_OUTFLOW (Wealth building).
        accrual_expense = direct_expense + credit_expense
        
        # B. Prior Settlement ("Debt Servicing"):
        # Formula: SUM(DEBT_TRANSFER)
        prior_period_settlement = debt_transfer
        
        # C. Cash Outflow Ledger ("Actual Liquid Cash Drain"):
        # Formula: SUM(DIRECT_EXPENSE) + SUM(DEBT_TRANSFER) + SUM(CAPITAL_OUTFLOW)
        # Represents: The total liquid cash that exited bank and cash accounts during this period.
        cash_outflow = direct_expense + debt_transfer + capital_investments
        
        # D. Gross Liquid Balance:
        # Formula: (Inflows to SAVINGS/CASH) - (DIRECT_EXPENSE + DEBT_TRANSFER + CAPITAL_OUTFLOW)
        gross_liquid_balance = total_income - cash_outflow
        
        # E. Cumulative Liquid Account Balance (Bank + Cash) up to end of this period:
        cum_stmt = (
            select(func.coalesce(func.sum(Transaction.amount), Decimal("0")))
            .where(Transaction.user_id == user_id)
            .where(Transaction.account_type.in_([AccountType.CASH, AccountType.SAVINGS]))
            .where(Transaction.transaction_date <= end_date)
        )
        cum_res = await db.scalar(cum_stmt)
        cumulative_liquid_balance = cum_res or Decimal("0")
        
        period_key = start_date.strftime("%Y-%m")

        liquidity_summary = LiquiditySummary(
            total_cash_outflow=cash_outflow,
            breakdown=LiquidityBreakdown(
                direct_lifestyle_expenses=direct_expense,
                capital_investments=capital_investments,
                debt_settlements=debt_transfer
            )
        )
        accrual_burn_summary = AccrualBurnSummary(
            true_consumption_burn=accrual_expense,
            unsettled_credit_liability=unsettled_credit
        )
        asset_movement = AssetMovement(
            capital_allocated_to_assets=capital_investments
        )

        return MonthlySummaryResponse(
            period=period_key,
            total_income=total_income,
            total_expense=accrual_expense,
            balance=gross_liquid_balance,
            month=period_label,
            year=target_date.year,
            current_period_expense=accrual_expense,
            prior_period_settlement=prior_period_settlement,
            direct_expense=direct_expense,
            credit_expense=credit_expense,
            capital_investments=capital_investments,
            cash_outflow=cash_outflow,
            gross_liquid_balance=gross_liquid_balance,
            cumulative_liquid_balance=cumulative_liquid_balance,
            liquidity_summary=liquidity_summary,
            accrual_burn_summary=accrual_burn_summary,
            asset_movement=asset_movement
        )

    async def get_spend_trends(
        self,
        db: AsyncSession,
        user_id: UUID,
        days: int = 30,
        frequency: str = "daily"
    ):
        """Get spending trends for the last N days/weeks/months."""
        from app.features.analytics.schemas import SpendTrendPoint, SpendTrendResponse
        
        today = self._get_today()
        
        if frequency == "monthly":
            # Group by month for last 6 months
            start_date = (today.replace(day=1) - timedelta(days=180)).replace(day=1)
            date_field = func.date_trunc('month', Transaction.transaction_date)
            limit_points = 6
        elif frequency == "weekly":
            # Group by week for last 12 weeks
            start_date = today - timedelta(weeks=12)
            date_field = func.date_trunc('week', Transaction.transaction_date)
            limit_points = 12
        else:
            # Default Daily
            start_date = today - timedelta(days=days + 5)
            date_field = Transaction.transaction_date
            limit_points = days

        stmt = (
            select(
                date_field.label("date"),
                func.sum(func.abs(Transaction.amount)).label("amount")
            )
            .where(Transaction.user_id == user_id)
            .where(Transaction.category.notin_(["Income", "Transfer"]))
            .where(func.lower(Transaction.sub_category) != "credit card payment")
            .where(Transaction.amount < 0)
            .where(Transaction.transaction_date >= start_date)
            .where(Transaction.transaction_date <= today)
            .group_by(date_field)
            .order_by(date_field)
        )
        
        result = await db.execute(stmt)
        data_points = result.all()
        
        if frequency == "daily":
            # Apply 3-day rolling average for daily
            trends_map = {row.date: row.amount for row in data_points}
            all_daily = []
            full_start = today - timedelta(days=days + 2)
            for i in range(days + 3):
                d = full_start + timedelta(days=i)
                all_daily.append({"date": d, "amount": trends_map.get(d, Decimal("0"))})
            
            final_trends = []
            for i in range(2, len(all_daily)):
                d = all_daily[i]["date"]
                if d < today - timedelta(days=days - 1): continue
                avg_amount = (all_daily[i]["amount"] + all_daily[i-1]["amount"] + all_daily[i-2]["amount"]) / 3
                final_trends.append(SpendTrendPoint(date=d, amount=avg_amount))
            return SpendTrendResponse(trends=final_trends)

        # For Weekly and Monthly, just return the data points
        return SpendTrendResponse(trends=[
            SpendTrendPoint(date=row.date if isinstance(row.date, date) else row.date.date(), amount=row.amount)
            for row in data_points
        ])

    async def get_category_trends(
        self,
        db: AsyncSession,
        user_id: UUID,
        months: int = 6
    ) -> CategoryTrendsResponse:
        """
        Get category-by-category spending & investment trends across all recent months.
        Includes all expense categories and investments.
        """
        today = self._get_today()
        start_year = today.year
        start_month = today.month - (months - 1)
        while start_month <= 0:
            start_month += 12
            start_year -= 1
        start_date = date(start_year, start_month, 1)

        month_field = func.date_trunc('month', Transaction.transaction_date)
        stmt = (
            select(
                month_field.label("month_dt"),
                Transaction.category.label("category"),
                func.sum(func.abs(Transaction.amount)).label("total")
            )
            .where(Transaction.user_id == user_id)
            .where(Transaction.category.notin_(["Income", "Transfer"]))
            .where(func.lower(Transaction.sub_category) != "credit card payment")
            .where(Transaction.amount < 0)
            .where(Transaction.transaction_date >= start_date)
            .where(Transaction.transaction_date <= today)
            .group_by(month_field, Transaction.category)
            .order_by(month_field)
        )

        result = await db.execute(stmt)
        rows = result.all()

        # Build sequential list of month dates from start_date to today
        month_keys = []
        curr_y, curr_m = start_year, start_month
        while (curr_y < today.year) or (curr_y == today.year and curr_m <= today.month):
            month_keys.append((curr_y, curr_m))
            curr_m += 1
            if curr_m > 12:
                curr_m = 1
                curr_y += 1

        data_map: Dict[str, Dict[str, Decimal]] = {}
        all_categories = set()

        for row in rows:
            dt = row.month_dt
            if hasattr(dt, 'date'):
                dt = dt.date()
            key = dt.strftime("%Y-%m")
            cat = (row.category or "Other").strip()
            amt = abs(Decimal(str(row.total or 0)))
            if key not in data_map:
                data_map[key] = {}
            data_map[key][cat] = amt
            all_categories.add(cat)

        # Sort categories putting "Investment" first, then highest volume
        category_totals: Dict[str, Decimal] = {}
        for m_dict in data_map.values():
            for c, a in m_dict.items():
                category_totals[c] = category_totals.get(c, Decimal(0)) + a

        sorted_categories = sorted(
            list(all_categories),
            key=lambda c: (0 if c.lower() == 'investment' else 1, -category_totals.get(c, Decimal(0)))
        )

        trends = []
        month_labels = []

        for y, m in month_keys:
            d_obj = date(y, m, 1)
            key = d_obj.strftime("%Y-%m")
            label = d_obj.strftime("%b '%y")
            month_labels.append(label)
            cat_data = data_map.get(key, {})
            m_total = sum(cat_data.values(), Decimal(0))

            trends.append(
                CategoryTrendMonth(
                    month=key,
                    month_label=label,
                    categories={c: cat_data.get(c, Decimal(0)) for c in sorted_categories},
                    total=m_total
                )
            )

        return CategoryTrendsResponse(
            months=month_labels,
            categories=sorted_categories,
            trends=trends
        )
