
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime
from uuid import UUID
from enum import Enum

class AssetType(str, Enum):
    SIP = "SIP"
    MUTUAL_FUND = "MUTUAL_FUND"
    STOCK = "STOCK"
    ETF = "ETF"
    BROKER_CASH = "BROKER_CASH"
    FD = "FD"
    RD = "RD"
    PF = "PF"
    GRATUITY = "GRATUITY"
    GOLD = "GOLD"
    REAL_ESTATE = "REAL_ESTATE"
    PLI = "PLI"
    APY = "APY"
    OTHER = "OTHER"

class InvestmentHoldingBase(BaseModel):
    name: str
    asset_type: AssetType
    ticker_symbol: Optional[str] = None
    
    @field_validator('ticker_symbol', mode='before')
    @classmethod
    def convert_to_string(cls, v):
        if v is None:
            return None
        return str(v)
    api_source: Optional[str] = None
    interest_rate: Optional[float] = None
    maturity_date: Optional[date] = None
    maturity_amount: Optional[float] = None
    institution_name: Optional[str] = None
    account_number_or_folio: Optional[str] = None
    nominee_name: Optional[str] = None
    remarks: Optional[str] = None

class InvestmentHoldingCreate(InvestmentHoldingBase):
    # For onboarding with existing holdings
    current_units: Optional[float] = None
    total_invested: Optional[float] = None
    current_value: Optional[float] = None
    investment_start_date: Optional[date] = None
    investment_type: Optional[str] = None  # "SIP" or "LUMPSUM"

class InvestmentHoldingUpdate(BaseModel):
    name: Optional[str] = None
    asset_type: Optional[AssetType] = None
    ticker_symbol: Optional[str] = None
    api_source: Optional[str] = None
    interest_rate: Optional[float] = None
    maturity_date: Optional[date] = None
    maturity_amount: Optional[float] = None
    institution_name: Optional[str] = None
    account_number_or_folio: Optional[str] = None
    nominee_name: Optional[str] = None
    remarks: Optional[str] = None
    current_value: Optional[float] = None
    total_invested: Optional[float] = None


class InvestmentHoldingOut(InvestmentHoldingBase):
    id: UUID
    user_id: UUID
    current_value: float
    total_invested: float
    xirr: Optional[float] = None
    last_updated_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class InvestmentSnapshotBase(BaseModel):
    captured_at: date
    units_held: float
    price_per_unit: float
    total_value: float
    amount_invested_delta: float

class InvestmentSnapshotOut(InvestmentSnapshotBase):
    id: UUID
    holding_id: UUID
    is_projected: bool = False
    is_sip: bool = False
    sip_amount: Optional[float] = None
    extra_data: Optional[dict] = None

    class Config:
        from_attributes = True

class HoldingHistoryItem(BaseModel):
    id: str
    date: date
    amount: float
    units: Optional[float] = None
    nav: Optional[float] = None
    cumulative_units: Optional[float] = None
    total_value_then: Optional[float] = None
    current_value_now: Optional[float] = None
    gain_loss: Optional[float] = None
    gain_loss_percent: Optional[float] = None
    investment_type: str = "SIP"
    merchant_name: Optional[str] = None
    remarks: Optional[str] = None
    transaction_id: Optional[UUID] = None
    source: str = "TRANSACTION"

    class Config:
        from_attributes = True

class InvestmentMappingRuleCreate(BaseModel):
    holding_id: UUID
    pattern: str
    match_type: str = "CONTAINS"

class InvestmentMappingRuleOut(InvestmentMappingRuleCreate):
    id: UUID
    user_id: UUID
    
    class Config:
        from_attributes = True

class WealthDashboardSummary(BaseModel):
    total_wealth: float
    total_invested: float
    overall_xirr: Optional[float]
    equity_allocation: float # Percentage
    debt_allocation: float # Percentage
    liquid_allocation: float # Percentage
    holdings: List[InvestmentHoldingOut]

class MapTransactionRequest(BaseModel):
    transaction_id: UUID
    holding_id: UUID
    create_rule: bool = True

class UnmapTransactionRequest(BaseModel):
    transaction_id: UUID

class BatchMapRecurringRequest(BaseModel):
    holding_id: UUID
    amount: Optional[float] = None
    day_of_month: Optional[int] = None
    merchant_pattern: Optional[str] = None
    create_rule: bool = True

class BatchMapResponse(BaseModel):
    linked_count: int
    message: str

