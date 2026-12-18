// Axios client. Wraps backend FastAPI endpoints.
//
// Base URL is taken from VITE_API_URL (defaults to http://localhost:8000).
// All three exported helpers return the response body directly so callers
// don't have to dig past `.data`.

import axios from 'axios';
import { readExplanationStream } from './explanationStream.js';

const baseURL = import.meta.env?.VITE_API_URL ?? 'http://localhost:8000';

const api = axios.create({
  baseURL,
  // /chat can push past 60s on multi-tool answers, especially on Render's
  // Starter tier after quiet time. Client timeout is defensive only — the
  // real request-length ceiling is the server's own agent loop cap.
  timeout: 120_000,
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,
});

// A refused session anywhere in the app returns the user to the login page. A
// refusal for the role may mean another tab in this browser signed in as someone
// else, so the session gate checks who is signed in now.
export const SESSION_ENDED_EVENT = 'fbb:session-ended';
export const SESSION_CHECK_EVENT = 'fbb:session-check';
const sessionPaths = ['/auth/login', '/auth/session'];
const announce = (type) => {
  if (typeof window !== 'undefined') window.dispatchEvent(new Event(type));
};
const announceRefusal = (status) => {
  if (status === 401) announce(SESSION_ENDED_EVENT);
  if (status === 403) announce(SESSION_CHECK_EVENT);
};

// Sent with every request, so the server refuses anything this page sends after
// another tab signs in as someone else. backend/auth/access.py checks it.
const EXPECTED_USER_HEADER = 'X-FBB-Expected-User';
let expectedUser = null;
export function setExpectedUser(username) {
  expectedUser = username;
}
const expectedUserHeaders = () => (expectedUser ? { [EXPECTED_USER_HEADER]: expectedUser } : {});

api.interceptors.request.use((request) => {
  Object.entries(expectedUserHeaders()).forEach(([name, value]) => request.headers.set(name, value));
  return request;
});

api.interceptors.response.use(undefined, (error) => {
  if (!sessionPaths.includes(error.config?.url)) announceRefusal(error.response?.status);
  return Promise.reject(error);
});

// Resolves to null when nobody is signed in. The server answers null; a 401 is
// what a server from before that change sends.
export async function getSession() {
  try {
    const { data } = await api.get('/auth/session');
    return data ?? null;
  } catch (error) {
    if (error.response?.status === 401) return null;
    throw error;
  }
}

export async function signIn(username, password) {
  const { data } = await api.post('/auth/login', { username, password });
  return data;
}

export async function signOut() {
  await api.post('/auth/logout');
}

export async function getFinancialDealers(params, signal) {
  const { data } = await api.get('/financial-health', { params, signal });
  return data;
}

export async function getFinancialReport(dealerId, period, signal) {
  const { data } = await api.get(`/financial-health/${encodeURIComponent(dealerId)}`, { params: { mon_period: period }, signal });
  return data;
}

/**
 * POST /chat
 * @param {string} message The user's question.
 * @param {Array<{role: string, content: string}>} conversation_history Prior turns.
 * @param {string|null} mon_period Optional reporting period to pin (YYYYMM).
 * @returns {Promise<{response: string, tools_called: string[], raw_data: object, error: string|null}>}
 */
export async function sendMessage(message, conversation_history = [], mon_period = null, signal) {
  const payload = { message, conversation_history };
  if (mon_period) payload.mon_period = mon_period;
  const { data } = await api.post('/chat', payload, { signal });
  return data;
}

/**
 * GET /periods
 * @returns {Promise<{periods: string[]}>}
 */
export async function getPeriods() {
  const { data } = await api.get('/periods');
  return data;
}

/**
 * GET /health
 * @returns {Promise<{status: string, sample_data_mode: boolean}>}
 */
export async function getHealth() {
  const { data } = await api.get('/health');
  return data;
}

/**
 * GET /dealers?mon_period=YYYYMM
 * @param {string|null} mon_period Optional reporting period; backend uses most recent if omitted.
 * @returns {Promise<Array<{dealer_id: string, dealer_name: string, account_profile_class: string, total_activations: number, total_commission_ngn: number, zero_commission_count: number}>>}
 */
