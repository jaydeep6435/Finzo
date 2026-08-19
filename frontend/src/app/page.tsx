"use client";

import React, { useState, useEffect } from "react";
import {
  getCustomers,
  getIntegrationContract,
  getCampaigns,
  approveCampaign,
  rejectCampaign,
  runPipeline,
  getPipelineStatus,
  getDeliveryStatus,
  dispatchCohortCampaigns,
  getDatasets,
  getDashboardSummary,
  getModelBenchmarks,
  CustomerProfile,
  IntegrationContract,
  Campaign,
  DatasetInfo,
  DashboardSummary,
  ModelBenchmark,
} from "@/lib/api";

const INR = (n?: number | null) => {
  if (n === null || n === undefined || isNaN(n)) return "Not available";
  return "₹" + Math.round(n).toLocaleString("en-IN");
};

const INTERNAL_TO_CATALOG_ID: Record<string, string> = {
  everyday_credit_card: "P001",
  premium_rewards_credit_card: "P002",
  quick_personal_loan: "P003",
  dream_home_loan: "P004",
  secure_fixed_deposit: "P005",
  growth_mutual_fund_plan: "P006",
  family_life_insurance: "P007",
  premium_savings_account: "P008",
  digital_first_savings_account: "P009",
  two_wheeler_auto_loan: "P010",
};

