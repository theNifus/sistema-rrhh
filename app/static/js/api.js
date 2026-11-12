// API Client for Sistema RRHH

const API = {
    TOKEN_KEY: 'rrhh_auth_token',
    USER_KEY: 'rrhh_auth_user',

    getToken() {
        return localStorage.getItem(this.TOKEN_KEY);
    },

    setSession(token, user) {
        localStorage.setItem(this.TOKEN_KEY, token);
        localStorage.setItem(this.USER_KEY, JSON.stringify(user));
    },

    getUser() {
        const u = localStorage.getItem(this.USER_KEY);
        try {
            return u ? JSON.parse(u) : null;
        } catch {
            return null;
        }
    },

    clearSession() {
        if (typeof clearSensitiveUI === 'function') { clearSensitiveUI(); permissionFingerprint = null; }
        localStorage.removeItem(this.TOKEN_KEY);
        localStorage.removeItem(this.USER_KEY);
    },

    async request(endpoint, options = {}) {
        const token = this.getToken();
        const generation = typeof permissionGeneration === 'undefined' ? 0 : permissionGeneration;
        const headers = { ...options.headers };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        if (!(options.body instanceof FormData) && !headers['Content-Type']) {
            headers['Content-Type'] = 'application/json';
        }

        try {
            const res = await fetch(endpoint, { ...options, headers });

            if (token !== this.getToken() && endpoint !== '/api/auth/login') throw new Error('La sesión cambió. Actualizá la vista.');
            if (res.status === 401) {
                this.clearSession();
                if (typeof showLoginOverlay === 'function') {
                    showLoginOverlay();
                }
                throw new Error('Sesión expirada o no autorizada');
            }

            if (!res.ok) {
                let errorData = {};
                try {
                    errorData = await res.json();
                } catch {
                    errorData = { detail: res.statusText };
                }
                const detail = errorData.detail;
                const message = Array.isArray(detail)
                    ? detail.map(item => `${item.loc?.slice(1).join('.') || 'Dato'}: ${item.msg}`).join('; ')
                    : detail;
                const error = new Error(message || 'Error en la solicitud');
                error.status = res.status;
                throw error;
            }

            const contentType = res.headers.get('content-type') || '';
            const data = contentType.includes('application/json') ? await res.json()
                : contentType.includes('spreadsheet') || contentType.includes('zip') || contentType.includes('octet-stream') ? await res.blob() : await res.text();
            if (endpoint !== '/api/auth/me' && endpoint !== '/api/auth/login' && endpoint !== '/api/configuration/appearance'
                && (token !== this.getToken() || generation !== (typeof permissionGeneration === 'undefined' ? 0 : permissionGeneration))) throw new Error('Los permisos cambiaron. Actualizá la vista.');
            return data;
        } catch (err) {
            console.error(`API Error [${endpoint}]:`, err);
            throw err;
        }
    },

    // Auth
    async login(username, password) {
        const data = await this.request('/api/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username, password })
        });
        this.setSession(data.access_token, data.user);
        return data;
    },

    async getMe() {
        return await this.request('/api/auth/me');
    },

    async getUsers() {
        return await this.request('/api/auth/users');
    },

    async createUser(userData) {
        return await this.request('/api/auth/users', {
            method: 'POST',
            body: JSON.stringify(userData)
        });
    },

    async deleteUser(userId) {
        return await this.request(`/api/auth/users/${userId}`, { method: 'DELETE' });
    },

    // Employees
    async getEmployees(filters = {}) {
        const params = new URLSearchParams();
        if (filters.q) params.append('q', filters.q);
        if (filters.status) params.append('status', filters.status);
        if (filters.department) params.append('department', filters.department);
        if (filters.base_operativa) params.append('base_operativa', filters.base_operativa);
        if (filters.sector) params.append('sector', filters.sector);
        return await this.request(`/api/employees?${params.toString()}`);
    },

    async getEmployeeStats(base_operativa = '') {
        const params = new URLSearchParams();
        if (base_operativa) params.append('base_operativa', base_operativa);
        return await this.request(`/api/employees/stats?${params.toString()}`);
    },

    async getEmployee(id) {
        return await this.request(`/api/employees/${id}`);
    },

    async createEmployee(data) {
        return await this.request('/api/employees', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },

    async updateEmployee(id, data) {
        return await this.request(`/api/employees/${id}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },

    async deleteEmployee(id) {
        return await this.request(`/api/employees/${id}`, { method: 'DELETE' });
    },

    async uploadPhoto(employeeId, file) {
        const formData = new FormData();
        formData.append('file', file);
        return await this.request(`/api/employees/${employeeId}/photo`, {
            method: 'POST',
            body: formData
        });
    },

    // Licenses
    async getLicenses(filters = {}) {
        const params = new URLSearchParams();
        if (filters.employee_id) params.append('employee_id', filters.employee_id);
        if (filters.license_type) params.append('license_type', filters.license_type);
        if (filters.status) params.append('status', filters.status);
        if (filters.active_today) params.append('active_today', 'true');
        return await this.request(`/api/licenses?${params.toString()}`);
    },

    async getActiveLicensesToday() {
        return await this.request('/api/licenses/active-today');
    },

    async createLicense(formData) {
        return await this.request('/api/licenses', {
            method: 'POST',
            body: formData
        });
    },

    async deleteLicense(id) {
        return await this.request(`/api/licenses/${id}`, { method: 'DELETE' });
    },

    // Documents
    async getDocuments(filters = {}) {
        const params = new URLSearchParams();
        if (filters.employee_id) params.append('employee_id', filters.employee_id);
        if (filters.category) params.append('category', filters.category);
        return await this.request(`/api/documents?${params.toString()}`);
    },

    async getExpiringDocs(days = 30) {
        return await this.request(`/api/documents/expiring-alerts?days=${days}`);
    },

    async uploadDocument(formData) {
        return await this.request('/api/documents/upload', {
            method: 'POST',
            body: formData
        });
    },

    async deleteDocument(id) {
        return await this.request(`/api/documents/${id}`, { method: 'DELETE' });
    },

    // Overtime
    async getOvertimes(filters = {}) {
        const params = new URLSearchParams();
        if (filters.period) params.append('period', filters.period);
        if (filters.employee_id) params.append('employee_id', filters.employee_id);
        if (filters.status) params.append('status', filters.status);
        return await this.request(`/api/overtime?${params.toString()}`);
    },

    async getOvertimeSummary(period) {
        const params = new URLSearchParams();
        if (period) params.append('period', period);
        return await this.request(`/api/overtime/summary?${params.toString()}`);
    },

    async createOvertime(data) {
        return await this.request('/api/overtime', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },

    async deleteOvertime(id) {
        return await this.request(`/api/overtime/${id}`, { method: 'DELETE' });
    },

    // Events
    async getEvents(filters = {}) {
        const params = new URLSearchParams();
        if (filters.period) params.append('period', filters.period);
        if (filters.employee_id) params.append('employee_id', filters.employee_id);
        if (filters.event_type) params.append('event_type', filters.event_type);
        return await this.request(`/api/events?${params.toString()}`);
    },

    async createEvent(formData) {
        return await this.request('/api/events', {
            method: 'POST',
            body: formData
        });
    },

    async deleteEvent(id) {
        return await this.request(`/api/events/${id}`, { method: 'DELETE' });
    },

    // Backup & Settings
    async getBackupConfig() {
        return await this.request('/api/backup/config');
    },

    async saveBackupConfig(customPath) {
        return await this.request(`/api/backup/config?custom_drive_path=${encodeURIComponent(customPath)}`, {
            method: 'POST'
        });
    },

    async createBackup() {
        return await this.request('/api/backup/create', { method: 'POST' });
    },

    async getBackupsList() {
        return await this.request('/api/backup/list');
    },

    // Gemini AI Assistant
    async getAiStatus() {
        return await this.request('/api/ai/status');
    },

    async saveAiConfig(apiKey, model) {
        return await this.request('/api/ai/config', {
            method: 'POST',
            body: JSON.stringify({ api_key: apiKey, model: model })
        });
    },

    async chatWithAi(prompt, history = []) {
        return await this.request('/api/ai/chat', {
            method: 'POST',
            body: JSON.stringify({ prompt, conversation_history: history })
        });
    },

    async generateDocument(docType, employeeId, customNotes = '') {
        return await this.request('/api/ai/generate-document', {
            method: 'POST',
            body: JSON.stringify({ doc_type: docType, employee_id: employeeId, custom_notes: customNotes })
        });
    }
};