export async function getDealers(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/dealers', { params });
  return data;
}

export async function getCommissionAccounts(params, signal) {
  const { data } = await api.get('/commissions', { params, signal });
  return data;
}

export async function getCommissionDetail(dealerId, params, signal) {
  const { data } = await api.get(`/commissions/${encodeURIComponent(dealerId)}/detail`, { params, signal });
  return data;
}

export async function getCommissionZeroRecords(dealerId, params, signal) {
  const { data } = await api.get(`/commissions/${encodeURIComponent(dealerId)}/zero-records`, { params, signal });
  return data;
}

export async function getCommissionSubscriptionRecords(dealerId, params, signal) {
  const { data } = await api.get(`/commissions/${encodeURIComponent(dealerId)}/subscription-records`, { params, signal });
  return data;
}

export async function getCommissionExport(params) {
  const { data } = await api.get('/commissions/export', { params, responseType: 'text' });
  return data;
}

export async function getDealerVerification(dealer_id, mon_period, signal) {
  const { data } = await api.get(`/dealers/${encodeURIComponent(dealer_id)}/verification`, {
    params: { mon_period }, signal,
  });
  return data;
}

// ---------------------------------------------------------------------------
// Phase 2 — Activation Intelligence endpoints
// ---------------------------------------------------------------------------

/**
 * GET /activations/summary?mon_period=YYYYMM
 * @param {string|null} mon_period
 */
export async function getActivationSummary(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/activations/summary', { params });
  return data;
}

/**
 * GET /activations/variance?period_a=YYYYMM&period_b=YYYYMM
 * @param {string} period_a
 * @param {string} period_b
 */
export async function getActivationVariance(period_a, period_b) {
  const { data } = await api.get('/activations/variance', {
    params: { period_a, period_b },
  });
  return data;
}

/**
 * GET /activations/exceptions?mon_period=YYYYMM
 * @param {string|null} mon_period
 */
export async function getActivationExceptions(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/activations/exceptions', { params });
  return data;
}

// ---------------------------------------------------------------------------
// Assurance Layer scaffolding endpoint
// ---------------------------------------------------------------------------

/**
 * GET /assurance/status?mon_period=YYYYMM
 * @param {string|null} mon_period
 * @returns {Promise<{period: string, modules: Array<object>}>}
 */
export async function getAssuranceStatus(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/assurance/status', { params });
  return data;
}

export async function getOverview(params, signal) {
  const { data } = await api.get('/assurance/overview', { params, signal });
  return data;
}

export async function getPaymentPosition(mon_period, signal) {
  const { data } = await api.get('/payments/position', { params: { mon_period }, signal });
  return data;
}

export async function getOverviewExport(mon_period) {
  const { data } = await api.get('/assurance/overview/export', {
    params: { mon_period }, responseType: 'text',
  });
  return data;
}

// ---------------------------------------------------------------------------
// Phase 3 — Inventory Assurance endpoint
// ---------------------------------------------------------------------------

/**
 * GET /inventory/comparison?mon_period=YYYYMM
 * @param {string|null} mon_period
 * @param {boolean} include_within_allocation
 */
export async function getInventoryComparison(
  mon_period = null,
  include_within_allocation = false,
) {
  const params = {};
  if (mon_period) params.mon_period = mon_period;
  if (include_within_allocation) params.include_within_allocation = true;
  const { data } = await api.get('/inventory/comparison', { params });
  return data;
}

/** Bounded Inventory collection for the server-driven table. */
export async function getInventoryComparisonPage(params, signal) {
  const { data } = await api.get('/inventory/comparison-page', { params, signal });
  return data;
}