export default function App() {
  const [activeView, setActiveView] = useState<"customer360" | "datasets" | "models" | "campaigns" | "review">("customer360");
  const [isDemoTab, setIsDemoTab] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  
  // Real backend data states
  const [customerList, setCustomerList] = useState<CustomerProfile[]>([]);
  const [loadingCustomers, setLoadingCustomers] = useState(true);
  const [selectedCustomerId, setSelectedCustomerId] = useState<string | null>(null);
  
  const [contract, setContract] = useState<IntegrationContract | null>(null);
  const [loadingContract, setLoadingContract] = useState(false);
  
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);

  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [dashboardSummary, setDashboardSummary] = useState<DashboardSummary | null>(null);
  const [modelBenchmarks, setModelBenchmarks] = useState<ModelBenchmark[]>([]);

  const [decisions, setDecisions] = useState<Record<string, "approved" | "rejected">>({});
  const [pipelineRunning, setPipelineRunning] = useState(false);
  const [pipelineJobId, setPipelineJobId] = useState<string | null>(null);
  const [pipelineStatus, setPipelineStatus] = useState<string>("");

  const [cohortToast, setCohortToast] = useState<string | null>(null);
  const [dispatchingCohort, setDispatchingCohort] = useState(false);

  // Initial load for metadata
  useEffect(() => {
    let isMounted = true;
    getDatasets().then((d) => isMounted && setDatasets(d)).catch(console.error);
    getDashboardSummary().then((s) => isMounted && setDashboardSummary(s)).catch(console.error);
    getModelBenchmarks().then((m) => isMounted && setModelBenchmarks(m)).catch(console.error);
    getCampaigns().then((c) => isMounted && setCampaigns(c)).catch(console.error);
    return () => {
      isMounted = false;
    };
  }, []);

  // Fetch customer list on demo tab or search change
  useEffect(() => {
    let isMounted = true;
    const timer = setTimeout(async () => {
      try {
        const data = await getCustomers(isDemoTab, searchQuery);
        if (!isMounted) return;
        setCustomerList(data || []);
        if (data && data.length > 0) {
          setSelectedCustomerId((prev) => {
            if (!prev || !data.some((c) => c.customer_id === prev)) {
              return data[0].customer_id;
            }
            return prev;
          });
        } else {
          setSelectedCustomerId(null);
        }
      } catch (err) {
        console.error("Error fetching customers:", err);
        if (isMounted) {
          setCustomerList([]);
          setSelectedCustomerId(null);
        }
      } finally {
        if (isMounted) setLoadingCustomers(false);
      }
    }, 150);
    return () => {
      isMounted = false;
      clearTimeout(timer);
    };
  }, [isDemoTab, searchQuery]);

  // Fetch integration contract when selected customer changes
  useEffect(() => {
    if (!selectedCustomerId) {
      return;
    }
    let isMounted = true;
    getIntegrationContract(selectedCustomerId)
      .then((data) => {
        if (isMounted) {
          setContract(data);
          setLoadingContract(false);
        }
      })
      .catch((err) => {
        console.error("Error fetching integration contract:", err);
        if (isMounted) {
          setContract(null);
          setLoadingContract(false);
        }
      });
    return () => {
      isMounted = false;
    };
  }, [selectedCustomerId]);

  // Pipeline execution polling
  useEffect(() => {
    if (!pipelineJobId) return;
    const interval = setInterval(async () => {
      try {
        const res = await getPipelineStatus(pipelineJobId);
        setPipelineStatus(res.status);
        if (res.status === "completed" || res.status === "failed") {
          clearInterval(interval);
          setPipelineRunning(false);
          setPipelineJobId(null);
          // Refresh data from backend
          if (selectedCustomerId) {
            getIntegrationContract(selectedCustomerId).then(setContract).catch(console.error);
          }
          getCampaigns().then(setCampaigns).catch(console.error);
          getDashboardSummary().then(setDashboardSummary).catch(console.error);
        }
      } catch {
        clearInterval(interval);
        setPipelineRunning(false);
        setPipelineJobId(null);
      }
    }, 1500);
    return () => clearInterval(interval);
  }, [pipelineJobId, selectedCustomerId]);

  const handleRunPipeline = async (mode: "LIVE_DEMO" | "DRY_RUN") => {
    setPipelineRunning(true);
    setPipelineStatus("Initiating execution...");
    try {
      const res = await runPipeline(mode === "LIVE_DEMO" ? "demo" : "full", mode);
      setPipelineJobId(res.job_id);
      setPipelineStatus("Executing pipeline steps...");
    } catch (err: unknown) {
      console.error("Pipeline run error:", err);
      setPipelineRunning(false);
      setPipelineStatus("Pipeline failed to start");
    }
  };

  const handleDispatchCohort = async (productId: string, channel: string, segmentId?: number) => {
    setDispatchingCohort(true);
    setCohortToast("Sending...");
    try {
      const res = await dispatchCohortCampaigns({
        product_id: productId,
        channel: channel,
        segment_id: segmentId,
        is_demo_only: isDemoTab,
      });
      if (res.dispatched_count > 0) {
        const firstResult = res.delivery_results?.[0];
        const isVoice = firstResult?.execution_channel === "ai_voice" || (res.generated_campaigns[0]?.execution_channel || res.generated_campaigns[0]?.channel) === "ai_voice";
        if (isVoice) {
          setCohortToast(`Call initiated for ${res.dispatched_count} demo customer${res.dispatched_count > 1 ? "s" : ""}`);
        } else {
          setCohortToast(`Sent to ${res.dispatched_count} demo customer${res.dispatched_count > 1 ? "s" : ""}`);
        }
      } else if (res.failed_count && res.failed_count > 0) {
        const firstErr = res.delivery_results?.find(d => d.error)?.error || "Provider delivery error";
        setCohortToast(`Delivery failed — ${firstErr}`);
      } else {
        setCohortToast(res.message);
      }
      const camps = await getCampaigns();
      setCampaigns(camps);
    } catch (e: unknown) {
      const errMsg = e instanceof Error ? e.message : "Provider error";
      setCohortToast(`Delivery failed — ${errMsg}`);
      const camps = await getCampaigns();
      setCampaigns(camps);
    } finally {
      setDispatchingCohort(false);
      setTimeout(() => setCohortToast(null), 6000);
    }
  };

  const handleApprove = async (campId: string, custId: string) => {
    setDecisions((prev) => ({ ...prev, [custId]: "approved" }));
    try {
      await approveCampaign(campId);

      const camps = await getCampaigns();
      setCampaigns(camps);
    } catch (e) {
      console.error(e);
    }
  };

  const handleReject = async (campId: string, custId: string) => {
    setDecisions((prev) => ({ ...prev, [custId]: "rejected" }));
    try {
      await rejectCampaign(campId);
      const camps = await getCampaigns();
      setCampaigns(camps);
    } catch (e) {
      console.error(e);
    }
  };

  const handleCheckDelivery = async (campId: string) => {
    try {
      const status = await getDeliveryStatus(campId);
      if (status) {
        alert(`Delivery Status: ${status.status}\nProvider: ${status.provider}\nMessage ID: ${status.message_id}\nSent At: ${new Date(status.sent_at).toLocaleString()}`);
      } else {
        alert(`No delivery record found for campaign ${campId}`);
      }
    } catch (e) {
      console.error(e);
      alert("Failed to fetch delivery status");
    }
  };

  const currentCustomerId = selectedCustomerId || contract?.customer_id || "";
  const selectedCustomerFromList = customerList.find((c) => c.customer_id === selectedCustomerId);
  const currentCustomer = (contract?.customer_profile || selectedCustomerFromList)
    ? ({ ...(selectedCustomerFromList || {}), ...(contract?.customer_profile || {}) } as CustomerProfile)
    : null;
  const currentRec = contract?.recommendations?.[0];
  const generatedCopy = contract?.generated_campaign;

  const pendingCount = campaigns.filter(
    (c) => c.status === "generated" && !decisions[c.customer_id]
  ).length;

  return (
    <div className="flex min-h-screen">
      {/* ── SIDEBAR ── */}
      <aside className="w-[240px] bg-[#025864] text-[#eaf3f3] p-5 flex flex-col justify-between sticky top-0 h-screen shrink-0">
        <div className="flex flex-col gap-6">
          <div className="flex items-center gap-3 px-1">
            <div className="w-[34px] h-[34px] rounded-[9px] bg-gradient-to-br from-[#00d47e] to-[#00b86c] grid place-items-center text-[#025864] font-black text-sm">
              FZ
            </div>
            <div>
              <div className="text-[15px] font-bold text-white tracking-tight">Finzo Console</div>
              <div className="text-[10px] text-[#9dc0c4] uppercase font-bold tracking-wider">Customer Intelligence</div>
            </div>
          </div>

          <nav className="flex flex-col gap-1">
            <div className="text-[10px] uppercase font-bold tracking-wider text-[#9dc0c4] px-2.5 my-1">Workspace</div>

            <button
              onClick={() => setActiveView("customer360")}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-[9px] text-[13.5px] font-medium transition-all text-left ${
                activeView === "customer360" ? "bg-white/15 text-white font-semibold shadow-sm" : "text-[#c9e0e0] hover:bg-white/5"
              }`}
            >
              <span className="w-4 h-4 text-[#00d47e]">⚡</span>
              Customer 360
            </button>

            <button
              onClick={() => setActiveView("datasets")}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-[9px] text-[13.5px] font-medium transition-all text-left ${
                activeView === "datasets" ? "bg-white/15 text-white font-semibold shadow-sm" : "text-[#c9e0e0] hover:bg-white/5"
              }`}
            >
              <span className="w-4 h-4">📊</span>
              Datasets & Pipeline
            </button>

            <button
              onClick={() => setActiveView("models")}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-[9px] text-[13.5px] font-medium transition-all text-left ${
                activeView === "models" ? "bg-white/15 text-white font-semibold shadow-sm" : "text-[#c9e0e0] hover:bg-white/5"
              }`}
            >
              <span className="w-4 h-4">🧠</span>
              Propensity Models
            </button>

            <button
              onClick={() => setActiveView("campaigns")}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-[9px] text-[13.5px] font-medium transition-all text-left ${
                activeView === "campaigns" ? "bg-white/15 text-white font-semibold shadow-sm" : "text-[#c9e0e0] hover:bg-white/5"
              }`}
            >
              <span className="w-4 h-4">✨</span>
              GenAI Campaigns
            </button>

            <button
              onClick={() => setActiveView("review")}
              className={`flex items-center justify-between px-3 py-2.5 rounded-[9px] text-[13.5px] font-medium transition-all text-left ${
                activeView === "review" ? "bg-white/15 text-white font-semibold shadow-sm" : "text-[#c9e0e0] hover:bg-white/5"
              }`}
            >
              <div className="flex items-center gap-3">
                <span className="w-4 h-4">📋</span>
                Review Queue
              </div>
              {pendingCount > 0 && (
                <span className="text-[10px] font-bold bg-[#00d47e] text-[#025864] rounded-full px-2 py-0.5">
                  {pendingCount}
                </span>
              )}
            </button>
          </nav>
        </div>

        <div className="pt-3 border-t border-white/10 text-[10.5px] text-[#9dc0c4] leading-relaxed">
          <b>Pipeline:</b> RFM → K-Means → XGBoost/CatBoost → SHAP → RAG → GenAI Dispatch
        </div>
      </aside>

      {/* ── MAIN CONTENT ── */}
      <main className="flex-1 p-6 max-w-[1400px]">
        {/* PIPELINE OVERLAY */}
        {pipelineRunning && (
          <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-6 animate-in fade-in">
            <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full text-center flex flex-col items-center border border-[#e1e6e7]">
              <div className="w-16 h-16 rounded-full bg-[#eef3f4] text-[#025864] grid place-items-center text-2xl font-bold mb-4 animate-spin">
                ⚙️
              </div>
              <h3 className="text-xl font-bold text-[#0c2b30] mb-2">Executing Finzo Pipeline</h3>
              <p className="text-sm text-[#4c6367] mb-6">{pipelineStatus || "Running ML models, Channel Engine, and GenAI synthesis..."}</p>
              <div className="w-full bg-[#eef3f4] h-2 rounded-full overflow-hidden">
                <div className="bg-[#00d47e] h-full animate-pulse w-3/4"></div>
              </div>
            </div>
          </div>
        )}

        {/* ════ VIEW: CUSTOMER 360 ════ */}
        {activeView === "customer360" && (
          <div className="fade-in flex flex-col gap-5">
            {/* Topbar */}
            <div className="flex items-end justify-between gap-4 flex-wrap">
              <div>
                <h1 className="text-[22px] font-bold text-[#0c2b30] m-0">Customer 360</h1>
                <p className="text-[13px] text-[#4c6367] m-0 mt-0.5">
                  Select a customer to inspect their predictive profile, SHAP drivers, and personalized GenAI marketing strategy.
                </p>
              </div>

              <div className="flex items-center gap-3">
                {/* Demo Tab Toggle */}
                <div className="flex bg-[#e1e6e7] p-1 rounded-xl">
                  <button
                    onClick={() => {
                      setIsDemoTab(true);
                      setSearchQuery("");
                    }}
                    className={`text-[12px] font-bold px-3 py-1.5 rounded-lg transition-all ${
                      isDemoTab ? "bg-white text-[#025864] shadow-sm" : "text-[#4c6367]"
                    }`}
                  >
                    Demo Set (8)
                  </button>
                  <button
                    onClick={() => {
                      setIsDemoTab(false);
                      setSearchQuery("");
                    }}
                    className={`text-[12px] font-bold px-3 py-1.5 rounded-lg transition-all ${
                      !isDemoTab ? "bg-white text-[#025864] shadow-sm" : "text-[#4c6367]"
                    }`}
                  >
                    Full Search
                  </button>
                </div>

                {/* Full Search Input */}
                {!isDemoTab && (
                  <input
                    type="text"
                    placeholder="Search Customer ID or City..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="bg-white border border-[#e1e6e7] rounded-xl px-3 py-1.5 text-xs text-[#0c2b30] focus:outline-none focus:ring-2 focus:ring-[#00d47e] shadow-sm"
                  />
                )}

                {/* Customer Selector Dropdown */}
                <select
                  value={selectedCustomerId || ""}
                  onChange={(e) => setSelectedCustomerId(e.target.value)}
                  disabled={loadingCustomers || customerList.length === 0}
                  className="bg-white border border-[#e1e6e7] rounded-xl px-4 py-2 text-[13.5px] font-semibold text-[#025864] shadow-sm focus:outline-none focus:ring-2 focus:ring-[#00d47e] cursor-pointer disabled:opacity-50"
                >
                  {customerList.length === 0 ? (
                    <option value="">
                      {loadingCustomers
                        ? isDemoTab
                          ? "Loading demo customers..."
                          : "Loading customers..."
                        : isDemoTab
                        ? "No demo customers found"
                        : "No customers found"}
                    </option>
                  ) : (
                    customerList.map((c) => (
                      <option key={c.customer_id} value={c.customer_id}>
                        {c.customer_id} — {c.occupation || "Customer"} ({c.city || "India"})
                      </option>
                    ))
                  )}
                </select>

                <button
                  onClick={() => handleRunPipeline(isDemoTab ? "LIVE_DEMO" : "DRY_RUN")}
                  className="bg-[#025864] hover:bg-[#0a4a54] text-white px-4 py-2 rounded-xl text-[13px] font-bold transition-all shadow-sm flex items-center gap-2"
                >
                  <span>⚡</span> Run Pipeline
                </button>
              </div>
            </div>

            {loadingContract || loadingCustomers ? (
              <div className="bg-white rounded-2xl p-12 text-center text-[#4c6367] border border-[#e1e6e7]">
                <div className="inline-block animate-spin text-2xl mb-2">⚙️</div>
                <div className="text-sm font-semibold">Loading Customer 360 from Database...</div>
              </div>
            ) : !currentCustomer ? (
              <div className="bg-white rounded-2xl p-12 text-center text-[#4c6367] border border-[#e1e6e7]">
                <div className="text-2xl mb-2">🔍</div>
                <div className="text-sm font-semibold">No customer profile found matching your query.</div>
              </div>
            ) : (
              <>
                {/* Profile Hero Card */}
                <div className="bg-[#025864] rounded-[20px] p-6 text-white flex items-center justify-between gap-6 flex-wrap relative overflow-hidden shadow-sm">
                  <div className="flex items-center gap-4 relative z-10">
                    <div className="w-[54px] h-[54px] rounded-2xl bg-gradient-to-br from-[#00d47e] to-[#00b86c] text-[#025864] font-black text-xl grid place-items-center shadow-inner">
                      {(currentCustomerId || "CZ").substring(0, 2)}
                    </div>
                    <div>
                      <div className="text-xl font-bold">{currentCustomerId}</div>
                      <div className="text-[12.5px] text-[#9dc0c4] mt-0.5 flex items-center gap-2">
                        <span>{currentCustomer.occupation || "Not available"}</span>
                        <span>•</span>
                        <span>{currentCustomer.city || "Not available"}</span>
                      </div>
                      <div className="inline-flex items-center gap-1.5 bg-[#00d47e]/15 border border-[#00d47e]/40 text-[#7fe8b8] text-[11.5px] font-bold px-3 py-1 rounded-full mt-2">
                        <span>✨</span> {contract?.customer_profile_segment?.profile_name || currentCustomer.segment || "Not available"}
                      </div>
                    </div>
                  </div>

                  <div className="flex gap-8 relative z-10 flex-wrap">
                    <div>
                      <div className="text-[10.5px] uppercase tracking-wider text-[#9dc0c4] font-bold">Account Balance</div>
                      <div className="text-[17px] font-bold mt-0.5">{INR(currentCustomer.account_balance)}</div>
                    </div>
                    <div>
                      <div className="text-[10.5px] uppercase tracking-wider text-[#9dc0c4] font-bold">Monthly Income</div>
                      <div className="text-[17px] font-bold mt-0.5">{INR(currentCustomer.monthly_income)}</div>
                    </div>
                    <div>
                      <div className="text-[10.5px] uppercase tracking-wider text-[#9dc0c4] font-bold">Credit Score</div>
                      <div className="text-[17px] font-bold mt-0.5">{currentCustomer.credit_score || "Not available"}</div>
                    </div>
                    <div>
                      <div className="text-[10.5px] uppercase tracking-wider text-[#9dc0c4] font-bold">Tenure</div>
                      <div className="text-[17px] font-bold mt-0.5">
                        {currentCustomer.tenure != null ? `${currentCustomer.tenure} months` : "Not available"}
                      </div>
                    </div>
                  </div>
                </div>

                {/* 2-Column Grid */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-start">
                  {/* Left Column: Client History */}
                  <div className="flex flex-col gap-4">
                    {/* Demographics */}
                    <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-5 shadow-sm">
                      <div className="text-[13.5px] font-bold text-[#0c2b30] mb-3">Demographics</div>
                      <div className="grid grid-cols-2 gap-3 text-[13px]">
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Age</span>
                          <span className="font-semibold">{currentCustomer.age != null ? currentCustomer.age : "Not available"}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Gender</span>
                          <span className="font-semibold">{currentCustomer.gender || "Not available"}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">City</span>
                          <span className="font-semibold">{currentCustomer.city || "Not available"}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Occupation</span>
                          <span className="font-semibold">{currentCustomer.occupation || "Not available"}</span>
                        </div>
                      </div>
                    </div>

                    {/* Financial Profile */}
                    <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-5 shadow-sm">
                      <div className="text-[13.5px] font-bold text-[#0c2b30] mb-3">Financial Profile</div>
                      <div className="grid grid-cols-2 gap-3 text-[13px]">
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Monthly Income</span>
                          <span className="font-semibold">{INR(currentCustomer.monthly_income)}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Account Balance</span>
                          <span className="font-semibold">{INR(currentCustomer.account_balance)}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Monthly Expenses</span>
                          <span className="font-semibold">{INR(currentCustomer.monthly_expenses)}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Savings Amount</span>
                          <span className="font-semibold">{INR(currentCustomer.savings_amount)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Banking Behaviour */}
                    <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-5 shadow-sm">
                      <div className="text-[13.5px] font-bold text-[#0c2b30] mb-3">Banking Behaviour</div>
                      <div className="grid grid-cols-2 gap-3 text-[13px] mb-3">
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Monthly Transactions</span>
                          <span className="font-semibold">{currentCustomer.monthly_transactions != null ? currentCustomer.monthly_transactions : "Not available"}</span>
                        </div>
                        <div>
                          <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Avg. Spend</span>
                          <span className="font-semibold">{INR(currentCustomer.avg_transaction_amount)}</span>
                        </div>
                      </div>
                      <div className="mt-2">
                        <span className="text-[10.5px] uppercase font-bold text-[#66797c] block">Transaction Channel Mix</span>
                        <div className="flex h-2.5 rounded-full overflow-hidden mt-1.5">
                          <div style={{ width: `${currentCustomer.upi_transactions || 0}%` }} className="bg-[#025864]" title="UPI"></div>
                          <div style={{ width: `${currentCustomer.online_transactions || 0}%` }} className="bg-[#00d47e]" title="Online"></div>
                          <div style={{ width: `${currentCustomer.cash_transactions || 0}%` }} className="bg-[#9dc0c4]" title="Cash"></div>
                        </div>
                        <div className="flex gap-4 text-[11px] text-[#4c6367] mt-2 font-medium">
                          <span>UPI: {currentCustomer.upi_transactions != null ? `${currentCustomer.upi_transactions}%` : "Not available"}</span>
                          <span>Online: {currentCustomer.online_transactions != null ? `${currentCustomer.online_transactions}%` : "Not available"}</span>
                          <span>Cash: {currentCustomer.cash_transactions != null ? `${currentCustomer.cash_transactions}%` : "Not available"}</span>
                        </div>
                      </div>
                    </div>

                    {/* Existing Products */}
                    <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-5 shadow-sm">
                      <div className="text-[13.5px] font-bold text-[#0c2b30] mb-3">Existing Product Portfolio</div>
                      <div className="grid grid-cols-2 gap-2">
                        {[
                          ["Savings Account", currentCustomer.has_savings_account],
                          ["Credit Card", currentCustomer.has_credit_card],
                          ["Personal Loan", currentCustomer.has_personal_loan],
                          ["Home Loan", currentCustomer.has_home_loan],
                          ["Fixed Deposit", currentCustomer.has_fd],
                          ["Insurance", currentCustomer.has_insurance],
                          ["Investment", currentCustomer.has_investment],
                        ].map(([name, held]) => (
                          <div
                            key={name as string}
                            className={`flex items-center gap-2 p-2 rounded-lg border text-[12.5px] font-semibold ${
                              held ? "bg-[#d6f8e8] border-[#b7ecd3] text-[#046b45]" : "bg-[#f8f9fa] border-[#e1e6e7] text-[#66797c]"
                            }`}
                          >
                            <span>{held ? "✓" : "✕"}</span>
                            <span>{name as string}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Right Column: AI Engine */}
                  <div className="flex flex-col gap-4">
                    {/* Pipeline Stepper Trail */}
                    <div className="flex items-center justify-between bg-[#025864] rounded-[11px] px-4 py-3 text-white text-[11px] font-semibold">
                      <span className="flex items-center gap-1.5 text-[#9dc0c4]"><span>●</span> ML Scoring</span>
                      <span className="text-white/30">→</span>
                      <span className="flex items-center gap-1.5 text-[#9dc0c4]"><span>●</span> Product Catalog</span>
                      <span className="text-white/30">→</span>
                      <span className="flex items-center gap-1.5 text-[#9dc0c4]"><span>●</span> Channel Engine</span>
                      <span className="text-white/30">→</span>
                      <span className="flex items-center gap-1.5 text-[#00d47e]"><span>●</span> GenAI Copy</span>
                    </div>

                    {/* Recommended Product Card */}
                    {currentRec ? (
                      <div className="bg-white rounded-[14px] border border-[#dbe8ea] p-5 shadow-sm">
                        <div className="flex justify-between items-start mb-4">
                          <div>
                            <div className="text-[11px] uppercase font-bold text-[#66797c]">Top AI Recommendation</div>
                            <h2 className="text-lg font-bold text-[#0c2b30] mt-0.5">{currentRec.product_name || currentRec.product_id}</h2>
                            <div className="text-[12px] text-[#4c6367]">{currentRec.category || "Banking Product"}</div>
                          </div>
                          <div className="text-right">
                            <div className="text-2xl font-black text-[#025864]">
                              {currentRec.propensity_score != null ? `${Math.round(currentRec.propensity_score * 100)}%` : "Not available"}
                            </div>
                            <div className="text-[10px] uppercase tracking-wider text-[#66797c] font-bold">Match Score</div>
                          </div>
                        </div>

                        <div className="inline-flex items-center gap-1.5 bg-[#d6f8e8] text-[#046b45] px-3 py-1 rounded-full text-[11.5px] font-bold mb-4">
                          ✓ {currentRec.eligible ? "Eligible & Pre-Qualified" : "Standard Review Required"}
                        </div>

                        {/* SHAP Reasons */}
                        {currentRec.reasons && currentRec.reasons.length > 0 && (
                          <div className="bg-[#eef3f4] border-l-4 border-[#00d47e] p-4 rounded-xl mb-4">
                            <div className="text-[11px] uppercase font-bold text-[#00b86c] flex items-center gap-1.5 mb-1.5">
                              <span>✨</span> Primary Decision Drivers (SHAP)
                            </div>
                            <ul className="m-0 pl-4 text-[12.5px] text-[#0c2b30] space-y-1">
                              {currentRec.reasons.map((r, i) => (
                                <li key={i}>{r}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {/* Channel & Strategy */}
                        <div className="border-t border-[#e1e6e7] pt-4">
                          <div className="flex items-center justify-between text-[12.5px] mb-2">
                            <span className="font-bold text-[#0c2b30]">Optimal Channel:</span>
                            <span className="bg-[#025864] text-white px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase">
                              {(currentRec.recommended_channel || "Email").toLowerCase() === "sms" ? "AI Voice" : currentRec.recommended_channel || "Email"}
                            </span>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-8 text-center text-[#66797c]">
                        No ML product recommendation generated yet for this customer. Click &quot;Run Pipeline&quot; to generate.
                      </div>
                    )}

                    {/* Generated GenAI Message Preview */}
                    {generatedCopy ? (
                      <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-5 shadow-sm">
                        <div className="text-[13.5px] font-bold text-[#0c2b30] mb-3 flex items-center justify-between">
                          <span className="flex items-center gap-2">
                            <span>✨</span>
                            <span>Generated Campaign Payload</span>
                          </span>
                          <span className="text-[11px] font-bold bg-[#eef3f4] text-[#025864] px-2.5 py-0.5 rounded-md uppercase tracking-wider">
                            {(generatedCopy.execution_channel || generatedCopy.channel || "Email") === "ai_voice" ? "AI Voice" : generatedCopy.execution_channel || generatedCopy.channel || "Email"}
                          </span>
                        </div>

                        {generatedCopy.fallback_applied && (
                          <div className="bg-[#fbeed9] border border-[#f6d7a7] text-[#b4791f] text-xs font-bold p-2 rounded-lg mb-3">
                            Fallback applied from {generatedCopy.original_channel}: {generatedCopy.fallback_reason}
                          </div>
                        )}

                        {/* Interactive Product Image Preview for Email Channel */}
                        {(generatedCopy.execution_channel || generatedCopy.channel || "Email").toLowerCase() !== "ai_voice" && (
                          <div className="mb-3.5 rounded-xl overflow-hidden border border-[#dbe8ea] bg-[#0c2b30] shadow-sm transition-all hover:border-[#00d47e]">
                            <a
                              href={generatedCopy.landing_page_url || "https://finzo.bank/products"}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="block relative group"
                              title="Click to visit official product landing page"
                            >
                              {/* eslint-disable-next-line @next/next/no-img-element */}
                              <img
                                src={
                                  generatedCopy.image_url ||
                                  `http://localhost:8000/static/product_assets/${
                                    currentRec?.product_id
                                      ? (currentRec.product_id.startsWith("P")
                                          ? currentRec.product_id
                                          : (INTERNAL_TO_CATALOG_ID[currentRec.product_id] || "P001"))
                                      : "P001"
                                  }.png`
                                }
                                onError={(e) => {
                                  const target = e.currentTarget;
                                  const rawId = currentRec?.product_id || "P001";
                                  const pid = rawId.startsWith("P") ? rawId : (INTERNAL_TO_CATALOG_ID[rawId] || "P001");
                                  target.src = `http://localhost:8000/static/product_assets/${pid}.png`;
                                }}
                                alt={currentRec?.product_name || "Product Image"}
                                className="w-full h-44 object-cover object-center group-hover:scale-[1.02] transition-transform duration-300"
                              />
                              <div className="absolute top-2.5 right-2.5 bg-black/60 backdrop-blur-md text-white text-[10px] font-bold px-2.5 py-1 rounded-full flex items-center gap-1.5 border border-white/20">
                                <span>🔗</span> Click to Visit Product Page
                              </div>
                            </a>
                          </div>
                        )}

                        {/* Subject / Headline */}
                        {(generatedCopy.headline || generatedCopy.subject) && (
                          <div className="bg-[#f3f7f8] border border-[#e1e9eb] rounded-xl p-3 mb-3.5">
                            <div className="text-[10px] uppercase font-bold text-[#627d82] tracking-wider mb-1">
                              {(generatedCopy.execution_channel || generatedCopy.channel) === "ai_voice" ? "Call Objective" : "Subject / Headline"}
                            </div>
                            <div className="text-[13.5px] font-bold text-[#0c2b30]">
                              {generatedCopy.headline || generatedCopy.subject}
                            </div>
                          </div>
                        )}

                        {/* Structured Sections for Email or Compiled Fallback */}
                        {generatedCopy.opening || (generatedCopy.key_benefits && generatedCopy.key_benefits.length > 0) ? (
                          <div className="bg-[#fbfcfc] p-4 rounded-xl border border-[#e5ebeb] mb-4 space-y-3.5">
                            {generatedCopy.opening && (
                              <div>
                                <div className="text-[10px] uppercase font-bold text-[#71888d] tracking-wider mb-1">Opening</div>
                                <div className="text-[12.5px] text-[#1e393e] font-medium leading-relaxed">
                                  {generatedCopy.opening}
                                </div>
                              </div>
                            )}

                            {generatedCopy.key_benefits && generatedCopy.key_benefits.length > 0 && (
                              <div>
                                <div className="text-[10px] uppercase font-bold text-[#71888d] tracking-wider mb-1.5">Key Benefits</div>
                                <ul className="space-y-1.5">
                                  {generatedCopy.key_benefits.map((benefit: string, bIdx: number) => (
                                    <li key={bIdx} className="text-[12.5px] text-[#2c484e] flex items-start gap-2">
                                      <span className="text-[#00b86c] font-bold text-sm leading-none mt-0.5">•</span>
                                      <span>{benefit.replace(/^[•\-\*]\s*/, '')}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {generatedCopy.value_statement && (
                              <div>
                                <div className="text-[10px] uppercase font-bold text-[#71888d] tracking-wider mb-1">Why It Matters</div>
                                <div className="text-[12.5px] text-[#425d62] leading-relaxed">
                                  {generatedCopy.value_statement}
                                </div>
                              </div>
                            )}
                          </div>
                        ) : (
                          <div className="text-[12.5px] text-[#2c484e] leading-relaxed whitespace-pre-wrap bg-[#fbfcfc] p-4 rounded-xl border border-[#e5ebeb] mb-4">
                            {generatedCopy.message_body || generatedCopy.message}
                          </div>
                        )}

                        <div className="flex flex-col gap-2">
                          {currentRec && (
                            <button 
                              onClick={() => handleDispatchCohort(
                                currentRec.product_id,
                                currentRec.recommended_channel || "email",
                                contract?.customer_profile_segment?.cluster_id
                              )}
                              disabled={dispatchingCohort}
                              className="w-full bg-[#025864] hover:bg-[#0a4a54] text-white font-bold py-2.5 rounded-xl text-[12.5px] transition-all shadow-sm flex items-center justify-center gap-2"
                            >
                              <span>🚀</span> 
                              {dispatchingCohort 
                                ? "Sending..." 
                                : `Send Now to Cohort (${contract?.customer_profile_segment?.profile_name || "Segment"} • ${currentRec.product_name || currentRec.product_id} • ${(currentRec.recommended_channel || "email").toLowerCase() === "sms" || (currentRec.recommended_channel || "email").toLowerCase() === "ai_voice" ? "ai voice" : "email"})`}
                            </button>
                          )}

                          <button className="w-full bg-[#00d47e] hover:bg-[#00b86c] text-[#025864] font-bold py-2.5 rounded-xl text-[12.5px] transition-all shadow-sm">
                            {generatedCopy.call_to_action || generatedCopy.cta || "Apply Now"} →
                          </button>
                        </div>

                        {cohortToast && (
                          <div className="mt-3 p-3 rounded-xl bg-[#d6f8e8] border border-[#b7ecd3] text-[#046b45] text-xs font-bold flex items-center gap-2 animate-in fade-in">
                            <span>✓</span> {cohortToast}
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="bg-white rounded-[14px] border border-[#e1e6e7] p-8 text-center text-[#66797c]">
                        No GenAI campaign copy generated yet. Click &quot;Run Pipeline&quot; to generate.
                      </div>
                    )}
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {/* ════ VIEW: DATASETS & PIPELINE ════ */}
        {activeView === "datasets" && (
          <div className="fade-in flex flex-col gap-5">
            <div>
              <h1 className="text-[22px] font-bold text-[#0c2b30] m-0">Datasets & Feature Engineering</h1>
              <p className="text-[13px] text-[#4c6367] m-0 mt-0.5">
                Core banking records schema with 7 sections and 34 verified features feeding the multi-product propensity models.
              </p>
            </div>

            {/* Stat Cards from Database */}
            <div className="grid grid-cols-4 gap-4">
              <div className="bg-white p-4 rounded-xl border border-[#e1e6e7] shadow-sm">
                <div className="text-[10.5px] uppercase font-bold text-[#66797c]">Total Customers</div>
                <div className="text-2xl font-bold text-[#0c2b30] mt-1">
                  {dashboardSummary ? dashboardSummary.total_customers.toLocaleString() : "..."}
                </div>
              </div>
              <div className="bg-white p-4 rounded-xl border border-[#e1e6e7] shadow-sm">
                <div className="text-[10.5px] uppercase font-bold text-[#66797c]">Total Products</div>
                <div className="text-2xl font-bold text-[#0c2b30] mt-1">
                  {dashboardSummary ? dashboardSummary.total_products : "..."}
                </div>
              </div>
              <div className="bg-white p-4 rounded-xl border border-[#e1e6e7] shadow-sm">
                <div className="text-[10.5px] uppercase font-bold text-[#66797c]">Stored Recommendations</div>
                <div className="text-2xl font-bold text-[#0c2b30] mt-1">
                  {dashboardSummary ? dashboardSummary.total_recommendations.toLocaleString() : "..."}
                </div>
              </div>
              <div className="bg-white p-4 rounded-xl border border-[#e1e6e7] shadow-sm">
                <div className="text-[10.5px] uppercase font-bold text-[#66797c]">Campaign History</div>
                <div className="text-2xl font-bold text-[#0c2b30] mt-1">
                  {dashboardSummary ? dashboardSummary.total_campaigns.toLocaleString() : "..."}
                </div>
              </div>
            </div>

            {/* Registered Datasets List */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {datasets.map((ds) => (
                <div key={ds.dataset_id} className="bg-white p-5 rounded-2xl border border-[#e1e6e7] shadow-sm flex flex-col justify-between">
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-bold text-[#0c2b30] text-base">{ds.name}</span>
                      <span className="text-[11px] font-bold uppercase px-2.5 py-0.5 rounded-md bg-[#eef3f4] text-[#025864]">
                        {ds.execution_mode}
                      </span>
                    </div>
                    <p className="text-xs text-[#4c6367] leading-relaxed mb-4">{ds.description}</p>
                  </div>
                  <div className="flex items-center justify-between text-xs text-[#66797c] pt-3 border-t border-[#e1e6e7]">
                    <span>Rows: <b>{ds.rows.toLocaleString()}</b></span>
                    <span>Columns: <b>{ds.columns}</b></span>
                    <span>Updated: <b>{ds.last_updated}</b></span>
                  </div>
                </div>
              ))}
            </div>

            {/* Pipeline Execution Banner */}
            <div className="bg-gradient-to-r from-[#025864] to-[#0a4a54] text-white p-6 rounded-2xl flex items-center justify-between gap-6 shadow-sm">
              <div>
                <h3 className="text-lg font-bold">End-to-End Pipeline Automation</h3>
                <p className="text-sm text-[#9dc0c4] mt-1 max-w-xl">
                  Trigger the complete feature engineering, K-Means clustering, XGBoost/CatBoost propensity scoring, and GenAI synthesis cycle.
                </p>
              </div>
              <div className="flex items-center gap-3">
                <button
                  onClick={() => handleRunPipeline("LIVE_DEMO")}
                  className="bg-[#00d47e] hover:bg-[#00b86c] text-[#025864] px-5 py-2.5 rounded-xl font-bold text-sm transition-all shadow"
                >
                  Run Demo Pipeline (Live Dispatch)
                </button>
                <button
                  onClick={() => handleRunPipeline("DRY_RUN")}
                  className="bg-white/15 hover:bg-white/25 text-white px-5 py-2.5 rounded-xl font-bold text-sm transition-all border border-white/20"
                >
                  Run Full Database (Dry Run)
                </button>
              </div>
            </div>

            {/* Customer Table from Database */}
            <div className="bg-white rounded-2xl border border-[#e1e6e7] p-5 shadow-sm overflow-x-auto">
              <div className="text-sm font-bold text-[#0c2b30] mb-4">Live Customer Records from Database</div>
              <table className="w-full text-left text-[12.5px]">
                <thead>
                  <tr className="border-b border-[#e1e6e7] text-[10.5px] uppercase text-[#66797c]">
                    <th className="pb-3">Customer ID</th>
                    <th className="pb-3">Age</th>
                    <th className="pb-3">City</th>
                    <th className="pb-3">Occupation</th>
                    <th className="pb-3">Monthly Income</th>
                    <th className="pb-3">Balance</th>
                    <th className="pb-3">Credit Score</th>
                    <th className="pb-3">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#e1e6e7]">
                  {customerList.slice(0, 10).map((c) => (
                    <tr key={c.customer_id} className="hover:bg-[#eef3f4] transition-colors">
                      <td className="py-3 font-bold text-[#025864]">{c.customer_id}</td>
                      <td className="py-3">{c.age != null ? c.age : "Not available"}</td>
                      <td className="py-3">{c.city || "Not available"}</td>
                      <td className="py-3">{c.occupation || "Not available"}</td>
                      <td className="py-3 font-semibold">{INR(c.monthly_income)}</td>
                      <td className="py-3 font-semibold">{INR(c.account_balance)}</td>
                      <td className="py-3">{c.credit_score != null ? c.credit_score : "Not available"}</td>
                      <td className="py-3">
                        <button
                          onClick={() => {
                            setSelectedCustomerId(c.customer_id);
                            setActiveView("customer360");
                          }}
                          className="text-[#025864] hover:underline font-bold text-[11.5px]"
                        >
                          View 360 →
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ════ VIEW: PROPENSITY MODELS ════ */}
        {activeView === "models" && (
          <div className="fade-in flex flex-col gap-5">
            <div>
              <h1 className="text-[22px] font-bold text-[#0c2b30] m-0">Propensity Models & Segmentation</h1>
              <p className="text-[13px] text-[#4c6367] m-0 mt-0.5">
                Real ML evaluation metrics and optimal model benchmarks across the product catalog.
              </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* Stepper */}
              <div className="bg-white rounded-2xl border border-[#e1e6e7] p-5 shadow-sm">
                <div className="text-[14px] font-bold text-[#0c2b30] mb-4">Modelling Pipeline Architecture</div>
                <div className="space-y-4 text-[13px]">
                  {[
                    ["1. Customer Data Ingestion", "Raw demographic, financial, and transactional records from database."],
                    ["2. Preprocessing & Feature Engineering", "Derivation of Extended RFM, debt-to-income, and transaction mix."],
                    ["3. K-Means Behavioural Clustering", "Unsupervised clustering grouping customers into behavioural segments."],
                    ["4. Model Training & Comparison", "XGBoost, LightGBM, and Random Forest trained per product."],
                    ["5. Threshold Calibration & SHAP", "Optimal decision threshold tuning and SHAP TreeExplainer feature importance."],
                    ["6. GenAI RAG Personalization", "Retrieval-augmented generation synthesis creating customized messaging."],
                  ].map(([title, desc], idx) => (
                    <div key={idx} className="flex gap-3 items-start">
                      <div className="w-6 h-6 rounded-full bg-[#00d47e] text-[#025864] font-bold text-xs grid place-items-center shrink-0 mt-0.5">
                        {idx + 1}
                      </div>
                      <div>
                        <div className="font-bold text-[#0c2b30]">{title}</div>
                        <div className="text-[12px] text-[#66797c]">{desc}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Real Model Comparison Table */}
              <div className="bg-white rounded-2xl border border-[#e1e6e7] p-5 shadow-sm overflow-x-auto">
                <div className="text-[14px] font-bold text-[#0c2b30] mb-4">Verified ML Evaluation Benchmarks (best_model_per_product.csv)</div>
                <table className="w-full text-left text-[12.5px]">
                  <thead>
                    <tr className="border-b border-[#e1e6e7] text-[10.5px] uppercase text-[#66797c]">
                      <th className="pb-3">Product</th>
                      <th className="pb-3">Selected Model</th>
                      <th className="pb-3">ROC-AUC</th>
                      <th className="pb-3">F1 Score</th>
                      <th className="pb-3">Precision</th>
                      <th className="pb-3">Recall</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#e1e6e7]">
                    {modelBenchmarks.map((m) => (
                      <tr key={m.product_id} className="hover:bg-[#eef3f4] transition-colors">
                        <td className="py-2.5 font-bold text-[#025864]">{m.product_name}</td>
                        <td className="py-2.5 font-semibold text-[#046b45]">{m.best_model} ★</td>
                        <td className="py-2.5">{m.validation_roc_auc.toFixed(3)}</td>
                        <td className="py-2.5">{m.validation_f1.toFixed(3)}</td>
                        <td className="py-2.5">{m.validation_precision.toFixed(3)}</td>
                        <td className="py-2.5">{m.validation_recall.toFixed(3)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* ════ VIEW: GENAI CAMPAIGNS ════ */}
        {activeView === "campaigns" && (
          <div className="fade-in flex flex-col gap-5">
            <div>
              <h1 className="text-[22px] font-bold text-[#0c2b30] m-0">GenAI Campaigns & Dispatch</h1>
              <p className="text-[13px] text-[#4c6367] m-0 mt-0.5">
                Every generated campaign copy, targeted product, and dispatch verification log from the database.
              </p>
            </div>

            <div className="bg-white rounded-2xl border border-[#e1e6e7] p-5 shadow-sm overflow-x-auto">
              <table className="w-full text-left text-[12.5px]">
                <thead>
                  <tr className="border-b border-[#e1e6e7] text-[10.5px] uppercase text-[#66797c]">
                    <th className="pb-3">Campaign ID</th>
                    <th className="pb-3">Customer ID</th>
                    <th className="pb-3">Product</th>
                    <th className="pb-3">Channel</th>
                    <th className="pb-3">Status</th>
                    <th className="pb-3">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#e1e6e7]">
                  {campaigns.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="py-8 text-center text-[#66797c]">
                        No active campaigns yet in the database. Click &quot;Run Pipeline&quot; to generate campaigns.
                      </td>
                    </tr>
                  ) : (
                    campaigns.slice(0, 30).map((camp) => (
                      <tr key={camp.campaign_id} className="hover:bg-[#eef3f4] transition-colors">
                        <td className="py-3 font-bold">{camp.campaign_id}</td>
                        <td className="py-3 font-bold text-[#025864]">{camp.customer_id}</td>
                        <td className="py-3 font-semibold">{camp.product_name || camp.product}</td>
                        <td className="py-3">
                          <span className="bg-[#eef3f4] text-[#025864] px-2.5 py-0.5 rounded-full font-bold text-[11px] uppercase">
                            {camp.execution_channel || camp.channel}
                          </span>
                          {camp.fallback_applied && (
                            <div className="text-[10px] text-[#b4791f] font-bold mt-1 leading-tight">
                              (Fallback from {camp.original_channel})
                            </div>
                          )}
                        </td>
                        <td className="py-3">
                          <span
                            className={`px-2.5 py-0.5 rounded-full font-bold text-[11px] ${
                              camp.status === "sent"
                                ? "bg-[#d6f8e8] text-[#046b45]"
                                : camp.status === "dry_run"
                                ? "bg-[#fbeed9] text-[#b4791f]"
                                : "bg-[#eef3f4] text-[#025864]"
                            }`}
                          >
                            {camp.status}
                          </span>
                        </td>
                        <td className="py-3 flex gap-3 items-center">
                          <button
                            onClick={() => {
                              setSelectedCustomerId(camp.customer_id);
                              setActiveView("customer360");
                            }}
                            className="text-[#025864] hover:underline font-bold text-[11.5px]"
                          >
                            Inspect 360 →
                          </button>
                          {(camp.status === "sent" || camp.status === "dry_run") && (
                            <button
                              onClick={() => handleCheckDelivery(camp.campaign_id)}
                              className="text-[#025864] hover:underline font-bold text-[11.5px]"
                            >
                              Check Delivery
                            </button>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ════ VIEW: REVIEW QUEUE ════ */}
        {activeView === "review" && (
          <div className="fade-in flex flex-col gap-5">
            <div>
              <h1 className="text-[22px] font-bold text-[#0c2b30] m-0">Campaign Review Queue</h1>
              <p className="text-[13px] text-[#4c6367] m-0 mt-0.5">
                Human-in-the-loop sign-off on generated campaigns prior to automated dispatch.
              </p>
            </div>

            <div className="bg-white rounded-2xl border border-[#e1e6e7] p-5 shadow-sm flex flex-col gap-4">
              {campaigns.filter((c) => c.status === "generated" || decisions[c.customer_id]).length === 0 ? (
                <div className="py-8 text-center text-[#66797c]">
                  No pending campaigns awaiting review.
                </div>
              ) : (
                campaigns
                  .filter((c) => c.status === "generated" || decisions[c.customer_id])
                  .slice(0, 10)
                  .map((camp) => {
                    const decision = decisions[camp.customer_id];
                    return (
                      <div
                        key={camp.campaign_id}
                        className="flex items-center justify-between gap-4 p-4 rounded-xl border border-[#e1e6e7] hover:border-[#00d47e] transition-colors flex-wrap"
                      >
                        <div className="flex items-center gap-4">
                          <div className="w-10 h-10 rounded-full bg-[#025864] text-[#00d47e] font-bold text-sm grid place-items-center">
                            {camp.customer_id.substring(0, 2)}
                          </div>
                          <div>
                            <div className="font-bold text-[#0c2b30]">{camp.customer_id}</div>
                            <div className="text-[12px] text-[#66797c]">
                              {camp.product_name || camp.product} • via {camp.execution_channel === "ai_voice" ? "AI Voice" : camp.execution_channel || camp.channel}
                              {camp.fallback_applied && (
                                <span className="text-xs text-[#b4791f] ml-2 block">
                                  (Fallback from {camp.original_channel === "sms" ? "SMS" : camp.original_channel})
                                </span>
                              )}
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center gap-3">
                          {decision === "approved" && (
                            <span className="bg-[#d6f8e8] text-[#046b45] px-3 py-1 rounded-lg text-xs font-bold">
                              ✓ Approved
                            </span>
                          )}
                          {decision === "rejected" && (
                            <span className="bg-[#f6e6e6] text-[#a13d3d] px-3 py-1 rounded-lg text-xs font-bold">
                              ✕ Rejected
                            </span>
                          )}
                          {!decision && (
                            <>
                              <button
                                onClick={() => handleApprove(camp.campaign_id, camp.customer_id)}
                                className="bg-[#d6f8e8] hover:bg-[#b7ecd3] text-[#046b45] px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all"
                              >
                                ✓ Approve
                              </button>
                              <button
                                onClick={() => handleReject(camp.campaign_id, camp.customer_id)}
                                className="bg-[#f6e6e6] hover:bg-[#e6bcbc] text-[#a13d3d] px-3.5 py-1.5 rounded-lg text-xs font-bold transition-all"
                              >
                                ✕ Reject
                              </button>
                            </>
                          )}
                          <button
                            onClick={() => {
                              setSelectedCustomerId(camp.customer_id);
                              setActiveView("customer360");
                            }}
                            className="bg-[#f8f9fa] border border-[#e1e6e7] text-[#0c2b30] px-3.5 py-1.5 rounded-lg text-xs font-bold hover:bg-[#eef3f4] transition-all"
                          >
                            View Profile
                          </button>
                        </div>
                      </div>
                    );
                  })
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
