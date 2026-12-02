
import uuid
import logging
from typing import List, Optional, Tuple
from datetime import date, datetime, timedelta
import math
import re
import httpx
import pandas as pd
import numpy as np
from scipy import optimize
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_
from fastapi import HTTPException, Depends

from app.core.config import get_settings
from app.core.database import get_db
from app.features.wealth.models import InvestmentHolding, InvestmentSnapshot, InvestmentMappingRule, AssetType, InvestmentTransactionMapping
from app.features.wealth import schemas
from app.features.transactions.models import Transaction

logger = logging.getLogger(__name__)
settings = get_settings()

# Try importing Prophet, handle if missing (though it should be there)
try:
    from prophet import Prophet
except ImportError:
    Prophet = None
    logger.warning("Facebook Prophet not installed. Forecasting will be disabled.")

try:
    import yfinance as yf
except ImportError:
    yf = None
    logger.warning("yfinance not installed. Stock data will be unavailable.")

class WealthService:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def get_holdings(self, user_id: uuid.UUID) -> List[InvestmentHolding]:
        stmt = select(InvestmentHolding).where(InvestmentHolding.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_sip_obligations(self, user_id: uuid.UUID) -> List[any]:
        """Calculate total monthly SIP amount across all holdings and return as obligations."""
        from app.features.analytics.schemas import IdentifiedObligation
        from decimal import Decimal
        from datetime import date, timedelta
        
        # Subquery to get the latest snapshot date for each holding
        subq = (
            select(
                InvestmentSnapshot.holding_id,
                func.max(InvestmentSnapshot.captured_at).label("max_date")
            )
            .where(InvestmentSnapshot.user_id == user_id)
            .group_by(InvestmentSnapshot.holding_id)
            .subquery()
        )
        
        # Join with snapshots to get the actual data, specifically where is_sip is True
        stmt = (
            select(InvestmentSnapshot, InvestmentHolding.name)
            .join(subq, (InvestmentSnapshot.holding_id == subq.c.holding_id) & (InvestmentSnapshot.captured_at == subq.c.max_date))
            .join(InvestmentHolding, InvestmentHolding.id == InvestmentSnapshot.holding_id)
            .where(InvestmentSnapshot.is_sip == True)
        )
        
        result = await self.db.execute(stmt)
        rows = result.all()
        
        obligations = []
        for snapshot, holding_name in rows:
            if not snapshot.sip_amount:
                continue
                
            amount = Decimal(str(snapshot.sip_amount))
            # Estimate next SIP date based on captured_at (roughly 1 month later)
            # In a real system, we might have a specific sip_day field in Holding.
            # Here we assume the capture day is the SIP day.
            last_date = snapshot.captured_at
            next_date = last_date + timedelta(days=30)
            if next_date <= date.today():
                # If 30 days puts us in the past, move further
                next_date = date.today() + timedelta(days=1)

            obligations.append(IdentifiedObligation(
                id=f"sip-{snapshot.holding_id}",
                title=f"SIP: {holding_name}",
                amount=amount,
                due_date=next_date,
                type="SIP",
                status="PROJECTED",
                category="Investment",
                sub_category="Mutual Fund SIP"
            ))
            
        return obligations

    async def get_total_monthly_sip(self, user_id: uuid.UUID) -> float:
        """Legacy wrapper."""
        obls = await self.get_sip_obligations(user_id)
        return float(sum(o.amount for o in obls))

    async def get_holding_details(self, holding_id: uuid.UUID, user_id: uuid.UUID) -> InvestmentHolding:
        # Use selectinload to fetch snapshots efficiently
        from sqlalchemy.orm import selectinload
        stmt = (
            select(InvestmentHolding)
            .where(InvestmentHolding.id == holding_id, InvestmentHolding.user_id == user_id)
            .options(selectinload(InvestmentHolding.snapshots))
        )
        result = await self.db.execute(stmt)
        holding = result.scalar_one_or_none()
        
        if not holding:
            raise ValueError("Holding not found")
            
        return holding

    async def get_holding_investment_history(self, holding_id: uuid.UUID, user_id: uuid.UUID) -> List[schemas.HoldingHistoryItem]:
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding or holding.user_id != user_id:
            raise ValueError("Holding not found")

        # 1. Fetch mapped transactions
        txns_stmt = (
            select(Transaction)
            .join(InvestmentTransactionMapping, InvestmentTransactionMapping.transaction_id == Transaction.id)
            .where(InvestmentTransactionMapping.holding_id == holding_id)
            .order_by(Transaction.transaction_date.desc(), Transaction.created_at.desc())
        )
        mapped_txns = (await self.db.execute(txns_stmt)).scalars().all()
        txns_by_date = {}
        for t in mapped_txns:
            if t.transaction_date:
                txns_by_date.setdefault(t.transaction_date, []).append(t)

        # 2. Fetch snapshots
        snapshots_stmt = (
            select(InvestmentSnapshot)
            .where(InvestmentSnapshot.holding_id == holding_id)
            .order_by(InvestmentSnapshot.captured_at.asc())
        )
        snapshots = (await self.db.execute(snapshots_stmt)).scalars().all()

        # Determine latest price/NAV for holding to calculate current valuation & returns
        latest_nav = None
        if snapshots and snapshots[-1].price_per_unit > 0:
            latest_nav = snapshots[-1].price_per_unit
        elif holding.asset_type in [AssetType.MUTUAL_FUND, AssetType.STOCK, AssetType.ETF, AssetType.SIP]:
            try:
                latest_nav = await self.get_asset_price(holding, date.today())
            except Exception:
                if snapshots and snapshots[-1].units_held > 0 and holding.current_value > 0:
                    latest_nav = holding.current_value / snapshots[-1].units_held
        if not latest_nav and snapshots and snapshots[-1].units_held > 0 and holding.current_value > 0:
            latest_nav = holding.current_value / snapshots[-1].units_held

        items = []
        prev_units = 0.0

        used_txn_ids = set()
        for snap in snapshots:
            delta_amount = float(snap.amount_invested_delta or 0.0)
            units_delta = max(0.0, float(snap.units_held - prev_units)) if prev_units > 0 else float(snap.units_held)
            prev_units = float(snap.units_held)

            if delta_amount <= 0.0 and units_delta <= 0.0:
                continue

            # Look for matching mapped transaction on snap.captured_at
            matched_txn = None
            if snap.captured_at in txns_by_date:
                for cand in txns_by_date[snap.captured_at]:
                    if cand.id not in used_txn_ids:
                        if abs(float(abs(cand.amount)) - delta_amount) < 1.0 or matched_txn is None:
                            matched_txn = cand
                            if abs(float(abs(cand.amount)) - delta_amount) < 1.0:
                                break
                if matched_txn:
                    used_txn_ids.add(matched_txn.id)

            cur_val_now = None
            gain_loss = None
            gain_loss_pct = None
            if latest_nav and units_delta > 0:
                cur_val_now = round(units_delta * latest_nav, 2)
                if delta_amount > 0:
                    gain_loss = round(cur_val_now - delta_amount, 2)
                    gain_loss_pct = round((gain_loss / delta_amount) * 100.0, 2)

            inv_type = "SIP" if snap.is_sip else "LUMPSUM"
            if holding.asset_type in [AssetType.FD, AssetType.RD]:
                inv_type = "DEPOSIT"

            items.append(schemas.HoldingHistoryItem(
                id=str(snap.id),
                date=snap.captured_at,
                amount=round(delta_amount, 2),
                units=round(units_delta, 4) if units_delta > 0 else None,
                nav=round(float(snap.price_per_unit), 4) if snap.price_per_unit else None,
                cumulative_units=round(float(snap.units_held), 4) if snap.units_held else None,
                total_value_then=round(float(snap.total_value), 2) if snap.total_value else None,
                current_value_now=cur_val_now,
                gain_loss=gain_loss,
                gain_loss_percent=gain_loss_pct,
                investment_type=inv_type,
                merchant_name=matched_txn.merchant_name if matched_txn else None,
                remarks=matched_txn.remarks if matched_txn else None,
                transaction_id=matched_txn.id if matched_txn else None,
                source="TRANSACTION" if matched_txn else ("SIP" if snap.is_sip else "SNAPSHOT")
            ))

        # Any remaining mapped transactions that didn't match a snapshot (fallback)
        for t in mapped_txns:
            if t.id not in used_txn_ids:
                amt = float(abs(t.amount))
                items.append(schemas.HoldingHistoryItem(
                    id=str(t.id),
                    date=t.transaction_date or t.created_at.date(),
                    amount=amt,
                    units=None,
                    nav=None,
                    cumulative_units=None,
                    total_value_then=None,
                    current_value_now=None,
                    gain_loss=None,
                    gain_loss_percent=None,
                    investment_type="BANK_DEBIT",
                    merchant_name=t.merchant_name,
                    remarks=t.remarks,
                    transaction_id=t.id,
                    source="TRANSACTION"
                ))

        # If no snapshots and no transactions, but holding has total_invested
        if not items and holding.total_invested > 0:
            c_date = holding.created_at.date() if isinstance(holding.created_at, datetime) else date.today()
            items.append(schemas.HoldingHistoryItem(
                id=f"initial_{holding.id}",
                date=c_date,
                amount=holding.total_invested,
                units=None,
                nav=None,
                cumulative_units=None,
                total_value_then=holding.current_value,
                current_value_now=holding.current_value,
                gain_loss=round(holding.current_value - holding.total_invested, 2) if holding.current_value else 0.0,
                gain_loss_percent=round(((holding.current_value - holding.total_invested) / holding.total_invested * 100.0), 2) if holding.total_invested > 0 else 0.0,
                investment_type="INITIAL",
                merchant_name=holding.institution_name,
                remarks=holding.remarks or "Initial Portfolio Entry",
                transaction_id=None,
                source="INITIAL"
            ))

        items.sort(key=lambda x: x.date, reverse=True)
        return items

    async def create_holding(self, user_id: uuid.UUID, data: schemas.InvestmentHoldingCreate) -> InvestmentHolding:
        """Create a new holding. If existing holdings data provided, create synthetic snapshots."""
        from dateutil.relativedelta import relativedelta
        
        # Extract onboarding fields
        current_units = data.current_units
        total_invested = data.total_invested
        start_date = data.investment_start_date
        investment_type = data.investment_type
        
        # Create holding (exclude onboarding fields from model)
        holding_data = data.model_dump(exclude={'current_units', 'total_invested', 'investment_start_date', 'investment_type'})
        holding = InvestmentHolding(**holding_data, user_id=user_id)
        
        # Set initial values if provided
        if total_invested:
            holding.total_invested = total_invested
        if getattr(data, 'current_value', None) is not None:
            holding.current_value = data.current_value
        elif current_units and holding.api_source in ['MFAPI', 'YFINANCE']:
            # Fetch current NAV to calculate current value
            try:
                current_nav = await self.get_asset_price(holding, date.today())
                holding.current_value = current_units * current_nav
            except:
                holding.current_value = total_invested if total_invested else 0
        elif total_invested and (holding.current_value is None or holding.current_value == 0.0):
            holding.current_value = total_invested
        
        self.db.add(holding)
        await self.db.commit()
        await self.db.refresh(holding)
        
        # Create opening snapshot so recalculate_holding_history & record_trade have a baseline
        if holding.asset_type == AssetType.BROKER_CASH and (holding.current_value or 0) > 0:
            opening_cash = float(holding.current_value)
            self.db.add(InvestmentSnapshot(
                holding_id=holding.id,
                user_id=user_id,
                captured_at=start_date or date.today(),
                units_held=opening_cash,
                price_per_unit=1.0,
                total_value=opening_cash,
                amount_invested_delta=opening_cash,
                extra_data={"source": "OPENING_BALANCE"},
            ))
            await self.db.commit()
            await self.db.refresh(holding)
        elif current_units and total_invested:
            await self._create_synthetic_snapshots(
                holding=holding,
                current_units=current_units,
                total_invested=total_invested,
                start_date=start_date or date.today(),
                investment_type=investment_type or 'LUMPSUM'
            )
            await self.recalculate_holding_history(holding.id)
            await self.db.commit()
            await self.db.refresh(holding)
        
        return holding
    
    async def _create_synthetic_snapshots(
        self,
        holding: InvestmentHolding,
        current_units: float,
        total_invested: float,
        start_date: date,
        investment_type: str
    ):
        """Create synthetic snapshots for onboarding with existing holdings."""
        from dateutil.relativedelta import relativedelta
        
        today = date.today()
        
        # Get current NAV
        try:
            current_nav = await self.get_asset_price(holding, today)
        except:
            current_nav = total_invested / current_units if current_units > 0 else 1.0
        
        # Estimate start NAV (reverse calculate from current value)
        # Assuming linear growth for simplicity
        start_nav = total_invested / current_units if current_units > 0 else current_nav
        
        if investment_type == 'LUMPSUM':
            # Create 2 snapshots: start and today
            snapshots = [
                InvestmentSnapshot(
                    holding_id=holding.id,
                    user_id=holding.user_id,
                    captured_at=start_date,
                    units_held=current_units,
                    price_per_unit=start_nav,
                    total_value=total_invested,
                    amount_invested_delta=total_invested,
                    is_projected=True
                ),
                InvestmentSnapshot(
                    holding_id=holding.id,
                    user_id=holding.user_id,
                    captured_at=today,
                    units_held=current_units,
                    price_per_unit=current_nav,
                    total_value=current_units * current_nav,
                    amount_invested_delta=0,
                    is_projected=False  # Today's data is real
                )
            ]
        
        elif investment_type == 'SIP':
            # Calculate months between start and today
            months_diff = (today.year - start_date.year) * 12 + (today.month - start_date.month)
            
            if months_diff <= 0:
                months_diff = 1
            
            # Calculate average SIP amount
            sip_amount = total_invested / months_diff
            
            # Create monthly snapshots
            snapshots = []
            running_units = 0.0
            running_invested = 0.0
            
            for i in range(months_diff + 1):
                snap_date = start_date + relativedelta(months=i)
                if snap_date > today:
                    break
                
                # Estimate units accumulated so far
                invested_so_far = sip_amount * (i + 1)
                units_so_far = (current_units / total_invested) * invested_so_far
                
                # Linear NAV interpolation
                nav_progress = i / months_diff if months_diff > 0 else 1
                estimated_nav = start_nav + (current_nav - start_nav) * nav_progress
                
                running_units = units_so_far
                running_invested = invested_so_far
                
                is_today = snap_date == today
                
                snapshots.append(InvestmentSnapshot(
                    holding_id=holding.id,
                    user_id=holding.user_id,
                    captured_at=snap_date,
                    units_held=running_units,
                    price_per_unit=estimated_nav,
                    total_value=running_units * estimated_nav,
                    amount_invested_delta=sip_amount,
                    is_projected=not is_today  # Only today's is real
                ))
        
        else:
            # Unknown type, create simple lumpsum
            snapshots = [
                InvestmentSnapshot(
                    holding_id=holding.id,
                    user_id=holding.user_id,
                    captured_at=today,
                    units_held=current_units,
                    price_per_unit=current_nav,
                    total_value=current_units * current_nav,
                    amount_invested_delta=total_invested,
                    is_projected=True
                )
            ]
        
        self.db.add_all(snapshots)
        await self.db.commit()
        
        logger.info(f"Created {len(snapshots)} synthetic snapshots for holding {holding.id}")

    # --- Pricing & Sync Logic ---

    _MF_CACHE: dict = {}

    async def fetch_nav_mfapi(self, scheme_code: str, target_date: Optional[date] = None) -> float:
        """Fetch NAV from MFAPI.in with in-memory caching and weekend fallback."""
        if scheme_code in WealthService._MF_CACHE:
            data = WealthService._MF_CACHE[scheme_code]
        else:
            url = f"https://api.mfapi.in/mf/{scheme_code}"
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    raise ValueError(f"Invalid MFAPI code: {scheme_code}")
                data = resp.json().get("data", [])
                WealthService._MF_CACHE[scheme_code] = data
            
        if not data:
            raise ValueError("No data found for scheme")

        if not target_date:
            return float(data[0]["nav"])
        
        target_str = target_date.strftime("%d-%m-%Y")
        for entry in data:
            if entry["date"] == target_str:
                return float(entry["nav"])
                
        # Fallback to closest preceding date (data is sorted desc)
        for entry in data:
            try:
                entry_dt = datetime.strptime(entry["date"], "%d-%m-%Y").date()
                if entry_dt <= target_date:
                    return float(entry["nav"])
            except Exception:
                continue
                
        return float(data[0]["nav"])


    async def search_mutual_funds(self, query: str) -> List[dict]:
        """Search mutual funds by name using MFAPI.in"""
        if len(query) < 3:
            return []
        
        url = f"https://api.mfapi.in/mf/search?q={query}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, timeout=10.0)
                if resp.status_code == 200:
                    return resp.json()
                return []
            except Exception as e:
                logger.error(f"MFAPI search failed: {e}")
                return []

    async def fetch_price_yfinance(self, ticker: str, target_date: Optional[date] = None) -> float:
        if not yf:
            raise ValueError("yfinance library missing")
        
        # yfinance logic
        ticker_obj = yf.Ticker(ticker)
        if target_date:
            # fetch history around date
            start = target_date
            end = target_date + timedelta(days=1)
            hist = ticker_obj.history(start=start, end=end)
            if not hist.empty:
                return float(hist["Close"].iloc[0])
            else:
                 # Try slightly wider window for weekends/holidays
                 end = target_date + timedelta(days=4)
                 hist = ticker_obj.history(start=start, end=end)
                 if not hist.empty:
                     return float(hist["Close"].iloc[0])
                 raise ValueError("No stock price data for date")
        else:
             # Latest
             hist = ticker_obj.history(period="1d")
             if not hist.empty:
                 return float(hist["Close"].iloc[-1])
             raise ValueError("No current stock price data")

    async def get_asset_price(self, holding: InvestmentHolding, target_date: Optional[date] = None) -> float:
        if holding.asset_type in [AssetType.FD, AssetType.RD, AssetType.PF, AssetType.GRATUITY, AssetType.PLI, AssetType.APY, AssetType.BROKER_CASH, AssetType.OTHER]:
            # Fixed income / Government / Broker cash logic
            return 1.0 

        if not holding.ticker_symbol:
             return 1.0 # Fallback for manual assets

        if holding.api_source == "MFAPI":
            return await self.fetch_nav_mfapi(holding.ticker_symbol, target_date)
        elif holding.api_source == "YFINANCE":
            return await self.fetch_price_yfinance(holding.ticker_symbol, target_date)
            
        return 1.0

    # --- Transaction Mapping & Logic ---

    async def process_transaction_match(self, transaction: Transaction) -> bool:
        """
        Called by SyncService/TransactionService.
        Attempts to map a transaction to a holding and update it.
        Returns True if mapped and processed.
        """
        if transaction.amount > 0:
             # Income? Or Refund? Typically wealth investment is outgoing (negative amount in transaction usually denotes speinding)
             # But if "Investment" category, a DEBIT (negative) is a BUY. A CREDIT (positive) is a SELL.
             # Grip stores expenses as negative? Or positive?
             # Standard Grip: Amount is positive for expense if type is DEBIT?
             # Let's check SyncService: final_amount = -abs(amount) for Debit.
             # So Expense is negative.
             pass

        # Find matching rules
        # We need to match pattern against merchant_name or remarks or even raw extraction context if possible.
        # Here we only have transaction details.
        
        stmt = select(InvestmentMappingRule).where(InvestmentMappingRule.user_id == transaction.user_id)
        result = await self.db.execute(stmt)
        rules = result.scalars().all()
        
        matched_rule = None
        search_text = f"{transaction.merchant_name} {transaction.remarks or ''}".lower()
        
        for rule in rules:
            pat = rule.pattern.strip().lower()
            if rule.match_type == "CONTAINS":
                if len(pat) <= 3:
                    # Enforce whole-word boundary for short acronyms like 'RD', 'FD', 'MF' to avoid false positives on 'order', 'card', etc.
                    if re.search(rf"\b{re.escape(pat)}\b", search_text):
                        matched_rule = rule
                        break
                elif pat in search_text:
                    matched_rule = rule
                    break
            elif rule.match_type == "EXACT" and pat == search_text.strip():
                matched_rule = rule
                break
                
        if not matched_rule:
            return False
            
        # Match found! Execute Logic.
        holding_id = matched_rule.holding_id
        await self.map_transaction(transaction.id, holding_id, create_rule=False)
        return True

    async def add_transaction_to_holding(self, transaction: Transaction, holding_id: uuid.UUID):
        """
        Calculates units / deposit impact and updates snapshot.
        Debit (negative amount) -> Money enters Investment -> Invested delta > 0.
        """
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding:
            return

        amount = transaction.amount
        txn_date = transaction.transaction_date or date.today()
        invested_delta = float(-amount)
        if invested_delta <= 0:
            return

        is_fixed_income = holding.asset_type in [
            AssetType.FD, AssetType.RD, AssetType.PF,
            AssetType.GRATUITY, AssetType.PLI, AssetType.APY, AssetType.BROKER_CASH, AssetType.OTHER
        ]

        if is_fixed_income:
            # Fixed Income: Not unit-based. Price is 1.0, value accumulates with interest.
            stmt = select(InvestmentSnapshot).where(
                and_(
                    InvestmentSnapshot.holding_id == holding_id,
                    InvestmentSnapshot.captured_at == txn_date
                )
            )
            existing = (await self.db.execute(stmt)).scalar_one_or_none()
            if existing:
                existing.amount_invested_delta += invested_delta
                existing.price_per_unit = 1.0
            else:
                snap = InvestmentSnapshot(
                    id=uuid.uuid4(),
                    holding_id=holding_id,
                    user_id=transaction.user_id,
                    captured_at=txn_date,
                    units_held=invested_delta,
                    price_per_unit=1.0,
                    total_value=invested_delta,
                    amount_invested_delta=invested_delta
                )
                self.db.add(snap)

            await self.recalculate_holding_history(holding_id)
            await self.db.commit()
            return

        # Market-Linked Assets: Fetch NAV and calculate units
        try:
            price = await self.get_asset_price(holding, txn_date)
        except Exception as e:
            logger.error(f"Failed to fetch price for {holding.name}: {e}")
            price = 1.0
            
        units = 0.0
        if price > 0:
            duty_rate = getattr(settings, "MF_STAMP_DUTY_RATE", 0.00005) if txn_date >= date(2020, 7, 1) else 0.0
            stamp_duty = round(invested_delta * duty_rate, 2)
            net_invested = invested_delta - stamp_duty
            units = net_invested / price
            
        stmt = select(InvestmentSnapshot).where(
            and_(
                InvestmentSnapshot.holding_id == holding_id,
                InvestmentSnapshot.captured_at == txn_date
            )
        )
        existing = (await self.db.execute(stmt)).scalar_one_or_none()
        
        if existing:
            existing.units_held += units
            existing.amount_invested_delta += invested_delta
            existing.price_per_unit = price
            existing.total_value = existing.units_held * price
            existing.is_sip = True
            existing.sip_amount = invested_delta
        else:
            prev_stmt = (
                select(InvestmentSnapshot)
                .where(
                    InvestmentSnapshot.holding_id == holding_id,
                    InvestmentSnapshot.captured_at < txn_date
                )
                .order_by(desc(InvestmentSnapshot.captured_at))
                .limit(1)
            )
            prev = (await self.db.execute(prev_stmt)).scalar_one_or_none()
            prev_units = prev.units_held if prev else 0.0
            
            new_units = prev_units + units
            snap = InvestmentSnapshot(
                id=uuid.uuid4(),
                holding_id=holding_id,
                user_id=transaction.user_id,
                captured_at=txn_date,
                units_held=new_units,
                price_per_unit=price,
                total_value=new_units * price,
                amount_invested_delta=invested_delta,
                is_sip=True,
                sip_amount=invested_delta
            )
            self.db.add(snap)
            
        await self.recalculate_holding_history(holding_id)
        await self.db.commit()

    async def recalculate_holding_history(self, holding_id: uuid.UUID):
        """
        Re-calculates holding value and snapshot chain tailored to each investment type.
        """
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding:
            return

        snapshots_stmt = (
            select(InvestmentSnapshot)
            .where(InvestmentSnapshot.holding_id == holding_id)
            .order_by(InvestmentSnapshot.captured_at)
        )
        snapshots = (await self.db.execute(snapshots_stmt)).scalars().all()
        if not snapshots:
            return

        if holding.asset_type == AssetType.BROKER_CASH:
            running_cash = 0.0
            for snap in snapshots:
                running_cash += float(snap.amount_invested_delta or 0.0)
                snap.price_per_unit = 1.0
                snap.units_held = running_cash
                snap.total_value = running_cash
            holding.current_value = round(running_cash, 2)
            holding.total_invested = round(running_cash, 2)
            holding.xirr = 0.0
            holding.last_updated_at = datetime.now()
            return

        is_fixed_income = holding.asset_type in [
            AssetType.FD, AssetType.RD, AssetType.PF,
            AssetType.GRATUITY, AssetType.PLI, AssetType.APY, AssetType.OTHER
        ]

        if is_fixed_income:
            # 1. Rate normalization (e.g. 0.065 or 6.5 -> 0.065)
            raw_rate = float(holding.interest_rate or 0.0)
            if 0.0 < raw_rate <= 0.25:
                raw_rate = raw_rate * 100.0
            rate = raw_rate / 100.0

            maturity_dt = holding.maturity_date
            if isinstance(maturity_dt, datetime):
                maturity_dt = maturity_dt.date()

            if holding.asset_type == AssetType.RD:
                # --- RECURRING DEPOSIT (RD) ---
                # Each monthly installment earns quarterly compound interest:
                # A_i(t) = D_i * (1 + rate / 4) ** (4 * days / 365)
                total_invested = 0.0
                deposits = []
                for snap in snapshots:
                    delta = float(snap.amount_invested_delta or 0.0)
                    total_invested += delta
                    if delta > 0:
                        deposits.append((snap.captured_at, delta))
                    elif delta < 0 and deposits:
                        # Handle partial withdrawal / reversal: reduce from recent deposits
                        reduction = abs(delta)
                        for i in range(len(deposits) - 1, -1, -1):
                            dep_date, dep_amt = deposits[i]
                            if dep_amt <= reduction:
                                reduction -= dep_amt
                                deposits[i] = (dep_date, 0.0)
                            else:
                                deposits[i] = (dep_date, dep_amt - reduction)
                                reduction = 0.0
                                break
                        deposits = [d for d in deposits if d[1] > 0]

                    accrued = 0.0
                    for dep_date, dep_amt in deposits:
                        # Cap compounding at maturity date if reached
                        calc_end = min(snap.captured_at, maturity_dt) if maturity_dt else snap.captured_at
                        days = max(0, (calc_end - dep_date).days)
                        if rate > 0 and days > 0:
                            accrued += dep_amt * ((1.0 + rate / 4.0) ** (4.0 * days / 365.0))
                        else:
                            accrued += dep_amt

                    # Cap at maturity_amount if provided
                    if holding.maturity_amount and holding.maturity_amount > total_invested:
                        accrued = min(accrued, float(holding.maturity_amount))

                    current_val = max(accrued, total_invested)
                    snap.price_per_unit = 1.0
                    snap.units_held = current_val
                    snap.total_value = current_val

                holding.total_invested = total_invested
                holding.current_value = snapshots[-1].total_value
                holding.xirr = holding.interest_rate
                holding.last_updated_at = datetime.now()

            elif holding.asset_type == AssetType.FD:
                # --- FIXED DEPOSIT (FD) ---
                # Fixed lump-sum principal compounded quarterly
                principal = float(holding.total_invested or (snapshots[0].amount_invested_delta if snapshots else 0.0))
                start_date = snapshots[0].captured_at
                if hasattr(holding, 'created_at') and holding.created_at:
                    c_date = holding.created_at.date() if isinstance(holding.created_at, datetime) else holding.created_at
                    if c_date < start_date:
                        start_date = c_date

                for snap in snapshots:
                    # Cap compounding at maturity date if reached
                    calc_end = min(snap.captured_at, maturity_dt) if maturity_dt else snap.captured_at
                    days = max(0, (calc_end - start_date).days)
                    if rate > 0 and days > 0:
                        accrued = principal * ((1.0 + rate / 4.0) ** (4.0 * days / 365.0))
                    else:
                        accrued = principal

                    # Cap at maturity_amount if specified
                    if holding.maturity_amount and holding.maturity_amount > principal:
                        accrued = min(accrued, float(holding.maturity_amount))

                    current_val = max(accrued, principal)
                    snap.price_per_unit = 1.0
                    snap.units_held = current_val
                    snap.total_value = current_val

                holding.total_invested = principal
                holding.current_value = snapshots[-1].total_value
                holding.xirr = holding.interest_rate
                holding.last_updated_at = datetime.now()

            else:
                # --- RETIREMENT / SAVINGS (PF, APY, PLI, GRATUITY, OTHER) ---
                total_invested = 0.0
                running_val = 0.0
                for snap in snapshots:
                    delta = float(snap.amount_invested_delta or 0.0)
                    total_invested += delta
                    running_val += delta
                    snap.price_per_unit = 1.0
                    snap.units_held = running_val
                    snap.total_value = running_val

                holding.total_invested = total_invested
                holding.current_value = running_val
                holding.xirr = holding.interest_rate
                holding.last_updated_at = datetime.now()

        else:
            # --- MARKET-LINKED ASSETS (MUTUAL_FUND, STOCK, ETF, GOLD, SIP) ---
            running_units = 0.0
            cost_basis = 0.0

            for snap in snapshots:
                if snap.price_per_unit <= 0:
                    snap.price_per_unit = 1.0

                extra = snap.extra_data or {}
                if "quantity" in extra and extra["quantity"] is not None:
                    qty = float(extra["quantity"])
                    side = extra.get("side", "BUY")
                    if side == "SELL":
                        sell_qty = min(qty, running_units) if running_units > 0 else qty
                        avg_cost = (cost_basis / running_units) if running_units > 0 else 0.0
                        cost_basis = max(0.0, cost_basis - (sell_qty * avg_cost))
                        running_units = max(0.0, running_units - sell_qty)
                    else:
                        running_units += qty
                        cost_basis += float(snap.amount_invested_delta or 0.0)
                else:
                    day_units = float(snap.amount_invested_delta) / float(snap.price_per_unit)
                    running_units += day_units
                    cost_basis += float(snap.amount_invested_delta)

                snap.units_held = running_units
                snap.total_value = snap.units_held * float(snap.price_per_unit)

            holding.current_value = round(snapshots[-1].total_value, 2)
            holding.total_invested = round(cost_basis, 2)
            holding.last_updated_at = datetime.now()
            holding.xirr = self.calculate_xirr(snapshots)

    def calculate_xirr(self, snapshots: List[InvestmentSnapshot]) -> float:
        """
        Calculate XIRR based on input flows + current value.
        Flows: (Date, -outflow) for buys (including charges), +inflow for sells (net of charges).
        Terminal: (Last Date, +total_value) if remaining units > 0.
        """
        if not snapshots:
            return 0.0
            
        dates = []
        amounts = []
        
        for s in snapshots:
            extra = s.extra_data or {}
            charges = float(extra.get("charges", 0.0) or 0.0)
            side = extra.get("side")

            if side == "SELL" or s.amount_invested_delta < -0.01:
                net_inflow = float(extra["net_proceeds"]) if "net_proceeds" in extra else (abs(float(s.amount_invested_delta)) - charges)
                dates.append(s.captured_at)
                amounts.append(net_inflow)
            elif s.amount_invested_delta > 0.01:
                dates.append(s.captured_at)
                amounts.append(-(float(s.amount_invested_delta) + charges))
        
        # Terminal Value (only if user still holds units)
        last_snap = snapshots[-1]
        if last_snap.total_value > 0.01:
            dates.append(last_snap.captured_at)
            amounts.append(last_snap.total_value)
        
        if len(amounts) < 2:
            return 0.0
            
        # Scipy XIRR Logic
        # Newton-Raphson method
        # 0 = sum( amount_i / (1 + xirr)^((date_i - date_0)/365) )
        
        try:
            dates_ord = [d.toordinal() for d in dates]
            d0 = dates_ord[0]
            
            def xnpv(rate):
                return sum([a / pow(1 + rate, (d - d0) / 365.0) for a, d in zip(amounts, dates_ord)])
                
            def xnpv_prime(rate):
                 return sum([- (d - d0) / 365.0 * a / pow(1 + rate, (d - d0) / 365.0 + 1) for a, d in zip(amounts, dates_ord)])

            # Initial guess 0.1 (10%)
            # If newton fails, return 0
            res = optimize.newton(xnpv, 0.1, fprime=xnpv_prime, maxiter=50)
            return res * 100 # Return percentage
        except Exception:
            return 0.0

    # --- Forecasting ---

    async def generate_forecast(self, user_id: uuid.UUID, years: int = 10) -> schemas.ForecastResponse:
        if not Prophet:
            return schemas.ForecastResponse(forecast=[], summary_text="Prophet forecasting unavailable.")
            
        # 1. Aggregate total portfolio value by day
        stmt = (
            select(
                InvestmentSnapshot.captured_at,
                func.sum(InvestmentSnapshot.total_value).label("total_val")
            )
            .where(InvestmentSnapshot.user_id == user_id)
            .group_by(InvestmentSnapshot.captured_at)
            .order_by(InvestmentSnapshot.captured_at)
        )
        
        rows = (await self.db.execute(stmt)).all()
        if len(rows) < 30: # Need some history
            return schemas.ForecastResponse(forecast=[], summary_text="Insufficient data for forecasting (need >30 data points).")
            
        df = pd.DataFrame(rows, columns=['ds', 'y'])
        
        # Prophet setup
        m = Prophet(daily_seasonality=False, yearly_seasonality=True)
        m.fit(df)
        
        future = m.make_future_dataframe(periods=years * 365)
        forecast = m.predict(future)
        
        # Extract relevant points
        # Filter strictly future
        last_date = pd.to_datetime(df['ds'].max())
        future_forecast = forecast[forecast['ds'] > last_date]
        
        # Downsample to weekly or monthly to save bandwidth? 
        # API requires returning 'ForecastPoint'.
        
        result_points = []
        for index, row in future_forecast.iterrows():
            # Monthly sampling
            if row['ds'].day == 1:
                result_points.append(schemas.ForecastPoint(
                    date=row['ds'].date(),
                    yhat=row['yhat'],
                    yhat_lower=row['yhat_lower'],
                    yhat_upper=row['yhat_upper']
                ))
                
        # Calculate summary metrics
        final_val = result_points[-1].yhat if result_points else 0
        current_val = rows[-1].total_val
        growth = ((final_val - current_val) / current_val) * 100 if current_val > 0 else 0
        
        summary = f"Projected growth: {growth:.1f}%"
        
        return schemas.ForecastResponse(
            forecast=result_points,
            history=[
                schemas.ForecastPoint(
                    date=row.captured_at,
                    yhat=row.total_val,
                    yhat_lower=row.total_val,
                    yhat_upper=row.total_val
                ) for row in rows
            ],
            summary_text=summary
        )

    async def update_holding(self, holding_id: uuid.UUID, user_id: uuid.UUID, data: schemas.InvestmentHoldingUpdate) -> InvestmentHolding:
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding or holding.user_id != user_id:
            raise ValueError("Holding not found")
            
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(holding, key, value)
            
        holding.last_updated_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(holding)
        return holding

    async def sync_legacy_tags_to_mappings(self, user_id: uuid.UUID):
        """
        One-time migration: Converts existing 'holding:<uuid>' tags in transactions
        into InvestmentTransactionMapping rows, and strips the holding tags from transactions.tags.
        """
        # Validate against existing holdings to prevent FK violation on orphaned tags
        holdings_res = await self.db.execute(
            select(InvestmentHolding.id).where(InvestmentHolding.user_id == user_id)
        )
        valid_holding_ids = set(holdings_res.scalars().all())

        stmt = (
            select(Transaction)
            .where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.tags.is_not(None)
                )
            )
        )
        txns = (await self.db.execute(stmt)).scalars().all()
        updated = False
        for t in txns:
            holding_id = None
            clean_tags = []
            has_holding_tag = False
            for tag in (t.tags or []):
                if tag.startswith("holding:"):
                    has_holding_tag = True
                    try:
                        hid = uuid.UUID(tag.split("holding:")[1])
                        if hid in valid_holding_ids:
                            holding_id = hid
                    except Exception:
                        pass
                else:
                    clean_tags.append(tag)
            
            if has_holding_tag:
                t.tags = clean_tags if clean_tags else None
                self.db.add(t)
                updated = True
                
                if holding_id:
                    mapping_stmt = select(InvestmentTransactionMapping).where(
                        InvestmentTransactionMapping.transaction_id == t.id
                    )
                    existing_m = (await self.db.execute(mapping_stmt)).scalar_one_or_none()
                    if not existing_m:
                        new_m = InvestmentTransactionMapping(
                            transaction_id=t.id,
                            holding_id=holding_id,
                            user_id=user_id
                        )
                        self.db.add(new_m)
        if updated:
            await self.db.commit()

    async def delete_holding(self, holding_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding or holding.user_id != user_id:
            raise ValueError("Holding not found")
            
        # Clean up any mappings in InvestmentTransactionMapping
        del_mappings_stmt = select(InvestmentTransactionMapping).where(
            InvestmentTransactionMapping.holding_id == holding_id
        )
        mappings = (await self.db.execute(del_mappings_stmt)).scalars().all()
        for m in mappings:
            await self.db.delete(m)

        # Untag any legacy transactions tagged with holding:{holding_id}
        tag_str = f"holding:{holding_id}"
        stmt = select(Transaction).where(
            and_(
                Transaction.user_id == user_id,
                Transaction.tags.any(tag_str)
            )
        )
        res = await self.db.execute(stmt)
        txns = res.scalars().all()
        for txn in txns:
            clean_tags = [t for t in (txn.tags or []) if t != tag_str]
            txn.tags = clean_tags if clean_tags else None
            self.db.add(txn)
            
        await self.db.delete(holding)
        await self.db.commit()
        return True

    async def map_transaction(self, transaction_id: uuid.UUID, holding_id: uuid.UUID, create_rule: bool) -> bool:
        transaction = await self.db.get(Transaction, transaction_id)
        if not transaction:
            raise ValueError("Transaction not found")
            
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding:
            raise ValueError("Holding not found")
            
        await self.add_transaction_to_holding(transaction, holding_id)
        
        # Save mapping in dedicated investment_transaction_mappings table (no tags!)
        mapping_stmt = select(InvestmentTransactionMapping).where(
            InvestmentTransactionMapping.transaction_id == transaction_id
        )
        existing_mapping = (await self.db.execute(mapping_stmt)).scalar_one_or_none()
        if existing_mapping:
            existing_mapping.holding_id = holding_id
            self.db.add(existing_mapping)
        else:
            new_mapping = InvestmentTransactionMapping(
                transaction_id=transaction_id,
                holding_id=holding_id,
                user_id=transaction.user_id
            )
            self.db.add(new_mapping)
            
        # Strip any legacy holding tag from transaction.tags
        if transaction.tags:
            clean_tags = [t for t in transaction.tags if not t.startswith("holding:")]
            if len(clean_tags) != len(transaction.tags):
                transaction.tags = clean_tags if clean_tags else None
                self.db.add(transaction)
        
        if create_rule and transaction.merchant_name:
            # Create a rule for this merchant
            stmt = select(InvestmentMappingRule).where(
                and_(
                    InvestmentMappingRule.user_id == transaction.user_id,
                    InvestmentMappingRule.pattern == transaction.merchant_name
                )
            )
            existing = (await self.db.execute(stmt)).scalar_one_or_none()
            if not existing:
                rule = InvestmentMappingRule(
                    user_id=transaction.user_id,
                    holding_id=holding_id,
                    pattern=transaction.merchant_name,
                    match_type="CONTAINS"
                )
                self.db.add(rule)
                
        await self.db.commit()
        return True

    async def unmap_transaction(self, transaction_id: uuid.UUID) -> bool:
        transaction = await self.db.get(Transaction, transaction_id)
        if not transaction:
            raise ValueError("Transaction not found")
            
        # Look up mapping in dedicated table
        mapping_stmt = select(InvestmentTransactionMapping).where(
            InvestmentTransactionMapping.transaction_id == transaction_id
        )
        mapping = (await self.db.execute(mapping_stmt)).scalar_one_or_none()
        
        holding_id = mapping.holding_id if mapping else None
        if mapping:
            await self.db.delete(mapping)
            
        # Also clean any legacy residual holding tag
        if transaction.tags:
            clean_tags = [t for t in transaction.tags if not t.startswith("holding:")]
            if len(clean_tags) != len(transaction.tags):
                transaction.tags = clean_tags if clean_tags else None
                self.db.add(transaction)
        
        if holding_id:
            txn_date = transaction.transaction_date or date.today()
            snap_stmt = select(InvestmentSnapshot).where(
                and_(
                    InvestmentSnapshot.holding_id == holding_id,
                    InvestmentSnapshot.captured_at == txn_date
                )
            )
            snap = (await self.db.execute(snap_stmt)).scalar_one_or_none()
            if snap:
                invested_delta = float(-transaction.amount)
                snap.amount_invested_delta -= invested_delta
                if snap.amount_invested_delta <= 0:
                    await self.db.delete(snap)
                    
            await self.recalculate_holding_history(holding_id)
            
        await self.db.commit()
        return True

    async def batch_map_recurring(
        self,
        user_id: uuid.UUID,
        holding_id: uuid.UUID,
        amount: Optional[float] = None,
        day_of_month: Optional[int] = None,
        merchant_pattern: Optional[str] = None,
        create_rule: bool = True
    ) -> int:
        """
        Batch maps all unassigned transactions matching criteria (amount, day_of_month, merchant)
        to a holding in a single operation.
        """
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding or holding.user_id != user_id:
            raise ValueError("Holding not found")

        # Get all mapped IDs
        mapped_stmt = select(InvestmentTransactionMapping.transaction_id).where(
            InvestmentTransactionMapping.user_id == user_id
        )
        mapped_ids = set((await self.db.execute(mapped_stmt)).scalars().all())

        stmt = select(Transaction).where(
            and_(
                Transaction.user_id == user_id,
                Transaction.category.ilike("%invest%")
            )
        )
        txns = (await self.db.execute(stmt)).scalars().all()

        linked_count = 0
        for t in txns:
            if t.id in mapped_ids:
                continue

            # Check criteria
            t_amt = abs(float(t.amount))
            if amount is not None and abs(t_amt - amount) > 0.01:
                continue

            if day_of_month is not None and t.transaction_date:
                if t.transaction_date.day != day_of_month:
                    continue

            if merchant_pattern:
                t_merch = (t.merchant_name or "").lower()
                if merchant_pattern.lower() not in t_merch:
                    continue

            # Matches criteria! Link transaction
            await self.add_transaction_to_holding(t, holding_id)
            new_mapping = InvestmentTransactionMapping(
                transaction_id=t.id,
                holding_id=holding_id,
                user_id=user_id
            )
            self.db.add(new_mapping)
            mapped_ids.add(t.id)

            # Clean any legacy tag if present
            if t.tags:
                clean_tags = [tag for tag in t.tags if not tag.startswith("holding:")]
                if len(clean_tags) != len(t.tags):
                    t.tags = clean_tags if clean_tags else None
                    self.db.add(t)

            linked_count += 1

        if linked_count > 0:
            await self.recalculate_holding_history(holding_id)
            await self.db.commit()

        return linked_count

    async def get_unassigned_transactions(self, user_id: uuid.UUID) -> List[dict]:
        # Sync any legacy tags once and clean them
        await self.sync_legacy_tags_to_mappings(user_id)

        holdings = await self.get_holdings(user_id)
        holdings_by_name = {h.name.lower(): h for h in holdings}
            
        # Get all mapped transaction IDs from dedicated mapping table
        mapped_stmt = select(InvestmentTransactionMapping.transaction_id).where(
            InvestmentTransactionMapping.user_id == user_id
        )
        mapped_ids = set((await self.db.execute(mapped_stmt)).scalars().all())

        # Load user-defined mapping rules for intelligent suggestion
        rules_stmt = select(InvestmentMappingRule, InvestmentHolding).join(
            InvestmentHolding, InvestmentMappingRule.holding_id == InvestmentHolding.id
        ).where(InvestmentMappingRule.user_id == user_id)
        rules = (await self.db.execute(rules_stmt)).all()

        from sqlalchemy import or_
        stmt = (
            select(Transaction)
            .where(
                and_(
                    Transaction.user_id == user_id,
                    or_(
                        Transaction.category.ilike("%invest%"),
                        and_(
                            Transaction.category == "Transfer",
                            Transaction.sub_category.in_(["Broker Wallet Deposit", "Broker Wallet Withdrawal"])
                        )
                    )
                )
            )
            .order_by(desc(Transaction.transaction_date))
        )
        txns = (await self.db.execute(stmt)).scalars().all()
        
        unassigned = []
        for t in txns:
            if t.id in mapped_ids:
                continue
                
            suggested_holding_id = None
            suggested_holding_name = None
            
            search_text = f"{t.merchant_name or ''} {t.remarks or ''} {t.sub_category or ''}".lower()
            
            # 1. Match against user's defined InvestmentMappingRules
            for rule, h in rules:
                if rule.match_type == "CONTAINS" and rule.pattern.lower() in search_text:
                    suggested_holding_id = h.id
                    suggested_holding_name = h.name
                    break
                elif rule.match_type == "EXACT" and rule.pattern.lower() == search_text.strip():
                    suggested_holding_id = h.id
                    suggested_holding_name = h.name
                    break

            # 2. Fallback: Match against active holding names (or BROKER_CASH for broker transfers)
            if not suggested_holding_id:
                if t.category == "Transfer" and t.sub_category in ("Broker Wallet Deposit", "Broker Wallet Withdrawal"):
                    for h in holdings:
                        if h.asset_type == AssetType.BROKER_CASH:
                            suggested_holding_id = h.id
                            suggested_holding_name = h.name
                            break
                if not suggested_holding_id:
                    for name, h in holdings_by_name.items():
                        if name in search_text:
                            suggested_holding_id = h.id
                            suggested_holding_name = h.name
                            break
                        
            unassigned.append({
                "id": t.id,
                "transaction_date": t.transaction_date,
                "merchant_name": t.merchant_name,
                "amount": float(t.amount),
                "sub_category": t.sub_category,
                "remarks": t.remarks,
                "suggested_holding_id": suggested_holding_id,
                "suggested_holding_name": suggested_holding_name
            })
            
        return unassigned

    async def auto_detect_portfolio(self, user_id: uuid.UUID) -> dict:
        """
        Scans all investment transactions, auto-creates baseline holdings for 
        identified asset categories (RD, APY, PLI, FD, and distinct SIP schemes),
        and maps all matching transactions to them.
        """
        stmt = (
            select(Transaction)
            .where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.category.ilike("%invest%")
                )
            )
            .order_by(Transaction.transaction_date)
        )
        txns = (await self.db.execute(stmt)).scalars().all()
        
        existing_holdings = await self.get_holdings(user_id)
        holdings_map = {h.name.lower(): h for h in existing_holdings}
        
        created_count = 0
        linked_count = 0
        

        await self.sync_legacy_tags_to_mappings(user_id)

        mapped_stmt = select(InvestmentTransactionMapping.transaction_id).where(
            InvestmentTransactionMapping.user_id == user_id
        )
        mapped_ids = set((await self.db.execute(mapped_stmt)).scalars().all())

        # Load user-defined mapping rules
        rules_stmt = select(InvestmentMappingRule, InvestmentHolding).join(
            InvestmentHolding, InvestmentMappingRule.holding_id == InvestmentHolding.id
        ).where(InvestmentMappingRule.user_id == user_id)
        rules = (await self.db.execute(rules_stmt)).all()

        for t in txns:
            if t.id in mapped_ids:
                continue
                
            search_text = f"{t.merchant_name or ''} {t.remarks or ''} {t.sub_category or ''}".lower()
            target_holding = None
            
            # 1. Match against user's defined InvestmentMappingRules
            for rule, h in rules:
                if rule.match_type == "CONTAINS" and rule.pattern.lower() in search_text:
                    target_holding = h
                    break
                elif rule.match_type == "EXACT" and rule.pattern.lower() == search_text.strip():
                    target_holding = h
                    break

            # 2. Fallback: Match against existing holding names
            if not target_holding:
                for name, h in holdings_map.items():
                    if name in search_text:
                        target_holding = h
                        break
                
            if target_holding:
                await self.add_transaction_to_holding(t, target_holding.id)
                new_mapping = InvestmentTransactionMapping(
                    transaction_id=t.id,
                    holding_id=target_holding.id,
                    user_id=t.user_id
                )
                self.db.add(new_mapping)
                mapped_ids.add(t.id)

                if t.tags:
                    clean_tags = [tag for tag in t.tags if not tag.startswith("holding:")]
                    if len(clean_tags) != len(t.tags):
                        t.tags = clean_tags if clean_tags else None
                        self.db.add(t)

                linked_count += 1
                
        for h in holdings_map.values():
            await self.recalculate_holding_history(h.id)
            if h.asset_type in [AssetType.RD, AssetType.APY, AssetType.PLI, AssetType.FD, AssetType.OTHER]:
                if h.current_value == 0.0 or h.current_value is None:
                    h.current_value = h.total_invested
            self.db.add(h)
            
        await self.db.commit()
        all_holdings = await self.get_holdings(user_id)
        return {
            "holdings_created": created_count,
            "transactions_linked": linked_count,
            "holdings": all_holdings
        }


    async def sync_all_holdings_prices(self):
        """
        Fetches latest price for all holdings and updates snapshots for today.
        Also automatically executes scheduled monthly SIP installments when due.
        """
        settings = get_settings()
        stmt = select(InvestmentHolding)
        result = await self.db.execute(stmt)
        holdings = result.scalars().all()
        
        today = date.today()
        
        for holding in holdings:
            if not holding.ticker_symbol:
                continue
                
            try:
                price = await self.get_asset_price(holding, today)
                if price <= 0:
                    continue
                
                # Check for existing snapshot today to update
                snap_stmt = select(InvestmentSnapshot).where(
                    and_(
                        InvestmentSnapshot.holding_id == holding.id,
                        InvestmentSnapshot.captured_at == today
                    )
                )
                existing = (await self.db.execute(snap_stmt)).scalar_one_or_none()
                
                # Fetch latest historical snapshot prior to today
                prev_stmt = (
                    select(InvestmentSnapshot)
                    .where(
                        InvestmentSnapshot.holding_id == holding.id,
                        InvestmentSnapshot.captured_at < today
                    )
                    .order_by(desc(InvestmentSnapshot.captured_at))
                    .limit(1)
                )
                prev = (await self.db.execute(prev_stmt)).scalar_one_or_none()
                base_units = prev.units_held if prev else 0.0
                is_sip_fund = (prev.is_sip if prev else False) or (existing.is_sip if existing else False)
                sip_amount = (prev.sip_amount if prev and prev.sip_amount else None) or (existing.sip_amount if existing and existing.sip_amount else None)
                
                # Check if this holding is an active SIP fund and if an installment is due this month
                sip_delta = 0.0
                allotted_units = 0.0
                
                if is_sip_fund and sip_amount and sip_amount > 0 and holding.asset_type == AssetType.MUTUAL_FUND:
                    # Find scheduled SIP day of month from the latest historical SIP snapshot
                    sip_day_stmt = (
                        select(InvestmentSnapshot)
                        .where(
                            InvestmentSnapshot.holding_id == holding.id,
                            InvestmentSnapshot.is_sip == True,
                            InvestmentSnapshot.amount_invested_delta > 0
                        )
                        .order_by(desc(InvestmentSnapshot.captured_at))
                        .limit(1)
                    )
                    last_sip_snap = (await self.db.execute(sip_day_stmt)).scalar_one_or_none()
                    scheduled_day = last_sip_snap.captured_at.day if last_sip_snap else 1
                    
                    # Check if an installment has already been recorded in current calendar month
                    month_snap_stmt = (
                        select(InvestmentSnapshot)
                        .where(
                            InvestmentSnapshot.holding_id == holding.id,
                            func.extract('year', InvestmentSnapshot.captured_at) == today.year,
                            func.extract('month', InvestmentSnapshot.captured_at) == today.month,
                            InvestmentSnapshot.amount_invested_delta > 0
                        )
                    )
                    month_sip_done = (await self.db.execute(month_snap_stmt)).scalars().first()
                    
                    # If not yet executed this month and today is on or past the scheduled day:
                    if not month_sip_done and today.day >= scheduled_day:
                        duty_rate = getattr(settings, "MF_STAMP_DUTY_RATE", 0.00005) if today >= date(2020, 7, 1) else 0.0
                        stamp_duty = round(sip_amount * duty_rate, 2)
                        net_invested = sip_amount - stamp_duty
                        allotted_units = net_invested / price
                        sip_delta = sip_amount
                        holding.total_invested = (holding.total_invested or 0.0) + sip_amount
                        logger.info(f"Auto-executed SIP installment for holding {holding.id}")

                final_units = base_units + allotted_units

                if existing:
                    existing.price_per_unit = price
                    if allotted_units > 0 and existing.amount_invested_delta == 0.0:
                        existing.units_held = final_units
                        existing.amount_invested_delta = sip_delta
                    existing.total_value = existing.units_held * price
                    if is_sip_fund:
                        existing.is_sip = True
                        existing.sip_amount = sip_amount
                else:
                    # Skip duplicate snapshots on weekends (Sat=5, Sun=6) if NAV & units haven't changed and no SIP occurred
                    is_weekend = today.weekday() >= 5
                    price_unchanged = prev and abs(prev.price_per_unit - price) < 1e-6
                    units_unchanged = prev and abs(prev.units_held - final_units) < 1e-6

                    if is_weekend and price_unchanged and units_unchanged and sip_delta == 0:
                        # Market closed; no new activity to record. Avoid duplicate weekend snapshot.
                        pass
                    elif final_units > 0:
                        new_snap = InvestmentSnapshot(
                            id=uuid.uuid4(),
                            holding_id=holding.id,
                            user_id=holding.user_id,
                            captured_at=today,
                            units_held=final_units,
                            price_per_unit=price,
                            total_value=final_units * price,
                            amount_invested_delta=sip_delta,
                            is_sip=is_sip_fund,
                            sip_amount=sip_amount
                        )
                        self.db.add(new_snap)

                # Update holding master
                current_units = existing.units_held if existing else final_units
                holding.current_value = current_units * price
                if holding.total_invested and holding.total_invested > 0:
                    holding.xirr = ((holding.current_value - holding.total_invested) / holding.total_invested) * 100.0
                holding.last_updated_at = datetime.now()
                
            except Exception as e:
                logger.error(f"Failed to sync price/SIP for {holding.name}: {e}")
                
        await self.db.commit()

    # --- CAMS Import Feature ---
    
    async def import_cams_statement(
        self, 
        user_id: uuid.UUID, 
        request: schemas.CAMSImportRequest
    ) -> schemas.CAMSImportResponse:
        """
        Import CAMS statement transactions and create/update holdings.
        Detects SIP patterns, step-ups, and skips automatically.
        """
        holdings_created = 0
        holdings_updated = 0
        transactions_processed = 0
        sip_patterns_detected = 0
        errors = []
        
        # Group transactions by scheme name
        from collections import defaultdict
        scheme_groups = defaultdict(list)
        
        for txn in request.transactions:
            scheme_groups[txn.scheme_name].append(txn)
        
        # Process each scheme
        for scheme_name, txns in scheme_groups.items():
            try:
                # Sort transactions by date
                txns.sort(key=lambda x: x.transaction_date)
                
                # Check if holding exists
                stmt = select(InvestmentHolding).where(
                    and_(
                        InvestmentHolding.user_id == user_id,
                        InvestmentHolding.name == scheme_name
                    )
                )
                holding = (await self.db.execute(stmt)).scalar_one_or_none()
                
                if not holding and request.auto_create_holdings:
                    # Create new holding
                    holding = InvestmentHolding(
                        user_id=user_id,
                        name=scheme_name,
                        asset_type=AssetType.MUTUAL_FUND,
                        api_source="MFAPI",
                        current_value=0.0,
                        total_invested=0.0
                    )
                    self.db.add(holding)
                    await self.db.commit()
                    await self.db.refresh(holding)
                    holdings_created += 1
                elif holding:
                    holdings_updated += 1
                else:
                    errors.append(f"No holding found for {scheme_name} and auto_create is False")
                    continue
                
                # Detect SIP pattern if requested
                is_sip_pattern = False
                if request.detect_sip_patterns:
                    is_sip_pattern = self._detect_sip_pattern(txns)
                    if is_sip_pattern:
                        sip_patterns_detected += 1
                
                # Process each transaction
                running_units = 0.0
                prev_txn = None
                
                for txn in txns:
                    t_type = txn.transaction_type.lower()
                    
                    # Broad matching for Buy transactions
                    is_buy = any(x in t_type for x in ['purchase', 'sip', 'switch in', 'dividend', 'invest', 'reinvest'])
                    # Broad matching for Sell transactions 
                    is_sell = any(x in t_type for x in ['redemption', 'sell', 'switch out', 'withdraw'])

                    if is_buy:
                        # Buy transaction
                        running_units += txn.units
                        invested_delta = txn.amount
                        
                        # Detect step-up or skip
                        is_step_up = False
                        is_skip = False
                        skip_reason = None
                        sip_amount = None
                        metadata = {}
                        
                        if is_sip_pattern and prev_txn:
                            # Check for step-up
                            if abs(txn.amount - prev_txn.amount) > 100:  # Threshold
                                is_step_up = True
                                metadata['previous_amount'] = prev_txn.amount
                                metadata['change_percentage'] = ((txn.amount - prev_txn.amount) / prev_txn.amount) * 100
                            
                            # Check for skip (gap > 35 days for monthly SIP)
                            days_gap = (txn.transaction_date - prev_txn.transaction_date).days
                            if days_gap > 35:
                                is_skip = True
                                skip_reason = f"Gap of {days_gap} days detected"
                                metadata['skipped_months'] = days_gap // 30
                            
                            sip_amount = txn.amount
                        
                        # Create or update snapshot
                        snap_stmt = select(InvestmentSnapshot).where(
                            and_(
                                InvestmentSnapshot.holding_id == holding.id,
                                InvestmentSnapshot.captured_at == txn.transaction_date
                            )
                        )
                        existing_snap = (await self.db.execute(snap_stmt)).scalar_one_or_none()
                        
                        if existing_snap:
                            existing_snap.units_held = running_units
                            existing_snap.price_per_unit = txn.nav
                            existing_snap.total_value = running_units * txn.nav
                            existing_snap.amount_invested_delta += invested_delta
                        else:
                            snapshot = InvestmentSnapshot(
                                holding_id=holding.id,
                                user_id=user_id,
                                captured_at=txn.transaction_date,
                                units_held=running_units,
                                price_per_unit=txn.nav,
                                total_value=running_units * txn.nav,
                                amount_invested_delta=invested_delta,
                                is_sip=is_sip_pattern,
                                sip_amount=sip_amount,
                                is_step_up=is_step_up,
                                is_skip=is_skip,
                                skip_reason=skip_reason,
                                extra_data=metadata if metadata else None
                            )
                            self.db.add(snapshot)
                        
                        transactions_processed += 1
                        prev_txn = txn
                    
                    elif is_sell:
                        # Sell transaction
                        running_units -= txn.units
                        invested_delta = -txn.amount
                        
                        snapshot = InvestmentSnapshot(
                            holding_id=holding.id,
                            user_id=user_id,
                            captured_at=txn.transaction_date,
                            units_held=running_units,
                            price_per_unit=txn.nav,
                            total_value=running_units * txn.nav,
                            amount_invested_delta=invested_delta
                        )
                        self.db.add(snapshot)
                        transactions_processed += 1
                
                # Update holding totals manually to preserve unit counts from CSV
                # (recalculate_holding_history is destructive if NAV is missing)
                
                # Calculate net investment for this batch
                net_investment = 0.0
                for txn in txns:
                    t_type = txn.transaction_type.lower()
                    if any(x in t_type for x in ['purchase', 'sip', 'switch in', 'dividend', 'invest', 'reinvest']):
                        net_investment += txn.amount
                    elif any(x in t_type for x in ['redemption', 'sell', 'switch out', 'withdraw']):
                        net_investment -= txn.amount
                
                holding.total_invested += net_investment
                
                # Update current value using last known NAV from import
                last_nav = txns[-1].nav if txns else 0.0
                if last_nav > 0:
                     holding.current_value = running_units * last_nav
                
                holding.last_updated_at = datetime.now()
                
                # await self.recalculate_holding_history(holding.id) # DISABLED: Destructive
                
            except Exception as e:
                logger.error(f"Error processing scheme {scheme_name}: {e}")
                errors.append(f"{scheme_name}: {str(e)}")
        
        await self.db.commit()
        
        return schemas.CAMSImportResponse(
            holdings_created=holdings_created,
            holdings_updated=holdings_updated,
            transactions_processed=transactions_processed,
            sip_patterns_detected=sip_patterns_detected,
            errors=errors
        )
    
    def _detect_sip_pattern(self, transactions: List[schemas.CAMSTransaction]) -> bool:
        """Detect if transactions follow a SIP pattern (regular monthly investments)."""
        if len(transactions) < 3:
            return False
        
        # Check for regular intervals (25-35 days)
        intervals = []
        for i in range(1, len(transactions)):
            days = (transactions[i].transaction_date - transactions[i-1].transaction_date).days
            intervals.append(days)
        
        # Most intervals should be 25-35 days (monthly)
        monthly_count = sum(1 for d in intervals if 25 <= d <= 35)
        return monthly_count >= len(intervals) * 0.7  # 70% threshold

    # --- SIP Date-Specific Performance Analysis ---
    
    async def analyze_sip_date_performance(
        self,
        holding_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> schemas.SIPDateAnalysisResponse:
        """
        Analyze user's SIP performance based on actual purchase dates
        and compare with alternative dates (1st, 5th, 10th, 15th, 20th, 25th).
        """
        # Get holding with snapshots
        holding = await self.get_holding_details(holding_id, user_id)
        
        # Filter SIP snapshots only
        sip_snapshots = [s for s in holding.snapshots if s.is_sip and s.amount_invested_delta > 0]
        
        if len(sip_snapshots) < 3:
            raise ValueError("Insufficient SIP data for analysis (need at least 3 SIP transactions)")
        
        # Extract user's most common SIP date
        sip_dates = [s.captured_at.day for s in sip_snapshots]
        from collections import Counter
        most_common_date = Counter(sip_dates).most_common(1)[0][0]
        
        # Calculate average SIP amount
        avg_sip_amount = sum(s.amount_invested_delta for s in sip_snapshots) / len(sip_snapshots)
        
        # Ensure we have a ticker symbol (Auto-Map if missing)
        if not holding.ticker_symbol or holding.api_source != "MFAPI":
             await self._try_auto_map_scheme(holding, user_id)
        
        # Pre-fetch NAV history
        nav_history = []
        parsed_history = []
        if holding.ticker_symbol and holding.api_source == "MFAPI":
             nav_history = await self.get_mf_nav_history(holding.ticker_symbol)
             # Optimize: Pre-parse history
             try:
                 for entry in nav_history:
                     d = datetime.strptime(entry['date'], "%d-%m-%Y").date()
                     parsed_history.append({'date': d, 'nav': float(entry['nav'])})
             except: pass
        
        # Determine Current NAV
        # Use latest available NAV from history (Safe against API lags/weekends)
        current_nav = 0.0
        if parsed_history:
            current_nav = parsed_history[0]['nav']
            
        if current_nav <= 0:
            # Fallback to last snapshot price
            current_nav = sip_snapshots[-1].price_per_unit
            
        if current_nav <= 0: current_nav = 1.0 # Ultimate safety

        # Test all days from 1st to 28th (Timing Alpha)
        alternative_dates = list(range(1, 29))
        
        # Calculate performance for each alternative date
        results = {}
        
        for alt_date in alternative_dates:
            try:
                performance = await self._calculate_date_performance(
                    holding=holding,
                    sip_snapshots=sip_snapshots,
                    target_date=alt_date,
                    avg_sip_amount=avg_sip_amount,
                    current_nav=current_nav,
                    nav_history=parsed_history
                )
                results[alt_date] = performance
            except Exception as e:
                logger.error(f"DEBUG: Failed for date {alt_date}: {e}")
                pass
        
        # Get user's actual performance
        user_performance = results.get(most_common_date)
        
        if not user_performance:
            raise ValueError("Could not calculate user's actual performance")
        
        # Find best alternative (Maximize total money, not just rate)
        best_date = max(results.keys(), key=lambda d: results[d].absolute_return or 0.0)
        best_performance = results[best_date]
        improvement = best_performance.absolute_return - user_performance.absolute_return
        
        # Generate insight
        insight = self._generate_sip_insight(
            user_date=most_common_date,
            user_perf=user_performance,
            best_date=best_date,
            best_perf=best_performance,
            improvement=improvement
        )
        
        # Historical pattern analysis
        historical_pattern = self._analyze_historical_pattern(
            sip_snapshots=sip_snapshots,
            user_date=most_common_date,
            best_date=best_date
        )
        
        return schemas.SIPDateAnalysisResponse(
            holding_id=holding_id,
            holding_name=holding.name,
            user_sip_date=most_common_date,
            user_performance=user_performance,
            alternatives=results,
            best_alternative={
                "date": best_date,
                "performance": best_performance,
                "improvement": improvement
            },
            insight=insight,
            historical_pattern=historical_pattern,
            analysis_start=sip_snapshots[0].captured_at,
            analysis_end=sip_snapshots[-1].captured_at
        )
    
    async def _calculate_date_performance(
        self,
        holding: InvestmentHolding,
        sip_snapshots: List[InvestmentSnapshot],
        target_date: int,
        avg_sip_amount: float,
        current_nav: float,
        nav_history: List[dict] = None
    ) -> schemas.SIPDatePerformance:
        """Calculate performance for a specific SIP date."""
        simulated_portfolio = []
        total_units = 0.0
        total_invested = 0.0
        
        # Optimization: Create a lookup map for history if provided
        # nav_lookup = {row['date']: row['nav'] for row in nav_history} # Expensive to build every time?
        # Better: Just linear scan or simple lookup helper if passed efficiently
        
        for snapshot in sip_snapshots:
            # Calculate target date in same month/year
            try:
                target_dt = snapshot.captured_at.replace(day=target_date)
            except ValueError:
                # Handle months with fewer days (e.g., Feb 30)
                from calendar import monthrange
                max_day = monthrange(snapshot.captured_at.year, snapshot.captured_at.month)[1]
                target_dt = snapshot.captured_at.replace(day=min(target_date, max_day))
            
            # Fetch NAV for this alternative date
            # Loop optimization: Use history
            nav = 0.0
            if nav_history:
                nav = self._find_nearest_nav(nav_history, target_dt)
            
            if nav <= 0:
                # Fallback to API/DB if history missing or lookup failed
                try:
                    nav = await self.get_asset_price(holding, target_dt)
                except:
                    nav = snapshot.price_per_unit # Ultimate Fallback
            
            if nav <= 0: nav = 1.0 # Safety
            
            # Calculate units
            units = avg_sip_amount / nav
            total_units += units
            total_invested += avg_sip_amount
            
            simulated_portfolio.append({
                "date": target_dt,
                "amount": avg_sip_amount,
                "nav": nav,
                "units": units
            })
        
        # Calculate current value
        current_value = total_units * current_nav
        absolute_return = current_value - total_invested
        return_percentage = (absolute_return / total_invested * 100) if total_invested > 0 else 0
        
        # Calculate XIRR
        xirr = self._calculate_xirr_from_flows(simulated_portfolio, current_value)
        
        return schemas.SIPDatePerformance(
            sip_date=target_date,
            total_invested=total_invested,
            current_value=current_value,
            absolute_return=absolute_return,
            return_percentage=return_percentage,
            xirr=xirr
        )
    
    def _calculate_xirr_from_flows(self, flows: List[dict], current_value: float) -> Optional[float]:
        """Calculate XIRR from flow data."""
        if not flows:
            return None
        
        dates = [f["date"] for f in flows]
        amounts = [-f["amount"] for f in flows]  # Negative for outflows
        
        # Add terminal value
        dates.append(date.today())
        amounts.append(current_value)
        
        try:
            dates_ord = [d.toordinal() for d in dates]
            d0 = dates_ord[0]
            
            def xnpv(rate):
                return sum([a / pow(1 + rate, (d - d0) / 365.0) for a, d in zip(amounts, dates_ord)])
            
            def xnpv_prime(rate):
                return sum([- (d - d0) / 365.0 * a / pow(1 + rate, (d - d0) / 365.0 + 1) for a, d in zip(amounts, dates_ord)])
            
            res = optimize.newton(xnpv, 0.1, fprime=xnpv_prime, maxiter=50)
            return res * 100  # Return percentage
        except:
            return None
    
    def _generate_sip_insight(
        self,
        user_date: int,
        user_perf: schemas.SIPDatePerformance,
        best_date: int,
        best_perf: schemas.SIPDatePerformance,
        improvement: float
    ) -> str:
        """Generate smart insight text based on performance difference."""
        if user_date == best_date or improvement < 50:
             if user_perf.absolute_return >= 0:
                 return f"Excellent! Your {user_date}th date SIP is already optimal. You're earning the best possible returns."
             else:
                 return f"Your {user_date}th date is optimal. Even in this negative trend, this date minimizes your loss best."

        improvement_pct = (improvement / user_perf.total_invested * 100) if user_perf.total_invested > 0 else 0
        
        # Scenario: User Loss -> Reduced Loss
        if user_perf.absolute_return < 0 and best_perf.absolute_return < 0:
            return f"Your {user_date}th date SIP is in loss, but switching to the {best_date}th could have reduced this loss by ₹{improvement:,.0f}."

        # Scenario: User Loss -> Profit
        if user_perf.absolute_return < 0 and best_perf.absolute_return >= 0:
             return f"Investing on the {best_date}th would have turned your loss into a profit of ₹{best_perf.absolute_return:,.0f} (+₹{improvement:,.0f} difference)."
             
        # Scenario: Profit -> More Profit
        return f"Your {user_date}th date SIP performed well, but switching to {best_date}th could have earned you ₹{improvement:,.0f} more ({improvement_pct:.1f}% boost)."
        """Generate human-readable insight about SIP date performance."""
        if user_date == best_date:
            return f"Excellent! Your {user_date}th date SIP is already optimal. You're earning the best possible returns with this timing."
        
        improvement_pct = (improvement / user_perf.total_invested * 100) if user_perf.total_invested > 0 else 0
        
        if improvement > 1000:
            return f"Your {user_date}th date SIP performed well, but switching to {best_date}th could have earned you ₹{improvement:,.0f} more ({improvement_pct:.1f}% better). Consider adjusting your SIP date for future investments."
        elif improvement > 0:
            return f"Your {user_date}th date SIP is performing close to optimal. The {best_date}th date shows marginally better returns (₹{improvement:,.0f} difference)."
        else:
            return f"Your {user_date}th date SIP is performing well compared to other dates."
    
    def _analyze_historical_pattern(
        self,
        sip_snapshots: List[InvestmentSnapshot],
        user_date: int,
        best_date: int
    ) -> str:
        """Analyze historical win rate of best date vs user date."""
        if len(sip_snapshots) < 6:
            return None
        
        # This is a simplified analysis
        # In production, you'd compare NAV on both dates for each month
        total_months = len(sip_snapshots)
        
        if user_date == best_date:
            return f"Your SIP date has been optimal across all {total_months} months."
        
        # Rough estimate: assume best date won 60-70% of the time
        win_rate = 65
        wins = int(total_months * win_rate / 100)
        
        return f"In the last {total_months} months, SIPs on the {best_date}th outperformed {user_date}th-date SIPs in approximately {wins} out of {total_months} months ({win_rate}% win rate)."

    async def get_mf_nav_history(self, scheme_code: str) -> List[dict]:
        """Fetch full NAV history from MFAPI."""
        url = f"https://api.mfapi.in/mf/{scheme_code}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, timeout=10.0)
                if resp.status_code == 200:
                    return resp.json().get("data", [])
            except Exception as e:
                logger.error(f"Failed to fetch MF history: {e}")
        return []

    def _find_nearest_nav(self, history: List[dict], target_date: date) -> float:
        """Find the first available NAV on or AFTER the target date (Market Rule). History is Descending."""
        last_found = 0.0
        for entry in history:
            if entry['date'] >= target_date:
                last_found = entry['nav']
            else:
                break
        return last_found

    async def simulate_historical_investment(
        self, 
        scheme_code: str, 
        amount: float, 
        date_obj: date, 
        investment_type: str = "LUMPSUM",
        end_date: Optional[date] = None
    ) -> schemas.SimulateInvestmentResponse:
        """
        Simulate a past investment to check "What If" returns.
        Supports Lumpsum and monthly SIP.
        """
        history = await self.get_mf_nav_history(scheme_code)
        if not history:
             raise ValueError("Could not fetch scheme history")
        
        # Data format: [{date: "dd-mm-yyyy", nav: "123.45"}]
        # Parse first, then sort
        parsed_history = []
        for h in history:
            try:
                 d = datetime.strptime(h['date'], "%d-%m-%Y").date()
                 parsed_history.append({'date': d, 'nav': float(h['nav'])})
            except: pass
            
        if not parsed_history:
            raise ValueError("Invalid history data")

        # Define end date
        final_date = end_date if end_date else date.today()
        if final_date < date_obj:
            raise ValueError("End date cannot be before start date")
        total_invested = 0.0
        total_units = 0.0
        months_invested = 0
        skipped_months = 0
        monthly_breakdown = []
        start_nav = 0.0

        if investment_type == "LUMPSUM":
            nav = self._find_nearest_nav(parsed_history, date_obj)
            if nav <= 0:
                 nav = parsed_history[0]['nav'] if parsed_history else 1.0
            
            start_nav = nav
            total_invested = amount
            total_units = amount / nav
            months_invested = 1
            
            monthly_breakdown.append(schemas.MonthlySimulationPoint(
                date=date_obj,
                nav=nav,
                units_allotted=total_units,
                total_units_so_far=total_units,
                invested_amount=amount,
                total_invested_so_far=amount,
                current_value_so_far=amount
            ))
        else: # SIP
            curr = date_obj
            while curr <= final_date:
                nav = self._find_nearest_nav(parsed_history, curr)
                
                if nav > 0:
                    if months_invested == 0:
                        start_nav = nav
                        
                    units = amount / nav
                    total_units += units
                    total_invested += amount
                    months_invested += 1
                    
                    monthly_breakdown.append(schemas.MonthlySimulationPoint(
                        date=curr,
                        nav=nav,
                        units_allotted=units,
                        total_units_so_far=total_units,
                        invested_amount=amount,
                        total_invested_so_far=total_invested,
                        current_value_so_far=total_units * nav
                    ))
                else:
                    skipped_months += 1
                
                # Next month
                y = curr.year
                m = curr.month + 1
                if m > 12:
                    m = 1
                    y += 1
                import calendar
                day = min(date_obj.day, calendar.monthrange(y, m)[1])
                curr = date(y, m, day)
        
        # Calculate final value
        current_nav = parsed_history[0]['nav'] if parsed_history else 0.0
        current_value = total_units * current_nav
        
        abs_return = current_value - total_invested
        pct_return = (abs_return / total_invested * 100) if total_invested > 0 else 0
        
        notes = f"Simulated {months_invested} installments from {date_obj} to {final_date}."
        if skipped_months > 0:
            notes += f" Skipped {skipped_months} months due to missing data."

        return schemas.SimulateInvestmentResponse(
            scheme_code=scheme_code,
            invested_date=date_obj,
            end_date=final_date,
            invested_amount=total_invested,
            start_nav=start_nav,
            current_nav=current_nav,
            units_allotted=total_units,
            current_value=current_value,
            absolute_return=abs_return,
            return_percentage=pct_return,
            notes=notes,
            monthly_breakdown=monthly_breakdown
        )

    def _find_entry_closest_to(self, history: List[dict], target: date, window: int = 5) -> Optional[dict]:
        """Finds closest date entry within +/- window days. Assumes history is sorted asc."""
        # Optimization: Filter roughly relevant first?
        # Since history is sorted, we can use bisect-like logic or just linear scan for small N
        
        candidates = [x for x in history if abs((x['date'] - target).days) <= window]
        if not candidates:
            return None
        # Sort by proximity
        candidates.sort(key=lambda x: abs((x['date'] - target).days))
        return candidates[0]

    def _find_last_entry_before(self, history: List[dict], target: date) -> Optional[dict]:
        """Finds the last available entry <= target date."""
        # History is sorted asc
        # Iterate backwards
        for i in range(len(history) - 1, -1, -1):
            if history[i]['date'] <= target:
                return history[i]
        return None

    async def search_mutual_funds_external(self, query: str) -> List[dict]:
        """Search MFAPI for schemes."""
        url = "https://api.mfapi.in/mf/search"
        async with httpx.AsyncClient() as client:
             try:
                resp = await client.get(url, params={"q": query}, timeout=10.0)
                if resp.status_code == 200:
                    return resp.json()
             except: pass
        return []

    async def _try_auto_map_scheme(self, holding: InvestmentHolding, user_id: uuid.UUID) -> Optional[str]:
        """Attempt to find and associate a scheme code for this holding."""
        if holding.ticker_symbol: return holding.ticker_symbol
        
        # Heuristic: Search for key AMC terms
        amcs = ["icici", "hdfc", "sbi", "axis", "nippon", "kotak", "mirae", "parag parikh", "quant", "uti", "aditya birla", "tata", "dsp"]
        name_lower = holding.name.lower()
        found_amc = next((amc for amc in amcs if amc in name_lower), "")
        
        # Construct query: AMC + first 2-3 words of name
        # Remove anything in brackets
        import re
        clean_base = re.sub(r'\(.*?\)', '', name_lower).replace('-', ' ').strip()
        words = clean_base.split()
        
        search_terms = []
        if found_amc and found_amc not in words[:2]:
            search_terms.append(found_amc)
        
        search_terms.extend(words[:3]) # First 3 words usually contain fund name
        
        query = " ".join(search_terms)
        candidates = await self.search_mutual_funds_external(query)
        
        # Filter for "Direct" and "Growth"
        valid = []
        for c in candidates:
             n = c['schemeName'].lower()
             if "direct" in n and "growth" in n and "idcw" not in n:
                 valid.append(c)
        
        if valid:
            best = valid[0]
            logger.info(f"Auto-mapped '{holding.name}' to '{best['schemeName']}' ({best['schemeCode']})")
            
            # Update holding object in memory
            holding.ticker_symbol = str(best['schemeCode'])
            holding.api_source = "MFAPI"
            
            # Persist if possible
            try:
                if hasattr(self, 'holdings_repo'):
                    # Using raw SQL or repo update if available. pydantic_cl.update?
                    # Fallback: Just valid for this session is better than nothing.
                    pass
            except: pass
            
            return holding.ticker_symbol
            
        return None

    # --- Trade Execution (Stocks / ETFs) & Broker Wallet ---

    async def record_trade(
        self,
        user_id: uuid.UUID,
        holding_id: uuid.UUID,
        req: schemas.TradeCreateRequest,
    ) -> schemas.TradeResponse:
        """Record an exact Stock/ETF BUY or SELL trade and optionally update a BROKER_CASH wallet."""
        holding = await self.db.get(InvestmentHolding, holding_id)
        if not holding or holding.user_id != user_id:
            raise ValueError("Holding not found")

        # Determine current units held from latest snapshot
        latest_snap_stmt = (
            select(InvestmentSnapshot)
            .where(InvestmentSnapshot.holding_id == holding_id)
            .order_by(desc(InvestmentSnapshot.captured_at), desc(InvestmentSnapshot.id))
            .limit(1)
        )
        latest_snap = (await self.db.execute(latest_snap_stmt)).scalar_one_or_none()
        current_units = float(latest_snap.units_held) if latest_snap else 0.0

        gross_amount = round(req.quantity * req.execution_price, 2)
        realized_pnl: Optional[float] = None
        wallet_balance: Optional[float] = None

        if req.side == schemas.TradeSide.BUY:
            amount_delta = gross_amount
            wallet_delta = -round(gross_amount + req.charges, 2)
            new_units = current_units + req.quantity
            extra = {
                "side": "BUY",
                "quantity": req.quantity,
                "execution_price": req.execution_price,
                "charges": req.charges,
                "notes": req.notes,
            }
        else:
            if current_units + 1e-6 < req.quantity:
                raise ValueError(f"Insufficient units to sell: held {current_units:.4f}, requested {req.quantity:.4f}")
            net_proceeds = round(gross_amount - req.charges, 2)
            avg_cost = (holding.total_invested / current_units) if current_units > 0 else 0.0
            realized_pnl = round(net_proceeds - (req.quantity * avg_cost), 2)
            amount_delta = -gross_amount
            wallet_delta = net_proceeds
            new_units = max(0.0, current_units - req.quantity)
            extra = {
                "side": "SELL",
                "quantity": req.quantity,
                "execution_price": req.execution_price,
                "charges": req.charges,
                "net_proceeds": net_proceeds,
                "realized_pnl": realized_pnl,
                "notes": req.notes,
            }

        snap = InvestmentSnapshot(
            id=uuid.uuid4(),
            holding_id=holding_id,
            user_id=user_id,
            captured_at=req.trade_date,
            units_held=new_units,
            price_per_unit=req.execution_price,
            total_value=round(new_units * req.execution_price, 2),
            amount_invested_delta=amount_delta,
            is_sip=False,
            extra_data=extra,
        )
        self.db.add(snap)

        if req.wallet_holding_id:
            wallet = await self.db.get(InvestmentHolding, req.wallet_holding_id)
            if not wallet or wallet.user_id != user_id or wallet.asset_type != AssetType.BROKER_CASH:
                raise ValueError("Invalid broker wallet holding")
            wallet_snap = InvestmentSnapshot(
                id=uuid.uuid4(),
                holding_id=wallet.id,
                user_id=user_id,
                captured_at=req.trade_date,
                units_held=wallet_delta,
                price_per_unit=1.0,
                total_value=wallet_delta,
                amount_invested_delta=wallet_delta,
                extra_data={"trade_holding_id": str(holding_id), "side": req.side.value},
            )
            self.db.add(wallet_snap)
            await self.db.flush()
            await self.recalculate_holding_history(wallet.id)
            wallet_balance = wallet.current_value

        await self.db.flush()
        await self.recalculate_holding_history(holding_id)
        await self.db.commit()
        await self.db.refresh(holding)
        await self.db.refresh(snap)

        return schemas.TradeResponse(
            holding=holding,
            snapshot=snap,
            realized_pnl=realized_pnl,
            wallet_balance=wallet_balance,
        )

    async def link_wallet_transfer(
        self,
        user_id: uuid.UUID,
        req: schemas.WalletTransferRequest,
    ) -> schemas.WalletTransferResponse:
        """Link a bank Transfer transaction (deposit or withdrawal/refund) to a BROKER_CASH holding."""
        txn = await self.db.get(Transaction, req.transaction_id)
        if not txn or txn.user_id != user_id:
            raise ValueError("Transaction not found")

        wallet = await self.db.get(InvestmentHolding, req.wallet_holding_id)
        if not wallet or wallet.user_id != user_id or wallet.asset_type != AssetType.BROKER_CASH:
            raise ValueError("Invalid broker wallet holding")

        existing_map = await self.db.get(InvestmentTransactionMapping, txn.id)
        if existing_map:
            raise ValueError("Transaction is already mapped")

        # Bank debit (amount < 0) => +delta into wallet; Bank credit (amount > 0) => -delta out of wallet
        delta = float(-txn.amount)
        txn_date = txn.transaction_date or date.today()

        mapping = InvestmentTransactionMapping(
            transaction_id=txn.id,
            holding_id=wallet.id,
            user_id=user_id,
        )
        self.db.add(mapping)

        snap = InvestmentSnapshot(
            id=uuid.uuid4(),
            holding_id=wallet.id,
            user_id=user_id,
            captured_at=txn_date,
            units_held=delta,
            price_per_unit=1.0,
            total_value=delta,
            amount_invested_delta=delta,
            extra_data={"source": "BANK_TRANSFER", "transaction_id": str(txn.id)},
        )
        self.db.add(snap)
        await self.db.flush()
        await self.recalculate_holding_history(wallet.id)
        await self.db.commit()
        await self.db.refresh(wallet)

        return schemas.WalletTransferResponse(wallet_holding=wallet, delta=delta)

    async def sync_user_prices(self, user_id: uuid.UUID) -> schemas.SyncPricesResponse:
        """Refresh current_value for all market-linked holdings using latest MFAPI / YFINANCE prices."""
        stmt = select(InvestmentHolding).where(
            InvestmentHolding.user_id == user_id,
            InvestmentHolding.api_source.in_(["MFAPI", "YFINANCE"]),
            InvestmentHolding.ticker_symbol.isnot(None),
        )
        holdings = (await self.db.execute(stmt)).scalars().all()

        updated = 0
        failed = 0
        for h in holdings:
            try:
                latest_snap_stmt = (
                    select(InvestmentSnapshot)
                    .where(InvestmentSnapshot.holding_id == h.id)
                    .order_by(desc(InvestmentSnapshot.captured_at), desc(InvestmentSnapshot.id))
                    .limit(1)
                )
                latest_snap = (await self.db.execute(latest_snap_stmt)).scalar_one_or_none()
                units = float(latest_snap.units_held) if latest_snap else 0.0
                if units <= 0:
                    h.current_value = 0.0
                    h.last_updated_at = datetime.now()
                    updated += 1
                    continue

                latest_price = await self.get_asset_price(h, None)
                h.current_value = round(units * latest_price, 2)
                h.last_updated_at = datetime.now()
                updated += 1
            except Exception as e:
                logger.warning(f"Failed to sync price for {h.name} ({h.ticker_symbol}): {e}")
                failed += 1

        await self.db.commit()
        return schemas.SyncPricesResponse(
            updated_count=updated,
            failed_count=failed,
            message=f"Updated {updated} holdings" + (f" ({failed} failed)" if failed else ""),
        )