class UnassignedTransactionOut(BaseModel):
    id: UUID
    transaction_date: Optional[date] = None
    merchant_name: Optional[str] = None
    amount: float
    sub_category: Optional[str] = None
    remarks: Optional[str] = None
    suggested_holding_id: Optional[UUID] = None
    suggested_holding_name: Optional[str] = None

class AutoDetectResponse(BaseModel):
    holdings_created: int
    transactions_linked: int
    holdings: List[InvestmentHoldingOut]


class ForecastRequest(BaseModel):
    years: int = 10
    monthly_investment: float = 0.0
    expected_return_rate: Optional[float] = None # Override for simple projection if needed

class ForecastPoint(BaseModel):
    date: date
    yhat: float
    yhat_lower: float
    yhat_upper: float

class ForecastResponse(BaseModel):
    history: List[ForecastPoint] = []
    forecast: List[ForecastPoint]
    summary_text: str

class InvestmentHoldingDetail(InvestmentHoldingOut):
    snapshots: List[InvestmentSnapshotOut]

# CAMS Import Schemas
class CAMSTransaction(BaseModel):
    transaction_date: date
    scheme_name: str
    folio_number: Optional[str] = None
    amount: float
    units: float
    nav: float
    transaction_type: str  # "Purchase", "Redemption", "Dividend", etc.

class CAMSImportRequest(BaseModel):
    transactions: List[CAMSTransaction]
    auto_create_holdings: bool = True
    detect_sip_patterns: bool = True

class CAMSImportResponse(BaseModel):
    holdings_created: int
    holdings_updated: int
    transactions_processed: int
    sip_patterns_detected: int
    errors: List[str] = []

# SIP Date Analysis Schemas
class SIPDatePerformance(BaseModel):
    sip_date: int  # Day of month (1-31)
    total_invested: float
    current_value: float
    absolute_return: float
    return_percentage: float
    xirr: Optional[float] = None

class SIPDateAnalysisResponse(BaseModel):
    holding_id: UUID
    holding_name: str
    user_sip_date: int
    user_performance: SIPDatePerformance
    alternatives: dict[int, SIPDatePerformance]  # {date: performance}
    best_alternative: dict  # {"date": int, "performance": SIPDatePerformance, "improvement": float}
    insight: str
    insight: str
    historical_pattern: Optional[str] = None
    analysis_start: Optional[date] = None
    analysis_end: Optional[date] = None

class SimulateInvestmentRequest(BaseModel):
    scheme_code: str
    amount: float
    date: date
    # New fields
    investment_type: str = "LUMPSUM" # LUMPSUM or SIP
    end_date: Optional[date] = None # Defaults to today if not provided
    
    @field_validator('scheme_code', mode='before')
    @classmethod
    def convert_to_string(cls, v):
        if v is None: return ""
        return str(v)

class MonthlySimulationPoint(BaseModel):
    date: date
    nav: float
    units_allotted: float
    total_units_so_far: float
    invested_amount: float
    total_invested_so_far: float
    current_value_so_far: float

class SimulateInvestmentResponse(BaseModel):
    scheme_code: str
    invested_date: date
    end_date: Optional[date] = None # Return the effective end date
    invested_amount: float # Total invested
    start_nav: float
    current_nav: float
    units_allotted: float
    current_value: float
    absolute_return: float
    return_percentage: float
    # Extra check
    notes: Optional[str] = None
    monthly_breakdown: Optional[List[MonthlySimulationPoint]] = None


# --- Trade & Broker Wallet Schemas ---

class TradeSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class TradeCreateRequest(BaseModel):
    side: TradeSide
    trade_date: date
    quantity: float = Field(..., gt=0)
    execution_price: float = Field(..., gt=0)
    charges: float = Field(0.0, ge=0)
    wallet_holding_id: Optional[UUID] = None
    notes: Optional[str] = None


class TradeResponse(BaseModel):
    holding: InvestmentHoldingOut
    snapshot: InvestmentSnapshotOut
    realized_pnl: Optional[float] = None
    wallet_balance: Optional[float] = None


class WalletTransferRequest(BaseModel):
    transaction_id: UUID
    wallet_holding_id: UUID


class WalletTransferResponse(BaseModel):
    wallet_holding: InvestmentHoldingOut
    delta: float


class SyncPricesResponse(BaseModel):
    updated_count: int
    failed_count: int
    message: str
