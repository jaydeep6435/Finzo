import axios from "axios";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 30000,
});

export interface CustomerProfile {
  customer_id: string;
  age: number;
  gender: string;
  city: string;
  occupation: string;
  marital_status: string;
  dependents: number;
  monthly_income: number;
  account_balance: number;
  monthly_expenses: number;
  savings_amount: number;
  credit_score: number;
  monthly_transactions: number;
  avg_transaction_amount: number;
  upi_transactions: number;
  online_transactions: number;
  cash_transactions: number;
  digital_engagement?: number;
  digital_usage_score?: number;
  has_savings_account: boolean;
  has_credit_card: boolean;
  has_personal_loan: boolean;
  has_home_loan: boolean;
  has_fd: boolean;
  has_insurance: boolean;
  has_investment: boolean;
  tenure?: number;
  customer_tenure?: string;
  branch_visits?: number;
  mobile_banking_usage?: string;
  internet_banking_usage?: string;
  previous_campaigns?: number;
  campaign_responses?: number;
  last_campaign_response?: string;
  preferred_channel?: string;
  rfm_score?: number;
  segment?: string;
}

export interface RecommendationItem {
  product_id: string;
  product_name?: string;
  category?: string;
  model_used: string;
  propensity_score: number;
  threshold: number;
  passed_threshold: boolean;
  eligible: boolean;
  age_segment_available: boolean;
  reasons: string[];
  rank: number;
  recommended_channel?: string;
  marketing_angle?: string;
  key_message?: string;
  offer?: string;
  cta?: string;
}

export interface IntegrationContract {
  customer_id: string;
  customer_profile: CustomerProfile;
  customer_profile_segment: {
    cluster_id: number;
    profile_name: string;
    description?: string;
  };
  recommendations: RecommendationItem[];
    generated_campaign?: {
      channel: string;
      original_channel?: string;
      execution_channel?: string;
      fallback_applied?: boolean;
      fallback_reason?: string;
      subject?: string;
      headline?: string;
      opening?: string;
      key_benefits?: string[];
      value_statement?: string;
      message?: string;
      message_body?: string;
      cta?: string;
      call_to_action?: string;
      cta_text?: string;
      image_url?: string;
      landing_page_url?: string;
      status?: string;
      approval_status?: string;
    };
  execution_safety?: {
    is_demo: boolean;
    allowed_to_dispatch: boolean;
  };
}

export interface Campaign {
  campaign_id: string;
  customer_id: string;
  product: string;
  product_name?: string;
  channel: string;
  original_channel?: string;
  execution_channel?: string;
  fallback_applied?: boolean;
  fallback_reason?: string;
  tone: string;
  subject?: string;
  message: string;
  image_url?: string;
  landing_page_url?: string;
  cta_text?: string;
  status: string;
  created_at: string;
}

export interface DeliveryResponse {
  campaign_id: string;
  status: string;
  provider: string;
  message_id: string;
  sent_at: string;
}

export interface PipelineStatusResponse {
  job_id: string;
  status: string;
  progress?: number;
  mode: string;
  message?: string;
  total_customers?: number;
  processed_customers?: number;
  success_count?: number;
  failure_count?: number;
}