/**
 * GET /inventory/data-coverage-issues?mon_period=YYYYMM&source=ifs|usp|both
 * Returns the ServiceNow-ready ticket draft for data coverage gaps.
 *
 * @param {string|null} mon_period
 * @param {'ifs'|'usp'|'both'} source
 * @returns {Promise<{
 *   mon_period: string,
 *   source: string,
 *   severity: 'LOW'|'MEDIUM'|'HIGH',
 *   severity_action: string,
 *   affected_dealers: number,
 *   ifs_missing: Array<object>,
 *   usp_missing: Array<object>,
 *   ticket_body: string,
 * }>}
 */
export async function getDataCoverageIssues(mon_period = null, source = 'both') {
  const params = { source };
  if (mon_period) params.mon_period = mon_period;
  const { data } = await api.get('/inventory/data-coverage-issues', { params });
  return data;
}

/**
 * POST /payments/disputes/draft
 * Compose a finance-ready dispute response letter for one (dealer, period).
 *
 * @param {object} body
 * @param {string} body.distributor_code
 * @param {string} body.mon_period
 * @param {string|null} [body.dispute_text]
 * @param {number|null} [body.amount_paid]
 * @returns {Promise<{markdown: string, summary: object}>}
 */
export async function draftDisputeResponse(body) {
  const { data } = await api.post('/payments/disputes/draft', body);
  return data;
}

/**
 * GET /dealers/{dealer_id}/statement?mon_period=YYYYMM
 * Per-period Finance/RA internal dealer statement — composes commission
 * entitlement + payment settlement + ORSC + linked audit trails.
 * @returns {Promise<{
 *   dealer_id: string, dealer_name: string, mon_period: string,
 *   commission: object, orsc: object|null, payment: object,
 *   position: object, audit_trails: Array<object>
 * }>}
 */
export async function getDealerStatement(dealer_id, mon_period) {
  const { data } = await api.get(
    `/dealers/${encodeURIComponent(dealer_id)}/statement`,
    { params: { mon_period } },
  );
  return data;
}

// ---------------------------------------------------------------------------
// Audit trails (generic, module-aware)
// ---------------------------------------------------------------------------

// Module list never changes in a session — cache the promise so
// AssuranceStatusPanel, AuditCoverageBand, and AuditTrailPanel
// all share one request instead of firing three.
let _auditModulesPromise = null;
/** GET /assurance/audit/modules — registered audit modules for the dropdown. */
export async function getAuditModules() {
  if (!_auditModulesPromise) {
    _auditModulesPromise = api.get('/assurance/audit/modules')
      .then(({ data }) => data)
      .catch((e) => { _auditModulesPromise = null; throw e; });
  }
  return _auditModulesPromise;
}

/** POST /assurance/audit/run?module=&mon_period= — generate + persist trails. */
export async function runAuditModule(module, mon_period) {
  const { data } = await api.post('/assurance/audit/run', null, {
    params: { module, mon_period },
  });
  return data;
}

/**
 * GET /assurance/audit/trails?module=&mon_period=[&caveat_step=]
 * @returns {Promise<Array<object>>} persisted trails
 */
export async function getAuditTrails(module, mon_period, caveat_step = null) {
  const params = { module, mon_period };
  if (caveat_step) params.caveat_step = caveat_step;
  const { data } = await api.get('/assurance/audit/trails', { params });
  return data;
}

export async function getAuditTrail(subject, module, mon_period, signal) {
  const { data } = await api.get(`/assurance/audit/trails/${encodeURIComponent(subject)}`, {
    params: { module, mon_period }, signal,
  });
  return data;
}

/** GET /assurance/audit/breakdown?module=&mon_period= — conclusion/confidence counts. */
export async function getAuditBreakdown(module, mon_period) {
  const { data } = await api.get('/assurance/audit/breakdown', {
    params: { module, mon_period },
  });
  return data;
}

// ---------------------------------------------------------------------------
// Phase 4 — Payment Intelligence
// ---------------------------------------------------------------------------

/**
 * GET /payments/summary?mon_period=YYYYMM
 * @param {string|null} mon_period
 */
export async function getPaymentSummary(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/payments/summary', { params });
  return data;
}

/**
 * GET /payments/exceptions?mon_period=YYYYMM
 * @param {string|null} mon_period
 */
