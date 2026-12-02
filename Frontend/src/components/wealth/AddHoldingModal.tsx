import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Save, Search } from 'lucide-react';
import { api } from '../../lib/api';
import { haptics } from '../../lib/haptics';
import { toast } from '../../lib/toast';

interface AddHoldingModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSuccess: (newHolding?: any) => void;
}

export const AddHoldingModal: React.FC<AddHoldingModalProps> = ({ isOpen, onClose, onSuccess }) => {
    const [loading, setLoading] = useState(false);
    const [showExistingFields, setShowExistingFields] = useState(false);
    const [schemes, setSchemes] = useState<{ schemeCode: string; schemeName: string }[]>([]);
    const [isSchemesLoading, setIsSchemesLoading] = useState(false);
    const [searchTerm, setSearchTerm] = useState('');
    const [showDropdown, setShowDropdown] = useState(false);

    const [formData, setFormData] = useState({
        name: '',
        asset_type: 'MUTUAL_FUND',
        ticker_symbol: '',
        api_source: 'MFAPI',
        // For existing holdings
        current_units: '',
        total_invested: '',
        investment_start_date: '',
        investment_type: 'SIP',
        // For FD/RD
        interest_rate: '',
        maturity_date: '',
        maturity_amount: '',
        institution_name: '',
        account_number_or_folio: '',
        nominee_name: '',
        remarks: ''
    });

    useEffect(() => {
        if (formData.api_source === 'MFAPI' && schemes.length === 0) {
            setIsSchemesLoading(true);
            fetch('https://api.mfapi.in/mf')
                .then(res => res.json())
                .then(data => setSchemes(data))
                .catch(err => console.error("Failed to fetch MF schemes", err))
                .finally(() => setIsSchemesLoading(false));
        }
    }, [formData.api_source]);

    // Update search term if ticker symbol exists (e.g. editing)
    useEffect(() => {
        if (formData.ticker_symbol && !searchTerm && formData.api_source === 'MFAPI') {
            // Try to find name if we have it, else keep blank or use ticker
            // Actually, better to just let user search.
        }
    }, [formData.ticker_symbol]);



    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        try {
            // Prepare data, converting empty strings to null for optional fields
            const submitData = {
                ...formData,
                current_units: formData.current_units ? parseFloat(formData.current_units) : null,
                total_invested: formData.total_invested ? parseFloat(formData.total_invested) : null,
                investment_start_date: formData.investment_start_date || null,
                investment_type: formData.investment_type || null,
                interest_rate: formData.interest_rate ? parseFloat(formData.interest_rate) : null,
                maturity_date: formData.maturity_date || null,
                maturity_amount: formData.maturity_amount ? parseFloat(formData.maturity_amount) : null,
                institution_name: formData.institution_name.trim() || null,
                account_number_or_folio: formData.account_number_or_folio.trim() || null,
                nominee_name: formData.nominee_name.trim() || null,
                remarks: formData.remarks.trim() || null,
            };

            const res = await api.post('/wealth/holdings', submitData);
            toast.success("Holding added to portfolio");
            onSuccess(res.data);
            onClose();
            setFormData({
                name: '',
                asset_type: 'MUTUAL_FUND',
                ticker_symbol: '',
                api_source: 'MFAPI',
                current_units: '',
                total_invested: '',
                investment_start_date: '',
                investment_type: 'SIP',
                interest_rate: '',
                maturity_date: '',
                maturity_amount: '',
                institution_name: '',
                account_number_or_folio: '',
                nominee_name: '',
                remarks: ''
            });
        } catch (error) {
            console.error("Failed to create holding", error);
            toast.error("Error creating holding");
        } finally {
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-[1100] flex justify-center pointer-events-none">
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    onClick={() => {
                        haptics.selection();
                        onClose();
                    }}
                    className="absolute inset-0 bg-black/80 backdrop-blur-md pointer-events-auto"
                />
                <motion.div
                    initial={{ y: '100%' }}
                    animate={{ y: 0 }}
                    exit={{ y: '100%' }}
                    transition={{ type: 'spring', damping: 28, stiffness: 340, mass: 0.85 }}
                    drag="y"
                    dragConstraints={{ top: 0, bottom: 0 }}
                    dragElastic={{ top: 0.14, bottom: 0.8 }}
                    onDragEnd={(_, info) => {
                        if (info.offset.y > 140 || info.velocity.y > 550) {
                            haptics.impact('light');
                            onClose();
                        } else {
                            haptics.selection();
                        }
                    }}
                    className="absolute bottom-0 left-1/2 -translate-x-1/2 w-full max-w-5xl h-[90vh] glass-drawer rounded-t-[3rem] flex flex-col shadow-[0_-20px_100px_rgba(0,0,0,0.7)] overflow-hidden pointer-events-auto z-[2000] select-none touch-none"
                >
                    {/* Grabber Pill */}
                    <div
                        className="flex justify-center pt-3 pb-1 shrink-0 cursor-grab active:cursor-grabbing"
                        onClick={() => {
                            haptics.selection();
                            onClose();
                        }}
                    >
                        <div className="w-10 h-1.5 bg-border-default hover:bg-text-muted rounded-full transition-colors active:scale-95" />
                    </div>

                    {/* Fixed Header */}
                    <div className="p-6 sm:p-8 border-b border-border-subtle flex justify-between items-center bg-surface-subtle shrink-0">
                        <div>
                            <h3 className="text-2xl font-black text-primary tracking-tighter uppercase italic heading-apple">Add New Asset</h3>
                            <p className="text-[10px] text-text-muted font-bold uppercase tracking-[4px] mt-1">Portfolio Expansion Engine</p>
                        </div>
                        <div className="flex items-center gap-3">
                            <button
                                onClick={() => {
                                    haptics.selection();
                                    onClose();
                                }}
                                className="w-12 h-12 rounded-full bg-surface-subtle border border-border-subtle flex items-center justify-center text-text-muted hover:text-primary active:scale-90 transition-all shadow-xl group touch-manipulation"
                                aria-label="Close"
                            >
                                <ChevronDown size={24} className="group-hover:translate-y-0.5 transition-transform" />
                            </button>
                        </div>
                    </div>

                    {/* Scrollable Form Content */}
                    <div className="overflow-y-auto flex-1 custom-scrollbar select-text">
                        <div className="p-6 sm:p-10 space-y-6">
                            <div>
                                <label className="block text-[10px] font-black text-text-muted uppercase tracking-widest mb-2">Asset Name</label>
                                <input
                                    type="text"
                                    required
                                    value={formData.name}
                                    onChange={e => setFormData({ ...formData, name: e.target.value })}
                                    placeholder="e.g. Axis Bluechip Fund"
                                    className="w-full bg-surface-subtle border border-border-subtle rounded-2xl px-5 py-4 text-sm focus:outline-none focus:border-border-default transition-all placeholder:text-text-muted text-primary"
                                />
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-xs font-medium text-text-muted mb-1">Type</label>
                                    <select
                                        value={formData.asset_type}
                                        onChange={e => {
                                            const nextType = e.target.value;
                                            const nextSource =
                                                nextType === 'STOCK' || nextType === 'ETF'
                                                    ? 'YFINANCE'
                                                    : nextType === 'MUTUAL_FUND'
                                                        ? 'MFAPI'
                                                        : 'MANUAL';
                                            setFormData({ ...formData, asset_type: nextType, api_source: nextSource });
                                        }}
                                        className="w-full bg-surface-subtle border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary appearance-none cursor-pointer"
                                    >
                                        <option value="MUTUAL_FUND" className="bg-surface text-primary">Mutual Fund / SIP</option>
                                        <option value="STOCK" className="bg-surface text-primary">Stock</option>
                                        <option value="ETF" className="bg-surface text-primary">ETF</option>
                                        <option value="BROKER_CASH" className="bg-surface text-primary">Broker Wallet (Cash)</option>
                                        <option value="FD" className="bg-surface text-primary">Fixed Deposit (FD)</option>
                                        <option value="RD" className="bg-surface text-primary">Recurring Deposit (RD)</option>
                                        <option value="APY" className="bg-surface text-primary">Atal Pension Yojana (APY)</option>
                                        <option value="PLI" className="bg-surface text-primary">Postal Life Insurance (PLI)</option>
                                        <option value="PF" className="bg-surface text-primary">Provident Fund (PF)</option>
                                        <option value="GOLD" className="bg-surface text-primary">Gold / SGB</option>
                                        <option value="OTHER" className="bg-surface text-primary">Other Asset</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="block text-xs font-medium text-text-muted mb-1">Source</label>
                                    <select
                                        value={formData.api_source}
                                        onChange={e => setFormData({ ...formData, api_source: e.target.value })}
                                        className="w-full bg-surface-subtle border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary appearance-none cursor-pointer"
                                    >
                                        <option value="MFAPI" className="bg-surface text-primary">MF API (India)</option>
                                        <option value="YFINANCE" className="bg-surface text-primary">Yahoo Finance</option>
                                        <option value="MANUAL" className="bg-surface text-primary">Manual</option>
                                    </select>
                                </div>
                            </div>

                            {formData.api_source !== 'MANUAL' && (
                                <div>
                                    <label className="block text-xs font-medium text-text-muted mb-1">
                                        {formData.api_source === 'MFAPI' ? 'Search Mutual Fund Scheme' : 'Ticker / Scheme Code'}
                                    </label>

                                    {formData.api_source === 'MFAPI' ? (
                                        <div className="relative">
                                            <div className="relative">
                                                <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" size={16} />
                                                <input
                                                    type="text"
                                                    value={searchTerm}
                                                    onChange={e => { setSearchTerm(e.target.value); setShowDropdown(true); }}
                                                    onFocus={() => setShowDropdown(true)}
                                                    placeholder="Search e.g. Axis Bluechip..."
                                                    className="w-full bg-surface-subtle border border-border-subtle rounded-xl pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary placeholder:text-text-muted"
                                                />
                                                {isSchemesLoading && (
                                                    <div className="absolute right-3 top-1/2 -translate-y-1/2 animate-spin w-4 h-4 border-2 border-border-subtle border-t-primary rounded-full"></div>
                                                )}
                                            </div>

                                            {/* Dropdown */}
                                            {showDropdown && searchTerm.length > 1 && (
                                                <div className="absolute z-50 w-full mt-1 bg-surface border border-border-subtle rounded-xl max-h-60 overflow-y-auto shadow-2xl custom-scrollbar">
                                                    {schemes
                                                        .filter(s => s.schemeName.toLowerCase().includes(searchTerm.toLowerCase()))
                                                        .slice(0, 50)
                                                        .map(s => (
                                                            <button
                                                                key={s.schemeCode}
                                                                type="button"
                                                                onClick={() => {
                                                                    setFormData({
                                                                        ...formData,
                                                                        ticker_symbol: s.schemeCode,
                                                                        name: s.schemeName // Auto-fill name
                                                                    });
                                                                    setSearchTerm(s.schemeName);
                                                                    setShowDropdown(false);
                                                                }}
                                                                className="w-full text-left px-4 py-3 hover:bg-surface-hover border-b border-border-subtle/50 last:border-0 text-xs transition-colors group"
                                                            >
                                                                <p className="font-bold text-primary group-hover:text-accent-text">{s.schemeName}</p>
                                                                <p className="text-[10px] text-text-muted mt-0.5">Code: {s.schemeCode}</p>
                                                            </button>
                                                        ))}
                                                    {schemes.filter(s => s.schemeName.toLowerCase().includes(searchTerm.toLowerCase())).length === 0 && (
                                                        <div className="p-4 text-center text-xs text-text-muted">No schemes found</div>
                                                    )}
                                                </div>
                                            )}
                                            {formData.ticker_symbol && (
                                                <p className="text-[10px] text-accent-text mt-1 font-mono font-bold">
                                                    ✓ Code: {formData.ticker_symbol}
                                                </p>
                                            )}
                                        </div>
                                    ) : (
                                        <>
                                            <input
                                                type="text"
                                                required
                                                value={formData.ticker_symbol}
                                                onChange={e => setFormData({ ...formData, ticker_symbol: e.target.value })}
                                                placeholder="e.g. RELIANCE.NS"
                                                className="w-full bg-surface-subtle border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors font-mono text-primary placeholder:text-text-muted"
                                            />
                                            <p className="text-[10px] text-text-muted mt-1">
                                                Use Ticker Symbol (e.g., RELIANCE.NS for NSE)
                                            </p>
                                        </>
                                    )}
                                </div>
                            )}

                            {/* Manual Entry Fields */}
                            {formData.api_source === 'MANUAL' && (
                                <div className="space-y-4 p-4 bg-surface-subtle rounded-xl border border-border-subtle">
                                    <p className="text-xs text-primary font-medium">📝 Manual Entry</p>
                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Current Units
                                            </label>
                                            <input
                                                type="number"
                                                step="0.001"
                                                required
                                                value={formData.current_units}
                                                onChange={e => setFormData({ ...formData, current_units: e.target.value })}
                                                placeholder="e.g. 2500"
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Total Invested (₹)
                                            </label>
                                            <input
                                                type="number"
                                                step="0.01"
                                                required
                                                value={formData.total_invested}
                                                onChange={e => setFormData({ ...formData, total_invested: e.target.value })}
                                                placeholder="e.g. 100000"
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* FD/RD Specific Fields */}
                            {(formData.asset_type === 'FD' || formData.asset_type === 'RD') && (
                                <div className="space-y-4 p-4 bg-surface-subtle rounded-xl border border-border-subtle">
                                    <p className="text-xs text-primary font-medium">
                                        💰 {formData.asset_type === 'FD' ? 'Fixed Deposit' : 'Recurring Deposit'} Details
                                    </p>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Principal Amount (₹)
                                            </label>
                                            <input
                                                type="number"
                                                step="0.01"
                                                required
                                                value={formData.total_invested}
                                                onChange={e => setFormData({ ...formData, total_invested: e.target.value })}
                                                placeholder={formData.asset_type === 'FD' ? "e.g. 100000" : "e.g. 5000 (monthly)"}
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                            <p className="text-[10px] text-text-muted mt-1">
                                                {formData.asset_type === 'FD' ? 'One-time deposit' : 'Monthly deposit amount'}
                                            </p>
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Interest Rate (% p.a.)
                                            </label>
                                            <input
                                                type="number"
                                                step="0.01"
                                                required
                                                value={formData.interest_rate}
                                                onChange={e => setFormData({ ...formData, interest_rate: e.target.value })}
                                                placeholder="e.g. 7.5"
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                        </div>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Start Date
                                            </label>
                                            <input
                                                type="date"
                                                required
                                                value={formData.investment_start_date}
                                                onChange={e => setFormData({ ...formData, investment_start_date: e.target.value })}
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-text-muted mb-1">
                                                Maturity Date
                                            </label>
                                            <input
                                                type="date"
                                                required
                                                value={formData.maturity_date}
                                                onChange={e => setFormData({ ...formData, maturity_date: e.target.value })}
                                                className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                            />
                                        </div>
                                    </div>

                                    <div>
                                        <label className="block text-xs font-medium text-text-muted mb-1">
                                            Maturity Amount (₹) <span className="text-[10px] text-text-muted">(Optional, from FD certificate)</span>
                                        </label>
                                        <input
                                            type="number"
                                            step="0.01"
                                            value={formData.maturity_amount}
                                            onChange={e => setFormData({ ...formData, maturity_amount: e.target.value })}
                                            placeholder="e.g. 31989"
                                            className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                        />
                                    </div>

                                    <p className="text-[10px] text-text-muted">
                                        💡 We'll calculate the current value based on interest accrued till today
                                    </p>
                                </div>
                            )}

                            {/* Existing Holdings Section - Only for Mutual Funds/Stocks */}
                            {formData.asset_type !== 'FD' && formData.asset_type !== 'RD' && (
                                <div className="border-t border-border-subtle pt-4 mt-2">
                                    <button
                                        type="button"
                                        onClick={() => setShowExistingFields(!showExistingFields)}
                                        className="w-full text-left text-sm font-medium text-accent-text hover:text-accent-solid-hover transition-colors flex items-center justify-between p-3 bg-accent-subtle rounded-xl border border-accent-border hover:border-accent-border/60"
                                    >
                                        <span>📊 Already own this asset? Add existing holdings</span>
                                        <span className="text-lg font-bold">{showExistingFields ? '−' : '+'}</span>
                                    </button>

                                    {showExistingFields && (
                                        <motion.div
                                            initial={{ opacity: 0, height: 0 }}
                                            animate={{ opacity: 1, height: 'auto' }}
                                            className="mt-4 space-y-4 p-4 bg-surface-subtle rounded-xl border border-border-subtle"
                                        >
                                            <p className="text-xs text-text-muted">
                                                Enter your current holdings to calculate accurate returns (XIRR)
                                            </p>

                                            <div className="grid grid-cols-2 gap-4">
                                                <div>
                                                    <label className="block text-xs font-medium text-text-muted mb-1">
                                                        Current Units
                                                    </label>
                                                    <input
                                                        type="number"
                                                        step="0.001"
                                                        value={formData.current_units}
                                                        onChange={e => setFormData({ ...formData, current_units: e.target.value })}
                                                        placeholder="e.g. 2500"
                                                        className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                                    />
                                                </div>
                                                <div>
                                                    <label className="block text-xs font-medium text-text-muted mb-1">
                                                        Total Invested (₹)
                                                    </label>
                                                    <input
                                                        type="number"
                                                        step="0.01"
                                                        value={formData.total_invested}
                                                        onChange={e => setFormData({ ...formData, total_invested: e.target.value })}
                                                        placeholder="e.g. 100000"
                                                        className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                                    />
                                                </div>
                                            </div>

                                            <div>
                                                <label className="block text-xs font-medium text-text-muted mb-1">
                                                    When did you start investing?
                                                </label>
                                                <input
                                                    type="date"
                                                    value={formData.investment_start_date}
                                                    onChange={e => setFormData({ ...formData, investment_start_date: e.target.value })}
                                                    className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default transition-colors text-primary"
                                                />
                                                <p className="text-[10px] text-text-muted mt-1">
                                                    Helps calculate accurate XIRR
                                                </p>
                                            </div>

                                            <div>
                                                <label className="block text-xs font-medium text-text-muted mb-1">
                                                    Investment Type
                                                </label>
                                                <select
                                                    value={formData.investment_type}
                                                    onChange={e => setFormData({ ...formData, investment_type: e.target.value })}
                                                    className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary appearance-none cursor-pointer"
                                                >
                                                    <option value="SIP" className="bg-surface text-primary">SIP (Monthly)</option>
                                                    <option value="LUMPSUM" className="bg-surface text-primary">Lump Sum</option>
                                                </select>
                                                <p className="text-[10px] text-text-muted mt-1">
                                                    SIP: Regular monthly investments | Lump Sum: One-time investment
                                                </p>
                                            </div>
                                        </motion.div>
                                    )}
                                </div>
                            )}

                            {/* Account & Nominee Details (Optional) */}
                            <div className="border-t border-border-subtle pt-4 mt-2">
                                <p className="text-xs font-bold text-text-muted uppercase tracking-wider mb-3">
                                    Account & Nominee Details (Optional)
                                </p>
                                <div className="grid grid-cols-2 gap-3">
                                    <div>
                                        <label className="block text-xs font-medium text-text-muted mb-1">
                                            Bank / Institution
                                        </label>
                                        <input
                                            type="text"
                                            value={formData.institution_name}
                                            onChange={e => setFormData({ ...formData, institution_name: e.target.value })}
                                            placeholder="e.g. Axis Bank, Groww"
                                            className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-xs font-medium text-text-muted mb-1">
                                            Folio / Account / PRAN #
                                        </label>
                                        <input
                                            type="text"
                                            value={formData.account_number_or_folio}
                                            onChange={e => setFormData({ ...formData, account_number_or_folio: e.target.value })}
                                            placeholder="e.g. Folio #, A/c #"
                                            className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-xs font-medium text-text-muted mb-1">
                                            Registered Nominee
                                        </label>
                                        <input
                                            type="text"
                                            value={formData.nominee_name}
                                            onChange={e => setFormData({ ...formData, nominee_name: e.target.value })}
                                            placeholder="e.g. Spouse / Mother"
                                            className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-xs font-medium text-text-muted mb-1">
                                            Remarks & Notes
                                        </label>
                                        <input
                                            type="text"
                                            value={formData.remarks}
                                            onChange={e => setFormData({ ...formData, remarks: e.target.value })}
                                            placeholder="e.g. Locker, Branch"
                                            className="w-full bg-surface border border-border-subtle rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-border-default text-primary"
                                        />
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Fixed Footer with Submit Button */}
                    <div className="p-6 border-t border-border-subtle bg-surface-subtle/30 flex-shrink-0">
                        <button
                            type="submit"
                            onClick={handleSubmit}
                            disabled={loading}
                            className="w-full py-4 rounded-xl bg-accent hover:bg-accent-hover text-accent-contrast font-semibold text-sm flex items-center justify-center gap-2 transition-all active:scale-[0.98] shadow-sm disabled:opacity-50"
                        >
                            {loading ? <div className="animate-spin w-5 h-5 border-2 border-current/30 border-t-current rounded-full"></div> : <><Save size={18} /> Deploy Asset to Portfolio</>}
                        </button>
                    </div>
                </motion.div>
            </div>
        </AnimatePresence>
    );
};
