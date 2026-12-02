
import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Search, Link as LinkIcon, Check, Layers, ListFilter, Plus } from 'lucide-react';
import { api } from '../../lib/api';
import { toast } from '../../lib/toast';
import { AddHoldingModal } from './AddHoldingModal';

function getOrdinalSuffix(day: number): string {
    if (day > 3 && day < 21) return 'th';
    switch (day % 10) {
        case 1:  return "st";
        case 2:  return "nd";
        case 3:  return "rd";
        default: return "th";
    }
}

interface Holding {
    id: string;
    name: string;
    asset_type: string;
}

interface WealthLinkerProps {
    isOpen: boolean;
    onClose: () => void;
    holdings: Holding[];
    onLinkSuccess: () => void;
}

interface RecurringGroup {
    key: string;
    amount: number;
    dayOfMonth?: number;
    merchant: string;
    count: number;
    totalAmount: number;
    suggestedHoldingId?: string;
    suggestedHoldingName?: string;
}

export const WealthLinker: React.FC<WealthLinkerProps> = ({ isOpen, onClose, holdings, onLinkSuccess }) => {
    const [step, setStep] = useState<'SELECT_TXN' | 'SELECT_HOLDING' | 'TRADE_DETAILS'>('SELECT_TXN');
    const [activeTab, setActiveTab] = useState<'RECURRING' | 'INDIVIDUAL'>('RECURRING');
    const [transactions, setTransactions] = useState<any[]>([]);
    const [selectedTxn, setSelectedTxn] = useState<any | null>(null);
    const [tradeTargetHolding, setTradeTargetHolding] = useState<Holding | null>(null);
    const [tradeQty, setTradeQty] = useState<string>('');
    const [tradePrice, setTradePrice] = useState<string>('');
    const [tradeCharges, setTradeCharges] = useState<string>('0');
    const [loading, setLoading] = useState(false);
    const [autoDetecting, setAutoDetecting] = useState(false);
    const [searchTerm, setSearchTerm] = useState('');
    const [batchHoldingSelections, setBatchHoldingSelections] = useState<{ [groupKey: string]: string }>({});
    const [holdingsList, setHoldingsList] = useState<Holding[]>(holdings);
    const [isAddHoldingOpen, setIsAddHoldingOpen] = useState(false);
    const [targetGroupForNewHolding, setTargetGroupForNewHolding] = useState<string | null>(null);

    React.useEffect(() => {
        setHoldingsList(holdings);
    }, [holdings]);

    const handleNewHoldingCreated = async (newHolding?: any) => {
        setIsAddHoldingOpen(false);
        onLinkSuccess();
        if (newHolding) {
            setHoldingsList(prev => [newHolding, ...prev.filter(h => h.id !== newHolding.id)]);
            if (targetGroupForNewHolding) {
                setBatchHoldingSelections(prev => ({ ...prev, [targetGroupForNewHolding]: newHolding.id }));
                setTargetGroupForNewHolding(null);
            } else if (step === 'SELECT_HOLDING' && selectedTxn) {
                await handleLink(newHolding.id, selectedTxn.id);
            }
        }
    };

    const fetchTransactions = async () => {
        setLoading(true);
        try {
            const res = await api.get('/wealth/unassigned-transactions');
            setTransactions(res.data || []);
        } catch (error) {
            console.error("Failed to fetch unassigned transactions", error);
        } finally {
            setLoading(false);
        }
    };

    React.useEffect(() => {
        if (isOpen && step === 'SELECT_TXN') {
            fetchTransactions();
        }
    }, [isOpen, step]);

    // Group transactions by recurring pattern (Amount + Day of Month)
    const recurringGroups = React.useMemo(() => {
        const map = new Map<string, RecurringGroup>();
        transactions.forEach(t => {
            const amt = Math.abs(t.amount);
            const day = t.transaction_date ? new Date(t.transaction_date).getDate() : undefined;
            const key = day !== undefined ? `${amt}_day_${day}` : `${amt}`;
            if (!map.has(key)) {
                map.set(key, {
                    key,
                    amount: amt,
                    dayOfMonth: day,
                    merchant: t.merchant_name || 'Investment',
                    count: 0,
                    totalAmount: 0,
                    suggestedHoldingId: t.suggested_holding_id,
                    suggestedHoldingName: t.suggested_holding_name
                });
            }
            const g = map.get(key)!;
            g.count += 1;
            g.totalAmount += amt;
            if (!g.suggestedHoldingId && t.suggested_holding_id) {
                g.suggestedHoldingId = t.suggested_holding_id;
                g.suggestedHoldingName = t.suggested_holding_name;
            }
        });
        return Array.from(map.values()).sort((a, b) => b.count - a.count);
    }, [transactions]);

    const handleBatchLink = async (group: RecurringGroup, holdingId?: string) => {
        const selectedHolding = holdingId || batchHoldingSelections[group.key] || group.suggestedHoldingId;
        if (!selectedHolding) {
            toast.warning("Please select an asset to map this recurring SIP to.");
            return;
        }
        setLoading(true);
        try {
            const res = await api.post('/wealth/batch-map-recurring', {
                holding_id: selectedHolding,
                amount: group.amount,
                day_of_month: group.dayOfMonth,
                create_rule: true
            });
            toast.success(`Successfully linked ${res.data.linked_count} transactions!`);
            onLinkSuccess();
            fetchTransactions();
        } catch (error) {
            console.error("Batch link error", error);
            toast.error("Failed to batch link transactions");
        } finally {
            setLoading(false);
        }
    };

    const handleLink = async (holdingId: string, txnObj?: any) => {
        const txn = txnObj || selectedTxn;
        const targetId = txn?.id;
        if (!targetId) return;

        const targetHolding = holdingsList.find(h => h.id === holdingId);
        if (targetHolding && ['STOCK', 'ETF'].includes(targetHolding.asset_type)) {
            setSelectedTxn(txn);
            setTradeTargetHolding(targetHolding);
            setTradeQty('');
            setTradePrice('');
            setTradeCharges('0');
            setStep('TRADE_DETAILS');
            return;
        }

        setLoading(true);
        try {
            await api.post('/wealth/map-transaction', {
                transaction_id: targetId,
                holding_id: holdingId,
                create_rule: false
            });
            toast.success("Transaction mapped to asset");
            onLinkSuccess();
            setTransactions(prev => prev.filter(t => t.id !== targetId));
            if (selectedTxn?.id === targetId) {
                setStep('SELECT_TXN');
                setSelectedTxn(null);
            }
        } catch (error) {
            console.error("Linking failed", error);
            toast.error("Failed to link transaction");
        } finally {
            setLoading(false);
        }
    };

    const handleTradeLinkSubmit = async (skipSnapshot = false) => {
        if (!selectedTxn || !tradeTargetHolding) return;
        if (!skipSnapshot && (!tradeQty || !tradePrice)) {
            toast.warning("Enter Quantity and Execution Price, or choose Already Logged.");
            return;
        }
        setLoading(true);
        try {
            await api.post('/wealth/map-transaction', {
                transaction_id: selectedTxn.id,
                holding_id: tradeTargetHolding.id,
                create_rule: false,
                quantity: skipSnapshot ? null : parseFloat(tradeQty),
                execution_price: skipSnapshot ? null : parseFloat(tradePrice),
                charges: skipSnapshot ? 0 : parseFloat(tradeCharges || '0'),
                skip_snapshot: skipSnapshot,
            });
            toast.success(skipSnapshot ? "Transaction marked as linked" : "Trade recorded & linked");
            onLinkSuccess();
            setTransactions(prev => prev.filter(t => t.id !== selectedTxn.id));
            setStep('SELECT_TXN');
            setSelectedTxn(null);
            setTradeTargetHolding(null);
        } catch (error) {
            console.error("Trade linking failed", error);
            toast.error("Failed to link trade");
        } finally {
            setLoading(false);
        }
    };

    const handleAutoDetect = async () => {
        setAutoDetecting(true);
        try {
            const res = await api.post('/wealth/auto-detect-portfolio');
            toast.success(`Auto-detected ${res.data.holdings_created} new assets and linked ${res.data.transactions_linked} transactions!`);
            onLinkSuccess();
            fetchTransactions();
        } catch (error) {
            console.error("Auto detect failed", error);
            toast.error("Auto detection encountered an issue");
        } finally {
            setAutoDetecting(false);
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
                    onClick={onClose}
                    className="absolute inset-0 bg-black/80 backdrop-blur-md pointer-events-auto"
                />
                <motion.div
                    initial={{ y: '100%' }}
                    animate={{ y: 0 }}
                    exit={{ y: '100%' }}
                    transition={{ type: 'spring', damping: 30, stiffness: 300, mass: 0.8 }}
                    className="absolute bottom-0 left-1/2 -translate-x-1/2 w-full max-w-4xl h-[90vh] bg-page border-t border-border-subtle rounded-t-[3rem] flex flex-col shadow-[0_-20px_100px_rgba(0,0,0,0.5)] overflow-hidden pointer-events-auto z-[2000]"
                >
                    {/* Header */}
                    <div className="p-4 sm:p-8 border-b border-border-subtle flex justify-between items-center bg-surface-subtle shrink-0">
                        <div>
                            <h3 className="text-xl sm:text-2xl font-black text-primary tracking-tighter uppercase italic flex items-center gap-2.5 sm:gap-3">
                                <LinkIcon className="text-primary" size={24} />
                                Asset Linker
                            </h3>
                            <p className="text-[9px] sm:text-[10px] text-text-muted font-bold uppercase tracking-[3px] sm:tracking-[4px] mt-0.5 sm:mt-1">Transaction-to-Asset Mapping Engine</p>
                        </div>
                        <div className="flex items-center gap-3">
                            <button
                                onClick={onClose}
                                className="w-10 h-10 sm:w-12 sm:h-12 rounded-full bg-surface-subtle border border-border-subtle flex items-center justify-center text-text-muted hover:text-primary active:scale-90 transition-all shadow-md group"
                            >
                                <ChevronDown size={22} className="group-hover:translate-y-0.5 transition-transform" />
                            </button>
                        </div>
                    </div>

                    {/* Content */}
                    <div className="flex-1 overflow-hidden p-4 sm:p-8 flex flex-col">

                        {step === 'SELECT_TXN' ? (
                            <>
                                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 mb-4">
                                    <div>
                                        <p className="text-text-muted text-sm">
                                            {transactions.length} unassigned investment contribution{transactions.length === 1 ? '' : 's'}
                                        </p>
                                        <p className="text-[11px] text-text-muted opacity-70">
                                            Mapped using dedicated database relation table (no tags on transactions).
                                        </p>
                                    </div>
                                    {transactions.length > 0 && (
                                        <button
                                            onClick={handleAutoDetect}
                                            disabled={autoDetecting}
                                            className="px-3.5 py-2 rounded-xl bg-accent text-accent-contrast font-semibold text-xs hover:bg-accent-hover transition-all flex items-center gap-1.5 shadow-sm active:scale-95 disabled:opacity-50"
                                        >
                                            {autoDetecting ? "Detecting..." : "⚡ Auto-Detect & Map All"}
                                        </button>
                                    )}
                                </div>

                                {/* Tabs for Recurring vs All */}
                                {transactions.length > 0 && (
                                    <div className="flex items-center gap-2 mb-4 p-1 bg-surface-subtle rounded-xl border border-border-subtle w-fit">
                                        <button
                                            onClick={() => setActiveTab('RECURRING')}
                                            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all ${activeTab === 'RECURRING' ? 'bg-surface text-primary shadow-sm' : 'text-text-muted hover:text-primary'}`}
                                        >
                                            <Layers size={14} /> Recurring Patterns ({recurringGroups.length})
                                        </button>
                                        <button
                                            onClick={() => setActiveTab('INDIVIDUAL')}
                                            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all ${activeTab === 'INDIVIDUAL' ? 'bg-surface text-primary shadow-sm' : 'text-text-muted hover:text-primary'}`}
                                        >
                                            <ListFilter size={14} /> Individual ({transactions.length})
                                        </button>
                                    </div>
                                )}

                                {loading && transactions.length === 0 ? (
                                    <div className="flex-1 flex items-center justify-center">
                                        <div className="animate-spin w-6 h-6 border-2 border-primary/30 border-t-primary rounded-full"></div>
                                    </div>
                                ) : activeTab === 'RECURRING' && transactions.length > 0 ? (
                                    <div className="flex-1 overflow-y-auto space-y-3 custom-scrollbar pr-1 pb-6">
                                        <p className="text-xs text-text-muted mb-1">
                                            Link your recurring monthly SIPs in 1-click by matching the fixed amount & day of month:
                                        </p>
                                        {recurringGroups.map(group => {
                                            const selectedId = batchHoldingSelections[group.key] || group.suggestedHoldingId || '';
                                            return (
                                                <div
                                                    key={group.key}
                                                    className="p-3.5 sm:p-4 rounded-2xl border border-border-subtle bg-surface-subtle hover:bg-surface-hover transition-colors flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3"
                                                >
                                                    <div className="min-w-0 flex-1 w-full sm:w-auto">
                                                        <div className="flex flex-wrap items-center gap-2">
                                                            <span className="font-bold text-primary font-mono text-base">₹{group.amount.toLocaleString('en-IN')}</span>
                                                            {group.dayOfMonth && (
                                                                <span className="text-[10px] px-2 py-0.5 rounded-full bg-accent/15 text-accent font-semibold">
                                                                    {group.dayOfMonth}{getOrdinalSuffix(group.dayOfMonth)} of month
                                                                </span>
                                                            )}
                                                            <span className="text-xs text-text-muted">
                                                                • {group.count} debit{group.count === 1 ? '' : 's'} (₹{group.totalAmount.toLocaleString('en-IN')})
                                                            </span>
                                                        </div>
                                                        <p className="text-xs text-text-muted mt-1 truncate">{group.merchant}</p>
                                                    </div>

                                                    <div className="flex items-center gap-2 w-full sm:w-auto min-w-0 shrink-0">
                                                        <div className="relative flex-1 sm:w-56 min-w-0">
                                                            <select
                                                                value={selectedId}
                                                                onChange={(e) => {
                                                                    if (e.target.value === '__ADD_NEW__') {
                                                                        setTargetGroupForNewHolding(group.key);
                                                                        setIsAddHoldingOpen(true);
                                                                    } else {
                                                                        setBatchHoldingSelections(prev => ({ ...prev, [group.key]: e.target.value }));
                                                                    }
                                                                }}
                                                                className="w-full bg-surface border border-border-subtle text-xs text-primary rounded-xl px-2.5 py-2 pr-7 focus:outline-none focus:border-border-default truncate appearance-none cursor-pointer"
                                                            >
                                                                <option value="">Select Asset...</option>
                                                                <option value="__ADD_NEW__" className="bg-surface text-accent font-bold">✨ + Add New Asset...</option>
                                                                {holdingsList.map(h => (
                                                                    <option key={h.id} value={h.id} className="bg-surface text-primary">
                                                                        {h.name} ({h.asset_type})
                                                                    </option>
                                                                ))}
                                                            </select>
                                                            <ChevronDown size={14} className="absolute right-2 top-1/2 -translate-y-1/2 text-text-muted pointer-events-none" />
                                                        </div>

                                                        <button
                                                            type="button"
                                                            onClick={() => {
                                                                setTargetGroupForNewHolding(group.key);
                                                                setIsAddHoldingOpen(true);
                                                            }}
                                                            title="Add new asset to portfolio"
                                                            className="px-2.5 py-2 rounded-xl border border-border-subtle bg-surface hover:bg-surface-hover text-text-muted hover:text-primary transition-all active:scale-95 shrink-0 flex items-center justify-center shadow-sm"
                                                        >
                                                            <Plus size={14} />
                                                        </button>

                                                        <button
                                                            onClick={() => handleBatchLink(group, selectedId)}
                                                            disabled={!selectedId || loading}
                                                            className="px-3.5 py-2 rounded-xl bg-primary text-text-inverse font-bold text-xs hover:opacity-90 transition-all disabled:opacity-40 whitespace-nowrap active:scale-95 shrink-0 flex items-center justify-center shadow-sm"
                                                        >
                                                            Link All {group.count}
                                                        </button>
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                ) : (
                                    <div className="flex-1 overflow-y-auto space-y-2.5 custom-scrollbar pr-1 pb-6">
                                        {transactions.map(txn => (
                                            <div
                                                key={txn.id}
                                                className="p-3.5 rounded-2xl border border-border-subtle bg-surface-subtle hover:bg-surface-hover transition-colors flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 group"
                                            >
                                                <div 
                                                    onClick={() => { setSelectedTxn(txn); setStep('SELECT_HOLDING'); }}
                                                    className="cursor-pointer flex-1 min-w-0 w-full"
                                                >
                                                    <div className="flex flex-wrap items-center gap-2">
                                                        <p className="font-semibold text-primary text-sm truncate">{txn.merchant_name || "Investment"}</p>
                                                        {txn.sub_category && (
                                                            <span className="text-[10px] px-2 py-0.5 rounded-full bg-surface border border-border-subtle text-text-muted">
                                                                {txn.sub_category}
                                                            </span>
                                                        )}
                                                    </div>
                                                    <div className="flex flex-wrap items-center gap-2 mt-1">
                                                        <p className="text-xs text-text-muted">{txn.transaction_date ? new Date(txn.transaction_date).toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' }) : ""}</p>
                                                        {txn.remarks && (
                                                            <span className="text-xs text-text-secondary italic truncate max-w-[200px]">
                                                                • "{txn.remarks}"
                                                            </span>
                                                        )}
                                                    </div>
                                                </div>

                                                <div className="flex flex-wrap items-center gap-2 w-full sm:w-auto justify-between sm:justify-end pt-2 sm:pt-0 border-t border-border-subtle/40 sm:border-t-0">
                                                    <p className="text-primary font-mono font-bold text-sm shrink-0">₹{Math.abs(txn.amount).toLocaleString('en-IN')}</p>
                                                    
                                                    <div className="flex flex-wrap items-center gap-2 min-w-0">
                                                        {txn.suggested_holding_id && (
                                                            <button
                                                                onClick={() => handleLink(txn.suggested_holding_id, txn)}
                                                                className="px-2.5 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 text-xs font-semibold transition-all flex items-center gap-1 active:scale-95 min-w-0 max-w-[190px] sm:max-w-xs"
                                                                title={`Map: ${txn.suggested_holding_name}`}
                                                            >
                                                                <Check size={12} className="shrink-0" />
                                                                <span className="truncate">Map: {txn.suggested_holding_name}</span>
                                                            </button>
                                                        )}

                                                        <button
                                                            onClick={() => { setSelectedTxn(txn); setStep('SELECT_HOLDING'); }}
                                                            className="px-2.5 py-1.5 rounded-lg bg-surface hover:bg-surface-hover border border-border-subtle text-xs text-text-muted hover:text-primary transition-colors whitespace-nowrap shrink-0"
                                                        >
                                                            Choose Asset →
                                                        </button>
                                                    </div>
                                                </div>
                                            </div>
                                        ))}
                                        {transactions.length === 0 && (
                                            <div className="text-center text-text-muted mt-12 py-8 bg-surface-subtle rounded-2xl border border-dashed border-border-subtle">
                                                <p className="font-medium text-sm text-primary">All caught up!</p>
                                                <p className="text-xs text-text-muted mt-1">No unassigned investment contributions found.</p>
                                            </div>
                                        )}
                                    </div>
                                )}
                            </>
                        ) : step === 'SELECT_HOLDING' ? (
                            <>
                                <div className="flex items-center justify-between mb-4">
                                    <button
                                        onClick={() => setStep('SELECT_TXN')}
                                        className="text-xs text-text-muted hover:text-primary transition-colors"
                                    >
                                        ← Back to Transactions
                                    </button>
                                    <div className="px-3 py-1 bg-accent-subtle rounded-full border border-border-subtle">
                                        <span className="text-xs text-primary font-medium">
                                            Linking: {selectedTxn?.merchant_name} (₹{Math.abs(selectedTxn?.amount || 0)})
                                        </span>
                                    </div>
                                </div>

                                <div className="flex items-center gap-2 mb-4">
                                    <div className="relative flex-1">
                                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" size={16} />
                                        <input
                                            type="text"
                                            placeholder="Search holdings..."
                                            value={searchTerm}
                                            onChange={(e) => setSearchTerm(e.target.value)}
                                            className="w-full bg-surface-subtle border border-border-subtle text-primary rounded-xl py-2 pl-10 pr-4 text-sm focus:outline-none focus:border-border-default placeholder:text-text-muted"
                                        />
                                    </div>
                                    <button
                                        onClick={() => {
                                            setTargetGroupForNewHolding(null);
                                            setIsAddHoldingOpen(true);
                                        }}
                                        className="px-3.5 py-2 rounded-xl bg-accent text-accent-contrast font-bold text-xs hover:bg-accent-hover transition-all flex items-center gap-1.5 active:scale-95 shadow-sm shrink-0 whitespace-nowrap"
                                    >
                                        <Plus size={14} /> Add New Asset
                                    </button>
                                </div>

                                <p className="text-text-muted text-xs mb-2">Select the Asset to link to:</p>

                                <div className="flex-1 overflow-y-auto space-y-2 custom-scrollbar pr-2">
                                    {holdingsList
                                        .filter(h => h.name.toLowerCase().includes(searchTerm.toLowerCase()))
                                        .map(h => (
                                            <div
                                                key={h.id}
                                                onClick={() => handleLink(h.id)}
                                                className="p-3 rounded-xl border border-border-subtle bg-surface-subtle hover:bg-surface-hover cursor-pointer transition-colors flex justify-between items-center"
                                            >
                                                <div>
                                                    <p className="font-medium text-primary">{h.name}</p>
                                                    <span className="text-xs px-1.5 py-0.5 rounded bg-surface text-text-muted">{h.asset_type}</span>
                                                </div>
                                                {loading ? (
                                                    <div className="animate-spin w-4 h-4 border-2 border-primary/30 border-t-primary rounded-full"></div>
                                                ) : (
                                                    <Check size={16} className="text-primary opacity-0 hover:opacity-100" />
                                                )}
                                            </div>
                                        ))}

                                    {holdingsList.filter(h => h.name.toLowerCase().includes(searchTerm.toLowerCase())).length === 0 && (
                                        <div className="text-center py-8 bg-surface-subtle rounded-2xl border border-dashed border-border-subtle">
                                            <p className="text-sm font-semibold text-primary">No matching assets found</p>
                                            <p className="text-xs text-text-muted mt-1 mb-3">Did you invest in a new mutual fund or asset today?</p>
                                            <button
                                                onClick={() => {
                                                    setTargetGroupForNewHolding(null);
                                                    setIsAddHoldingOpen(true);
                                                }}
                                                className="px-4 py-2 rounded-xl bg-accent text-accent-contrast font-bold text-xs hover:bg-accent-hover transition-all inline-flex items-center gap-1.5 active:scale-95 shadow-sm"
                                            >
                                                <Plus size={14} /> Add New Asset & Link
                                            </button>
                                        </div>
                                    )}
                                </div>
                            </>
                        ) : (
                            <div className="flex-1 overflow-y-auto space-y-5 pr-1 pb-6">
                                <div className="flex items-center justify-between">
                                    <button
                                        onClick={() => setStep('SELECT_HOLDING')}
                                        className="text-xs text-text-muted hover:text-primary transition-colors"
                                    >
                                        ← Back to Assets
                                    </button>
                                    <div className="px-3 py-1 bg-accent-subtle rounded-full border border-border-subtle">
                                        <span className="text-xs text-primary font-medium">
                                            Bank Debit: ₹{Math.abs(selectedTxn?.amount || 0).toLocaleString('en-IN')}
                                        </span>
                                    </div>
                                </div>

                                <div className="p-4 rounded-2xl border border-border-subtle bg-surface-subtle">
                                    <p className="text-xs text-text-muted uppercase font-bold tracking-wider">Linking to {tradeTargetHolding?.asset_type}</p>
                                    <p className="text-base font-bold text-primary mt-0.5">{tradeTargetHolding?.name}</p>
                                    <p className="text-[11px] text-text-muted mt-1">
                                        Enter exact shares & price (ex-brokerage), or mark as Already Logged if you entered this trade in Log Trade.
                                    </p>
                                </div>

                                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                                    <div>
                                        <label className="text-[11px] font-bold text-text-muted uppercase">Quantity (Shares)</label>
                                        <input
                                            type="number"
                                            step="0.0001"
                                            min="0.0001"
                                            value={tradeQty}
                                            onChange={e => setTradeQty(e.target.value)}
                                            placeholder="e.g. 199"
                                            className="w-full mt-1 px-3 py-2.5 rounded-xl bg-surface-subtle border border-border-subtle text-primary text-sm focus:outline-none focus:border-border-default"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-[11px] font-bold text-text-muted uppercase">Execution Price (₹)</label>
                                        <input
                                            type="number"
                                            step="0.01"
                                            min="0.01"
                                            value={tradePrice}
                                            onChange={e => {
                                                const p = e.target.value;
                                                setTradePrice(p);
                                                if (tradeQty && p && selectedTxn?.amount) {
                                                    const diff = Math.abs(selectedTxn.amount) - (parseFloat(tradeQty) * parseFloat(p));
                                                    if (diff >= 0) setTradeCharges(diff.toFixed(2));
                                                }
                                            }}
                                            placeholder="e.g. 102.36"
                                            className="w-full mt-1 px-3 py-2.5 rounded-xl bg-surface-subtle border border-border-subtle text-primary text-sm focus:outline-none focus:border-border-default"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-[11px] font-bold text-text-muted uppercase">Brokerage & Charges (₹)</label>
                                        <input
                                            type="number"
                                            step="0.01"
                                            min="0"
                                            value={tradeCharges}
                                            onChange={e => setTradeCharges(e.target.value)}
                                            placeholder="e.g. 27.37"
                                            className="w-full mt-1 px-3 py-2.5 rounded-xl bg-surface-subtle border border-border-subtle text-primary text-sm focus:outline-none focus:border-border-default"
                                        />
                                    </div>
                                </div>

                                <div className="flex flex-col sm:flex-row gap-3 pt-2">
                                    <button
                                        type="button"
                                        disabled={loading}
                                        onClick={() => handleTradeLinkSubmit(false)}
                                        className="flex-1 py-3 rounded-xl bg-white text-black font-bold text-xs hover:bg-neutral-200 transition-all disabled:opacity-50"
                                    >
                                        {loading ? 'Linking...' : 'Record Trade & Link'}
                                    </button>
                                    <button
                                        type="button"
                                        disabled={loading}
                                        onClick={() => handleTradeLinkSubmit(true)}
                                        className="sm:w-auto px-5 py-3 rounded-xl bg-surface-pill hover:bg-surface-hover text-text-secondary hover:text-primary border border-border-subtle font-semibold text-xs transition-all disabled:opacity-50"
                                    >
                                        Already Logged (Mark Linked)
                                    </button>
                                </div>
                            </div>
                        )}

                    </div>
                </motion.div>
            </div>

            <AddHoldingModal
                isOpen={isAddHoldingOpen}
                onClose={() => {
                    setIsAddHoldingOpen(false);
                    setTargetGroupForNewHolding(null);
                }}
                onSuccess={handleNewHoldingCreated}
            />
        </AnimatePresence>
    );
};