export async function getPaymentExceptions(mon_period = null) {
  const params = mon_period ? { mon_period } : {};
  const { data } = await api.get('/payments/exceptions', { params });
  return data;
}

/** Consolidated, bounded Payment collection. */
export async function getPayments(params, signal) {
  const { data } = await api.get('/payments', { params, signal });
  return data;
}

/**
 * GET /payments/variance?period_a=YYYYMM&period_b=YYYYMM
 * @param {string} period_a
 * @param {string} period_b
 */
export async function getPaymentVariance(period_a, period_b) {
  const { data } = await api.get('/payments/variance', {
    params: { period_a, period_b },
  });
  return data;
}

/**
 * GET /partner/health?period=YYYYMM&prior_period=YYYYMM
 * Returns dealer health scorecard rows sorted worst-first.
 */
export async function getPartnerHealth(period, prior_period) {
  const { data } = await api.get('/partner/health', {
    params: { period, prior_period },
  });
  return data;
}

// Fictional Partner Sales simulation. These routes touch no financial source.
export async function getSalesReference(signal) {
  const { data } = await api.get('/partner-sales/reference', { signal });
  return data;
}

export async function getSalesStatus(signal) {
  const { data } = await api.get('/partner-sales/status', { signal });
  return data;
}

export async function getSalesPeriodSummary(period, signal) {
  const { data } = await api.get('/partner-sales/period-summary', { params: { mon_period: period }, signal });
  return data;
}

export async function getPartnerAccounts(params, signal) {
  const { data } = await api.get('/partner-sales/partners', { params, signal });
  return data;
}

export async function getSalesRecords(params, signal) {
  const { data } = await api.get('/partner-sales/records', { params, signal });
  return data;
}

export async function getSalesInvoice(reference, params, signal) {
  const { data } = await api.get(`/partner-sales/invoices/${encodeURIComponent(reference)}`, { params, signal });
  return data;
}

export async function recordSalesCollection(reference, collection) {
  const { data } = await api.post(`/partner-sales/invoices/${encodeURIComponent(reference)}/collections`, collection);
  return data;
}

export async function getSalesObligations(accountCode, params, signal) {
  const { data } = await api.get(`/partner-sales/partners/${encodeURIComponent(accountCode)}/obligations`, { params, signal });
  return data;
}

export async function resetSalesSimulation() {
  const { data } = await api.post('/partner-sales/reset');
  return data;
}

// Finance's review of submitted partner orders.
export async function getOrderQueue(params, signal) {
  const { data } = await api.get('/partner-sales/orders', { params, signal });
  return data;
}

export async function issueOrder(reference, decision) {
  const { data } = await api.post(`/partner-sales/orders/${encodeURIComponent(reference)}/issue`, decision);
  return data;
}

export async function rejectOrder(reference, decision) {
  const { data } = await api.post(`/partner-sales/orders/${encodeURIComponent(reference)}/reject`, decision);
  return data;
}

// A partner's own ordering. The server takes the account from the session, so none is sent.
export async function getOwnOrderingReference(signal) {
  const { data } = await api.get('/partner-sales/my/reference', { signal });
  return data;
}

export async function getOwnOrderDraft(signal) {
  const { data } = await api.get('/partner-sales/my/draft', { signal });
  return data;
}

export async function createOwnOrderDraft() {
  const { data } = await api.post('/partner-sales/my/draft');
  return data;
}

export async function saveOwnOrderDraft(change) {
  const { data } = await api.put('/partner-sales/my/draft', change);
  return data;
}

export async function deleteOwnOrderDraft(token) {
  await api.delete('/partner-sales/my/draft', { params: { token } });
}

export async function submitOwnOrderDraft(submission) {
  const { data } = await api.post('/partner-sales/my/draft/submit', submission);
  return data;
}

export async function getOwnOrders(params, signal) {
  const { data } = await api.get('/partner-sales/my/orders', { params, signal });
  return data;
}

