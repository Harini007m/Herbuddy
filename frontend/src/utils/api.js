const BASE_URL = 'http://localhost:8000';

function getHeaders() {
  const headers = {
    'Content-Type': 'application/json',
  };
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('herbuddy_token');
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }
  return headers;
}

export async function request(endpoint, options = {}) {
  const url = `${BASE_URL}${endpoint}`;
  const config = {
    ...options,
    headers: {
      ...getHeaders(),
      ...(options.headers || {}),
    },
  };

  const response = await fetch(url, config);

  if (response.status === 204) {
    return null;
  }

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || 'Something went wrong');
  }

  return data;
}

export const api = {
  // Auth
  register: (email, password) => request('/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  }),

  login: (email, password) => request('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  }),

  getProfile: () => request('/auth/profile'),

  updateProfile: (profileData) => request('/auth/profile', {
    method: 'PUT',
    body: JSON.stringify(profileData),
  }),

  getPreferences: () => request('/auth/preferences'),

  updatePreferences: (prefData) => request('/auth/preferences', {
    method: 'PATCH',
    body: JSON.stringify(prefData),
  }),

  deleteAccount: () => request('/auth/account', {
    method: 'DELETE',
  }),

  // Tracking
  getCycles: () => request('/cycles'),

  createCycle: (cycleData) => request('/cycles', {
    method: 'POST',
    body: JSON.stringify(cycleData),
  }),

  deleteCycle: (cycleId) => request(`/cycles/${cycleId}`, {
    method: 'DELETE',
  }),

  getPrediction: () => request('/cycles/prediction'),

  getSymptomTypes: () => request('/symptoms/types'),

  getSymptoms: () => request('/symptoms'),

  createSymptom: (symptomData) => request('/symptoms', {
    method: 'POST',
    body: JSON.stringify(symptomData),
  }),

  deleteSymptom: (symptomId) => request(`/symptoms/${symptomId}`, {
    method: 'DELETE',
  }),

  // Risk
  getRiskAssessment: () => request('/risk-assessment'),

  getRiskHistory: () => request('/risk-assessment/history'),

  // AI Assistant
  getConversations: () => request('/assistant/conversations'),

  createConversation: () => request('/assistant/conversations', {
    method: 'POST',
  }),

  getMessages: (convId) => request(`/assistant/conversations/${convId}/messages`),

  sendMessage: (convId, content) => request(`/assistant/conversations/${convId}/messages`, {
    method: 'POST',
    body: JSON.stringify({ content }),
  }),

  deleteConversation: (convId) => request(`/assistant/conversations/${convId}`, {
    method: 'DELETE',
  }),

  // Reports
  getReports: () => request('/reports'),

  generateReport: (start, end, variant = 'patient') => request(`/reports/generate?period_start=${start}&period_end=${end}&report_variant=${variant}`, {
    method: 'POST',
  }),

  downloadReportUrl: (reportId) => `${BASE_URL}/reports/${reportId}/download`,

  // Advanced Phase A Features
  getLabs: () => request('/advanced/labs'),
  addLab: (data) => request('/advanced/labs', {
    method: 'POST',
    body: JSON.stringify(data),
  }),
  deleteLab: (id) => request(`/advanced/labs/${id}`, {
    method: 'DELETE',
  }),

  getMedications: () => request('/advanced/medications'),
  addMedication: (data) => request('/advanced/medications', {
    method: 'POST',
    body: JSON.stringify(data),
  }),
  deleteMedication: (id) => request(`/advanced/medications/${id}`, {
    method: 'DELETE',
  }),

  getPatternInsights: () => request('/advanced/patterns'),
};