export const APPROVED_DEMO_CUSTOMERS: CustomerProfile[] = [
  { customer_id: "C18859", age: 32, gender: "Male", city: "Delhi", occupation: "Salaried - Private", marital_status: "Single", dependents: 0, monthly_income: 96238, account_balance: 248633, monthly_expenses: 59667, savings_amount: 36570, credit_score: 771, monthly_transactions: 34, avg_transaction_amount: 3200, upi_transactions: 22, online_transactions: 10, cash_transactions: 2, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C25828", age: 40, gender: "Female", city: "Indore", occupation: "Salaried - Private", marital_status: "Married", dependents: 1, monthly_income: 105997, account_balance: 280362, monthly_expenses: 65718, savings_amount: 40279, credit_score: 830, monthly_transactions: 40, avg_transaction_amount: 3500, upi_transactions: 25, online_transactions: 12, cash_transactions: 3, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C12344", age: 45, gender: "Male", city: "Ahmedabad", occupation: "Business Owner", marital_status: "Married", dependents: 2, monthly_income: 223489, account_balance: 484878, monthly_expenses: 138563, savings_amount: 84925, credit_score: 781, monthly_transactions: 58, avg_transaction_amount: 4800, upi_transactions: 35, online_transactions: 18, cash_transactions: 5, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C18659", age: 29, gender: "Female", city: "Chennai", occupation: "Salaried - Private", marital_status: "Single", dependents: 0, monthly_income: 103818, account_balance: 270887, monthly_expenses: 64367, savings_amount: 39451, credit_score: 802, monthly_transactions: 36, avg_transaction_amount: 3300, upi_transactions: 24, online_transactions: 10, cash_transactions: 2, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C1109", age: 40, gender: "Male", city: "Pune", occupation: "Salaried - Private", marital_status: "Married", dependents: 1, monthly_income: 110071, account_balance: 278549, monthly_expenses: 68244, savings_amount: 41827, credit_score: 821, monthly_transactions: 42, avg_transaction_amount: 3600, upi_transactions: 28, online_transactions: 11, cash_transactions: 3, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C13639", age: 29, gender: "Male", city: "Jaipur", occupation: "Business Owner", marital_status: "Single", dependents: 0, monthly_income: 149677, account_balance: 271658, monthly_expenses: 92800, savings_amount: 56877, credit_score: 788, monthly_transactions: 48, avg_transaction_amount: 4100, upi_transactions: 30, online_transactions: 15, cash_transactions: 3, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C12211", age: 43, gender: "Male", city: "Pune", occupation: "Salaried - Private", marital_status: "Married", dependents: 2, monthly_income: 182651, account_balance: 498491, monthly_expenses: 113243, savings_amount: 69408, credit_score: 828, monthly_transactions: 52, avg_transaction_amount: 4400, upi_transactions: 32, online_transactions: 16, cash_transactions: 4, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
  { customer_id: "C10872", age: 39, gender: "Female", city: "Lucknow", occupation: "Salaried - Government", marital_status: "Married", dependents: 1, monthly_income: 71129, account_balance: 180029, monthly_expenses: 44100, savings_amount: 27029, credit_score: 779, monthly_transactions: 28, avg_transaction_amount: 2800, upi_transactions: 18, online_transactions: 8, cash_transactions: 2, has_savings_account: true, has_credit_card: false, has_personal_loan: false, has_home_loan: false, has_fd: false, has_insurance: false, has_investment: false },
];

// ── API Functions ──

export const getCustomers = async (isDemo: boolean = false, search: string = ""): Promise<CustomerProfile[]> => {
  const params: Record<string, string | boolean> = {};
  if (isDemo) params.is_demo = true;
  if (search) params.search = search;
  try {
    const res = await api.get<CustomerProfile[]>("/customers", { params });
    if (isDemo && (!res.data || res.data.length === 0)) {
      return APPROVED_DEMO_CUSTOMERS;
    }
    return res.data;
  } catch (err) {
    console.warn("Falling back for getCustomers:", err);
    if (isDemo) {
      return APPROVED_DEMO_CUSTOMERS;
    }
    return [];
  }
};

export const getCustomer = async (id: string): Promise<CustomerProfile> => {
  const res = await api.get(`/customers/${id}`);
  return res.data;
};

export const getIntegrationContract = async (customerId: string): Promise<IntegrationContract> => {
  const res = await api.get(`/integration/customers/${customerId}`);
  return res.data;
};

export const getCampaigns = async (): Promise<Campaign[]> => {
  try {
    const res = await api.get<Campaign[]>("/campaigns");
    return res.data;
  } catch {
    return [];
  }
};

export const approveCampaign = async (campaignId: string): Promise<Campaign> => {
  const res = await api.post(`/campaigns/${campaignId}/approve`);
  return res.data;
};

export const rejectCampaign = async (campaignId: string): Promise<Campaign> => {
  const res = await api.post(`/campaigns/${campaignId}/reject`);
  return res.data;
};

export const getDeliveryStatus = async (campaignId: string): Promise<DeliveryResponse | null> => {
  const res = await api.get(`/campaigns/${campaignId}/delivery-status`);
  return res.data;
};

export const runPipeline = async (datasetId: string, mode: "LIVE_DEMO" | "DRY_RUN"): Promise<{ job_id: string; status: string; message: string }> => {
  const res = await api.post("/pipeline/run", { dataset_id: datasetId, mode });
  return res.data;
};

export const getPipelineStatus = async (jobId: string): Promise<PipelineStatusResponse> => {
  const res = await api.get(`/pipeline/status/${jobId}`);
  return res.data;
};

export interface DeliveryResultItem {
  customer_id: string;
  execution_channel: string;
  provider: string;
  status: string;
  provider_message_id: string;
  campaign_id?: string;
  error?: string;
}

export interface CohortCampaignResponse {
  cohort_key: string;
  target_count: number;
  generated_count?: number;
  dispatched_count: number;
  failed_count?: number;
  generated_campaigns: Campaign[];
  delivery_results?: DeliveryResultItem[];
  status: string;
  message: string;
}

export interface DatasetInfo {
  dataset_id: string;
  name: string;
  description: string;
  rows: number;
  columns: number;
  execution_mode: string;
  pipeline_ready: boolean;
  last_updated: string;
}

export interface DashboardSummary {
  total_customers: number;
  total_products: number;
  total_recommendations: number;
  total_campaigns: number;
  total_deliveries: number;
  segments: number;
  segments_breakdown: { name: string; count: number }[];
  top_products: { product: string; opportunities: number }[];
}

export interface ModelBenchmark {
  product_id: string;
  product_name: string;
  best_model: string;
  validation_roc_auc: number;
  validation_f1: number;
  validation_precision: number;
  validation_recall: number;
  test_roc_auc: number;
  selection_reason: string;
}

export const getDatasets = async (): Promise<DatasetInfo[]> => {
  try {
    const res = await api.get<DatasetInfo[]>("/datasets");
    return res.data;
  } catch {
    return [];
  }
};

export const getDashboardSummary = async (): Promise<DashboardSummary | null> => {
  try {
    const res = await api.get<DashboardSummary>("/dashboard/summary");
    return res.data;
  } catch {
    return null;
  }
};

export const getModelBenchmarks = async (): Promise<ModelBenchmark[]> => {
  try {
    const res = await api.get<ModelBenchmark[]>("/dashboard/models");
    return res.data;
  } catch {
    return [];
  }
};

export const dispatchCohortCampaigns = async (payload: {
  product_id: string;
  channel: string;
  tone?: string;
  segment_id?: number;
  segment_name?: string;
  is_demo_only?: boolean;
}): Promise<CohortCampaignResponse> => {
  const res = await api.post("/campaigns/dispatch-cohort", {
    tone: "professional",
    is_demo_only: true,
    dispatch_mode: "manual",
    ...payload,
  });
  return res.data;
};