export async function getOwnOrder(reference, signal) {
  const { data } = await api.get(`/partner-sales/my/orders/${encodeURIComponent(reference)}`, { signal });
  return data;
}

export async function getOwnInvoices(params, signal) {
  const { data } = await api.get('/partner-sales/my/invoices', { params, signal });
  return data;
}

export async function getOwnInvoice(reference, params, signal) {
  const { data } = await api.get(`/partner-sales/my/invoices/${encodeURIComponent(reference)}`, { params, signal });
  return data;
}

export async function getPartnerStatement(accountCode, period, signal) {
  const { data } = await api.get(`/partner-sales/partners/${encodeURIComponent(accountCode)}/statement`, { params: { mon_period: period }, signal });
  return data;
}

export async function getOwnStatement(period, signal) {
  const { data } = await api.get('/partner-sales/my/statement', { params: { mon_period: period }, signal });
  return data;
}

export default api;


export async function getActivationAccounts(params, signal) {
  const { data } = await api.get('/activations/accounts', { params, signal });
  return data;
}

export async function getActivationDetail(dealerId, params, signal) {
  const { data } = await api.get(`/activations/accounts/${encodeURIComponent(dealerId)}/detail`, { params, signal });
  return data;
}

export async function getActivationExport(params) {
  const { data } = await api.get('/activations/accounts/export', { params, responseType: 'text' });
  return data;
}

export async function getPaymentExport(params, signal) {
  const { data } = await api.get('/payments/export', { params, signal, responseType: 'text' });
  return data;
}

export async function getPaymentAccount(dealerId, period, signal) {
  const { data } = await api.get(`/payments/accounts/${encodeURIComponent(dealerId)}`, { params: { mon_period: period }, signal });
  return data;
}

export async function getPaymentAnalytics(params, signal) {
  const { data } = await api.get('/payments/analytics', { params, signal });
  return data;
}

/** Bounded saved assessments; full steps load only for an exact subject. */
export async function getAuditRecords(params, signal) {
  const { data } = await api.get('/assurance/audit/records', { params, signal });
  return data;
}
export async function getAuditEvidence(subject, module, mon_period, signal, trail_id) {
  const { data } = await api.get(`/assurance/audit/records/${encodeURIComponent(subject)}`, { params: { module, mon_period, trail_id }, signal });
  return data;
}
export async function getAuditExport(params) {
  const { data } = await api.get('/assurance/audit/records/export', { params, responseType: 'text' });
  return data;
}

/** Structured explanation transport; all fetch configuration stays at the API boundary. */
export function explainFinding(payload, options = {}) {
  return streamAnswer('/chat/explain', payload, options);
}

export function streamMessage(message, conversation_history = [], mon_period = null, options = {}) {
  const payload = { message, conversation_history };
  if (mon_period) payload.mon_period = mon_period;
  if (options.investigationContext) payload.investigation_context = options.investigationContext;
  return streamAnswer('/chat/stream', payload, options);
}

async function streamAnswer(path, payload, { signal, onText, onStatus } = {}) {
  const controller = new AbortController();
  const abort = () => controller.abort();
  signal?.addEventListener('abort', abort, { once: true });
  if (signal?.aborted) abort();
  let timedOut = false;
  const timer = setTimeout(() => { timedOut = true; controller.abort(); }, 120_000);
  try {
    const response = await fetch(`${baseURL.replace(/\/$/, '')}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/x-ndjson', ...expectedUserHeaders() },
      body: JSON.stringify(payload), signal: controller.signal, credentials: 'include',
    });
    announceRefusal(response.status);
    if (!response.ok) throw new Error(`Explanation unavailable (HTTP ${response.status}). Please retry.`);
    if (!response.headers.get('content-type')?.toLowerCase().includes('application/x-ndjson')) {
      throw new Error('Invalid explanation response. Please retry.');
    }
    return await readExplanationStream(response, { signal: controller.signal, onText, onStatus });
  } catch (error) {
    if (timedOut) throw new Error('Explanation timed out. Please retry.');
    throw error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', abort);
  }
}
