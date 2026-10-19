// Main Application Controller for Sistema RRHH - Multi-Base & Sectores

let currentView = 'dashboard';
let currentEmployeeDetail = null;
let licenseFormEmployeeId = null;
let allEmployeesCache = [];
let geminiChatHistory = [];

document.addEventListener('DOMContentLoaded', async () => {
    // Check session
    const token = API.getToken();
    const user = API.getUser();

    if (token && user) {
        try {
            const me = await API.getMe();
            setAuthenticatedState(me);
            initApp();
        } catch (e) {
            showLoginOverlay();
        }
    } else {
        showLoginOverlay();
    }

    // Login form submit handler
    document.getElementById('login-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('login-username').value.trim();
        const password = document.getElementById('login-password').value;
        const errEl = document.getElementById('login-error');
        const errMsg = document.getElementById('login-error-msg');

        errEl.classList.add('hidden');

        try {
            const res = await API.login(username, password);
            setAuthenticatedState(res.user);
            hideLoginOverlay();
            showToast(`¡Bienvenido/a al sector de ${res.user.sector || res.user.role}, ${res.user.full_name}!`, 'success');
            initApp();
        } catch (err) {
            errMsg.textContent = err.message || 'Error al iniciar sesión';
            errEl.classList.remove('hidden');
        }
    });

    // Default overtime period to current month
    const today = new Date();
    const currentMonthStr = today.toISOString().slice(0, 7);
    const otPeriodInput = document.getElementById('overtime-period-selector');
    if (otPeriodInput) otPeriodInput.value = currentMonthStr;
});

function showLoginOverlay() {
    document.getElementById('login-modal').classList.remove('hidden');
    document.getElementById('app-container').classList.add('hidden');
}

function hideLoginOverlay() {
    document.getElementById('login-modal').classList.add('hidden');
    document.getElementById('app-container').classList.remove('hidden');
}

function quickLogin(username, password) {
    document.getElementById('login-username').value = username;
    document.getElementById('login-password').value = password;
    document.getElementById('login-form').dispatchEvent(new Event('submit'));
}

function logout() {
    API.clearSession();
    showLoginOverlay();
    showToast('Sesión cerrada correctamente', 'info');
}

function setAuthenticatedState(user) {
    document.getElementById('user-display-name').textContent = user.full_name;
    const roleSpan = document.getElementById('user-display-role');
    const roleLabels = {
        admin: 'Administrador General',
        rrhh: 'Recursos Humanos',
        choferes: 'Choferes / Móviles',
        medicos: 'Cuerpo Médico',
        enfermeros: 'Enfermería',
        radioperadores: 'Radioperadores / Despacho',
        administracion: 'Administración',
        viewer: 'Solo Consulta'
    };
    roleSpan.textContent = roleLabels[user.role] || user.role;

    const sectorHeader = document.getElementById('header-user-sector');
    if (sectorHeader) {
        sectorHeader.textContent = `${user.sector || 'General'} • ${user.base_operativa || 'Todas las Bases'}`;
    }

    applyRolePermissions(user.role);
}

function applyRolePermissions(role) {
    const adminOperatorElements = document.querySelectorAll('.admin-operator-only');
    const adminElements = document.querySelectorAll('.admin-only');

    // General viewers have read-only
    if (role === 'viewer') {
        adminOperatorElements.forEach(el => el.style.display = 'none');
        adminElements.forEach(el => el.style.display = 'none');
    } else if (role === 'admin') {
        adminOperatorElements.forEach(el => el.style.display = '');
        adminElements.forEach(el => el.style.display = '');
    } else {
        // Operational sectors (choferes, medicos, enfermeros, radio, rrhh, administracion)
        // Can create/record licenses, overtime, events for their sector
        adminOperatorElements.forEach(el => el.style.display = '');
        adminElements.forEach(el => el.style.display = 'none');
    }
}

async function initApp() {
    await checkDriveHeaderStatus();
    await checkGeminiStatus();
    await navigateTo('dashboard');
}

// ----------------- NAVIGATION -----------------

async function navigateTo(viewName) {
    currentView = viewName;

    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    const activeNav = document.getElementById(`nav-${viewName}`);
    if (activeNav) activeNav.classList.add('active');

    document.querySelectorAll('.view-panel').forEach(el => el.classList.add('hidden'));

    const target = document.getElementById(`view-${viewName}`);
    if (target) target.classList.remove('hidden');

    switch (viewName) {
        case 'dashboard':
            await loadDashboard();
            break;
        case 'employees':
            await loadEmployees();
            break;
        case 'licenses':
            await loadLicenses();
            break;
        case 'overtime':
            await loadOvertime();
            break;
        case 'events':
            await loadEvents();
            break;
        case 'reports':
            await loadReportsView();
            break;
        case 'settings':
            await loadSettingsView();
            break;
    }
}

// ----------------- TOAST NOTIFICATIONS -----------------

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast p-4 rounded-xl shadow-lg border text-xs font-semibold flex items-center justify-between gap-3 text-white transition`;

    const iconMap = {
        success: 'fa-circle-check text-emerald-300',
        error: 'fa-circle-exclamation text-rose-300',
        info: 'fa-circle-info text-blue-300',
    };
    const bgMap = {
        success: 'bg-emerald-800 border-emerald-700',
        error: 'bg-rose-800 border-rose-700',
        info: 'bg-slate-800 border-slate-700',
    };

    toast.classList.add(...(bgMap[type] || bgMap.info).split(' '));

    toast.innerHTML = `
        <div class="flex items-center gap-2.5">
            <i class="fa-solid ${iconMap[type] || iconMap.info} text-base"></i>
            <span>${message}</span>
        </div>
        <button onclick="this.parentElement.remove()" class="text-white/60 hover:text-white p-1">
            <i class="fa-solid fa-xmark"></i>
        </button>
    `;

    container.appendChild(toast);
    setTimeout(() => {
        if (toast.parentElement) toast.remove();
    }, 4500);
}

// ----------------- DASHBOARD -----------------

async function loadDashboard() {
    try {
        const stats = await API.getEmployeeStats();
        const activeLeaves = await API.getActiveLicensesToday();

        const today = new Date();
        const currentPeriod = today.toISOString().slice(0, 7);
        const otSummary = await API.getOvertimeSummary(currentPeriod);

        // Update Stat Cards
        document.getElementById('stat-total-emp').textContent = stats.total_employees;
        document.getElementById('stat-active-emp').textContent = `${stats.active_employees} activos (${stats.on_leave_employees} en licencia)`;
        document.getElementById('stat-leave-today').textContent = activeLeaves.length;
        document.getElementById('stat-overtime-month').textContent = `${otSummary.total_period_hours} hs`;
        document.getElementById('stat-licenses-expiring').textContent = stats.expiring_professional_licenses.length;

        // Licencias / Carnets profesionales por vencer (Alerta visual)
        const alertBox = document.getElementById('dashboard-licenses-alert-box');
        const alertList = document.getElementById('dashboard-licenses-alert-list');
        alertList.innerHTML = '';

        if (stats.expiring_professional_licenses.length > 0) {
            alertBox.classList.remove('hidden');
            stats.expiring_professional_licenses.forEach(item => {
                const badge = item.is_expired ?
                    '<span class="text-rose-700 font-bold bg-rose-200 px-2 py-0.5 rounded text-[10px]">VENCIDO</span>' :
                    '<span class="text-amber-700 font-bold bg-amber-200 px-2 py-0.5 rounded text-[10px]">Por vencer</span>';
                alertList.innerHTML += `
                    <div class="flex items-center justify-between border-b border-rose-100 pb-1">
                        <span><strong>${item.full_name}</strong> (${item.sector} - ${item.base_operativa}) - N°: ${item.license_number || 'S/N'}</span>
                        <div class="flex items-center gap-2">
                            <span>Vence: ${formatDate(item.expiry_date)}</span>
                            ${badge}
                        </div>
                    </div>
                `;
            });
        } else {
            alertBox.classList.add('hidden');
        }

        // Render Sectors Cards
        const sectorsContainer = document.getElementById('dashboard-sectors-container');
        sectorsContainer.innerHTML = '';
        const sectorIcons = {
            'Choferes': 'fa-truck-medical text-amber-600 bg-amber-50',
            'Médicos': 'fa-user-doctor text-emerald-600 bg-emerald-50',
            'Enfermeros': 'fa-user-nurse text-blue-600 bg-blue-50',
            'Radioperadores': 'fa-headset text-indigo-600 bg-indigo-50',
            'RRHH': 'fa-users-gear text-purple-600 bg-purple-50',
            'Administración': 'fa-briefcase text-slate-600 bg-slate-100',
        };

        const standardSectors = ['Choferes', 'Médicos', 'Enfermeros', 'Radioperadores', 'RRHH', 'Administración'];
        standardSectors.forEach(secName => {
            const count = stats.sectors_count[secName] || 0;
            const iconClass = sectorIcons[secName] || 'fa-id-card text-blue-600 bg-blue-50';
            sectorsContainer.innerHTML += `
                <div class="p-3 bg-white border border-slate-200 rounded-xl flex items-center justify-between shadow-xs">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-lg flex items-center justify-center text-sm ${iconClass}">
                            <i class="fa-solid ${iconClass.split(' ')[0]}"></i>
                        </div>
                        <div>
                            <p class="font-bold text-slate-800 text-xs">${secName}</p>
                            <span class="text-[10px] text-slate-400">Personal</span>
                        </div>
                    </div>
                    <span class="text-sm font-extrabold text-slate-800 bg-slate-50 px-2 py-0.5 rounded border border-slate-100">${count}</span>
                </div>
            `;
        });

        // Render Absent Today List
        const absentContainer = document.getElementById('dashboard-absent-list');
        document.getElementById('badge-absent-count').textContent = activeLeaves.length;
        absentContainer.innerHTML = '';

        if (activeLeaves.length === 0) {
            absentContainer.innerHTML = `
                <div class="text-center py-6 text-slate-400 text-xs">
                    <i class="fa-solid fa-circle-check text-emerald-500 text-2xl mb-1.5 block"></i>
                    Todo el personal de guardia y operaciones se encuentra presente
                </div>
            `;
        } else {
            activeLeaves.forEach(lic => {
                absentContainer.innerHTML += `
                    <div class="p-3 bg-amber-50/70 rounded-xl border border-amber-200/60 flex items-center justify-between text-xs">
                        <div class="flex items-center gap-3">
                            <div class="w-8 h-8 rounded-full bg-amber-200 text-amber-800 flex items-center justify-center font-bold text-xs">
                                <i class="fa-solid fa-user"></i>
                            </div>
                            <div>
                                <h4 class="font-bold text-slate-800">${lic.employee_name} <span class="text-slate-400 font-normal">(DNI ${lic.employee_dni || "Sin informar"})</span></h4>
                                <p class="text-amber-800 text-[11px] font-medium">${licenseTypeLabel(lic.license_type)} • Hasta el ${formatDate(lic.end_date)}</p>
                            </div>
                        </div>
                        <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-100 text-amber-800 border border-amber-200">${lic.days_count} días</span>
                    </div>
                `;
            });
        }

        // Render Birthdays
        const bdayContainer = document.getElementById('dashboard-birthdays-list');
        document.getElementById('badge-birthdays-count').textContent = stats.birthdays_month.length;
        bdayContainer.innerHTML = '';

        if (stats.birthdays_month.length === 0) {
            bdayContainer.innerHTML = `
                <div class="text-center py-6 text-slate-400 text-xs">
                    <i class="fa-solid fa-calendar-xmark text-slate-300 text-2xl mb-1.5 block"></i>
                    No hay cumpleaños registrados para este mes
                </div>
            `;
        } else {
            stats.birthdays_month.forEach(b => {
                bdayContainer.innerHTML += `
                    <div class="p-3 bg-pink-50/60 rounded-xl border border-pink-200/60 flex items-center justify-between text-xs">
                        <div class="flex items-center gap-3">
                            <div class="w-8 h-8 rounded-full bg-pink-200 text-pink-700 flex items-center justify-center font-bold text-xs">
                                <i class="fa-solid fa-cake-candles"></i>
                            </div>
                            <div>
                                <h4 class="font-bold text-slate-800">${b.full_name} <span class="text-slate-400 font-normal">(${b.sector || b.department} - ${b.base_operativa})</span></h4>
                                <p class="text-pink-700 text-[11px] font-medium">Cumpleaños el día ${b.day}</p>
                            </div>
                        </div>
                        <span class="px-2 py-0.5 rounded text-[11px] font-semibold bg-pink-100 text-pink-700">Día ${b.day}</span>
                    </div>
                `;
            });
        }

    } catch (e) {
        showToast('Error cargando métricas del panel', 'error');
    }
}

// ----------------- EMPLOYEES (NÓMINA) -----------------

async function loadEmployees() {
    try {
        allEmployeesCache = await API.getEmployees();
        filterEmployeesTable();
    } catch (e) {
        showToast('Error cargando empleados', 'error');
    }
}

function filterEmployeesTable() {
    const searchVal = document.getElementById('employee-search-filter').value.toLowerCase().trim();
    const sectorVal = document.getElementById('employee-sector-filter').value;
    const baseVal = document.getElementById('employee-base-filter').value;
    const statusVal = document.getElementById('employee-status-filter').value;

    const filtered = allEmployeesCache.filter(emp => {
        const matchesSearch = !searchVal ||
            emp.first_name.toLowerCase().includes(searchVal) ||
            emp.last_name.toLowerCase().includes(searchVal) ||
            (emp.legajo || '').toLowerCase().includes(searchVal) ||
            emp.document_number.includes(searchVal) ||
            emp.document_number === searchVal.replace(/[.\s]/g, '') ||
            `${emp.last_name} ${emp.first_name}`.toLowerCase().includes(searchVal) ||
            `${emp.first_name} ${emp.last_name}`.toLowerCase().includes(searchVal) ||
            (emp.job_title && emp.job_title.toLowerCase().includes(searchVal)) ||
            (emp.professional_license_number && emp.professional_license_number.toLowerCase().includes(searchVal));

        const matchesSector = !sectorVal || emp.sector === sectorVal;
        const matchesBase = !baseVal || emp.base_operativa === baseVal;
        const matchesStatus = !statusVal || emp.status === statusVal;

        return matchesSearch && matchesSector && matchesBase && matchesStatus;
    });

    renderEmployeesTable(filtered);
}

function renderEmployeesTable(employees) {
    const tbody = document.getElementById('employees-table-body');
    const emptyState = document.getElementById('employees-empty-state');
    tbody.innerHTML = '';

    if (employees.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }
    emptyState.classList.add('hidden');

    const user = API.getUser() || {};
    const isAdmin = user.role === 'admin';
    const isOperator = user.role !== 'viewer';

    employees.forEach(emp => {
        const statusColors = {
            'Activo': 'bg-emerald-50 text-emerald-700 border-emerald-200',
            'Inactivo': 'bg-rose-50 text-rose-700 border-rose-200',
        };
        const statusClass = statusColors[emp.status] || 'bg-slate-100 text-slate-700 border-slate-200';

        const sectorBadges = {
            'Choferes': 'bg-amber-100 text-amber-800 border-amber-200',
            'Médicos': 'bg-emerald-100 text-emerald-800 border-emerald-200',
            'Enfermeros': 'bg-blue-100 text-blue-800 border-blue-200',
            'Radioperadores': 'bg-indigo-100 text-indigo-800 border-indigo-200',
            'RRHH': 'bg-purple-100 text-purple-800 border-purple-200',
            'Administración': 'bg-slate-100 text-slate-800 border-slate-200',
        };
        const sectorClass = sectorBadges[emp.sector] || 'bg-slate-100 text-slate-700';

        tbody.innerHTML += `
            <tr class="hover:bg-slate-50/80 transition">
                <td class="py-3 px-4">
                    <span class="font-mono font-bold text-slate-800">${emp.document_number}</span>
                </td>
                <td class="py-3 px-4">
                    <div class="flex items-center gap-3">
                        <div class="w-8 h-8 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-bold text-xs uppercase overflow-hidden shrink-0">
                            ${emp.photo_path ? `<img src="${emp.photo_path}" class="w-full h-full object-cover">` : `${emp.first_name[0]}${emp.last_name[0]}`}
                        </div>
                        <div>
                            <button onclick="viewEmployeeDetail(${emp.id})" class="font-bold text-slate-800 hover:text-blue-600 transition text-left">
                                ${emp.last_name}, ${emp.first_name}
                            </button>
                            <span class="block text-[11px] text-slate-400">${emp.work_email || emp.personal_email || 'Sin correo'}</span>
                        </div>
                    </div>
                </td>
                <td class="py-3 px-4">
                    <span class="px-2 py-0.5 rounded text-[10px] font-bold border ${sectorClass}">${emp.sector || 'General'}</span>
                    <span class="block text-[11px] text-slate-500 font-semibold mt-0.5"><i class="fa-solid fa-location-dot text-slate-400 text-[10px] mr-1"></i>${emp.base_operativa || 'Base 1'}</span>
                </td>
                <td class="py-3 px-4">
                    <span class="font-semibold text-slate-700 block">${emp.job_title}</span>
                    <span class="text-[11px] text-slate-400">${emp.work_schedule || 'Guardia'}</span>
                </td>
                <td class="py-3 px-4 text-slate-600">
                    <span class="font-mono font-medium">${emp.professional_license_number || '--'}</span>
                    ${emp.professional_license_expiry ? `<span class="block text-[10px] text-slate-400">Vence: ${formatDate(emp.professional_license_expiry)}</span>` : ''}
                </td>
                <td class="py-3 px-4">
                    <span class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${statusClass}">
                        ${String(emp.status || '').toUpperCase()}
                    </span>
                </td>
                <td class="py-3 px-4 text-center">
                    <div class="flex items-center justify-center gap-1.5">
                        <button onclick="viewEmployeeDetail(${emp.id})" title="Ver Legajo Digital" class="p-1.5 text-blue-600 hover:bg-blue-50 rounded transition">
                            <i class="fa-solid fa-id-card"></i>
                        </button>
                        ${isOperator ? `
                        <button onclick="editEmployeeById(${emp.id})" title="Editar Personal" class="p-1.5 text-slate-600 hover:bg-slate-100 rounded transition">
                            <i class="fa-solid fa-pen"></i>
                        </button>
                        ` : ''}
                        ${isAdmin ? `
                        <button onclick="deleteEmployeeConfirm(${emp.id}, '${emp.first_name} ${emp.last_name}')" title="Eliminar Legajo" class="p-1.5 text-rose-500 hover:bg-rose-50 rounded transition">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `;
    });
}

// ----------------- EMPLOYEE DETAIL MODAL (LEGAJO 360°) -----------------

async function viewEmployeeDetail(employeeId) {
    try {
        const emp = await API.getEmployee(employeeId);
        currentEmployeeDetail = emp;

        document.getElementById('detail-full-name').textContent = `${emp.last_name}, ${emp.first_name}`;
        document.getElementById('detail-job-dept').textContent = `${emp.job_title} • ${emp.work_schedule || 'Guardia'}`;
        document.getElementById('detail-legajo-dni').textContent = `DNI: ${emp.document_number} • Legajo: ${emp.legajo || 'Sin informar'}`;
        document.getElementById('dg-condition').textContent = employmentConditionLabel(emp.employment_condition);
        document.getElementById('dg-legal-regime').textContent = emp.legal_regime ? `Ley ${emp.legal_regime}` : 'Sin informar';
        document.getElementById('dg-seniority').textContent = formatDate(emp.recognized_seniority_date);
        document.getElementById('dg-department').textContent = emp.department || 'Sin informar';
        document.getElementById('dg-lic-title').textContent = emp.sector === 'Choferes' ? 'Licencia de conducir' : 'Habilitación / Matrícula';

        document.getElementById('detail-sector-badge').textContent = emp.sector || 'Sector General';
        document.getElementById('detail-base-badge').textContent = emp.base_operativa || 'Base Operativa 1';
        syncEmployeeActivityDetail(emp);

        // Avatar
        const avatarImg = document.getElementById('detail-avatar');
        if (emp.photo_path) {
            avatarImg.src = emp.photo_path;
        } else {
            avatarImg.src = `https://ui-avatars.com/api/?name=${encodeURIComponent(emp.first_name + ' ' + emp.last_name)}&background=0284c7&color=fff&size=128`;
        }

        // Habilitación / Matrícula
        document.getElementById('dg-lic-num').textContent = emp.professional_license_number || 'No registrada';
        document.getElementById('dg-lic-cat').textContent = emp.professional_license_category || 'Sin categoría';
        document.getElementById('dg-lic-exp').textContent = formatDate(emp.professional_license_expiry);

        // Tab General
        document.getElementById('dg-birth').textContent = formatDate(emp.birth_date);
        document.getElementById('dg-gender').textContent = emp.gender || '--';
        document.getElementById('dg-civil').textContent = emp.marital_status || '--';
        document.getElementById('dg-nat').textContent = emp.nationality || '--';

        document.getElementById('dg-phone').textContent = emp.phone || '--';
        document.getElementById('dg-wemail').textContent = emp.work_email || '--';
        document.getElementById('dg-pemail').textContent = emp.personal_email || '--';
        document.getElementById('dg-address').textContent = `${emp.address || '--'}${emp.city ? ', ' + emp.city : ''}`;

        document.getElementById('dg-em-name').textContent = emp.emergency_contact_name || '--';
        document.getElementById('dg-em-phone').textContent = emp.emergency_contact_phone || '--';
        document.getElementById('dg-em-rel').textContent = emp.emergency_contact_relationship || '--';

        document.getElementById('dg-base').textContent = emp.base_operativa || '--';
        document.getElementById('dg-sector').textContent = emp.sector || '--';
        document.getElementById('dg-hire').textContent = formatDate(emp.hire_date);
        document.getElementById('dg-contract').textContent = emp.contract_type || '--';
        document.getElementById('dg-schedule').textContent = emp.work_schedule || '--';
        document.getElementById('dg-salary').textContent = `$ ${Number(emp.salary || 0).toLocaleString('es-AR', { minimumFractionDigits: 2 })}`;
        document.getElementById('dg-insurance').textContent = emp.health_insurance || '--';
        document.getElementById('dg-cbu').textContent = emp.bank_cbu || '--';
        document.getElementById('dg-notes').textContent = emp.notes || 'Sin observaciones.';

        await loadEmployeeDocumentsList(employeeId);
        await loadEmployeeLicensesList(employeeId);
        await loadEmployeeOvertimesList(employeeId);
        await loadEmployeeEventsList(employeeId);

        // Reset document generator container
        document.getElementById('gen-doc-result-container').classList.add('hidden');
        document.getElementById('gen-doc-custom-notes').value = '';

        switchDetailTab('tab-general');
        document.getElementById('employee-detail-modal').classList.remove('hidden');
    } catch (e) {
        showToast('Error cargando legajo', 'error');
    }
}

function closeEmployeeDetailModal() {
    document.getElementById('employee-detail-modal').classList.add('hidden');
    currentEmployeeDetail = null;
}

function switchDetailTab(tabId) {
    document.querySelectorAll('.detail-tab').forEach(b => b.classList.remove('active', 'border-blue-600', 'text-blue-600'));
    document.querySelectorAll('.detail-content').forEach(c => c.classList.add('hidden'));

    const btn = document.getElementById(`btn-${tabId}`);
    if (btn) btn.classList.add('active', 'border-blue-600', 'text-blue-600');

    const content = document.getElementById(tabId);
    if (content) content.classList.remove('hidden');
}

// Subir foto desde el avatar
async function uploadEmployeePhoto(event) {
    const file = event.target.files[0];
    if (!file || !currentEmployeeDetail) return;

    try {
        const res = await API.uploadPhoto(currentEmployeeDetail.id, file);
        document.getElementById('detail-avatar').src = res.photo_path;
        showToast('Foto actualizada con éxito', 'success');
        await loadEmployees();
    } catch (e) {
        showToast(e.message || 'Error al subir foto', 'error');
    }
}

// ----------------- LEGAJO DIGITAL / DOCUMENTOS -----------------

async function loadEmployeeDocumentsList(employeeId) {
    const container = document.getElementById('employee-documents-list');
    container.innerHTML = '<p class="text-xs text-slate-400 col-span-2">Cargando documentos...</p>';

    try {
        const docs = await API.getDocuments({ employee_id: employeeId });
        container.innerHTML = '';

        if (docs.length === 0) {
            container.innerHTML = `
                <div class="col-span-2 p-6 text-center text-slate-400 text-xs border border-dashed border-slate-200 rounded-xl">
                    <i class="fa-solid fa-folder-open text-2xl text-slate-300 mb-2 block"></i>
                    No hay documentos cargados en el legajo de este empleado.
                </div>
            `;
            return;
        }

        const user = API.getUser() || {};
        const canDelete = user.role === 'admin' || user.role === 'rrhh';

        docs.forEach(doc => {
            const sizeKb = Math.round(doc.file_size / 1024);
            const expiredBadge = doc.is_expired ?
                `<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-100 text-rose-700 border border-rose-200">VENCIDO</span>` :
                (doc.days_to_expire !== null && doc.days_to_expire <= 30 ?
                    `<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-700 border border-amber-200">Vence en ${doc.days_to_expire}d</span>` : '');

            container.innerHTML += `
                <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs hover:border-blue-300 transition">
                    <div class="flex items-center gap-3 min-w-0">
                        <div class="w-9 h-9 rounded-lg bg-blue-100 text-blue-700 flex items-center justify-center text-sm shrink-0">
                            <i class="fa-solid fa-file-lines"></i>
                        </div>
                        <div class="min-w-0">
                            <h5 class="font-bold text-slate-800 truncate">${doc.title}</h5>
                            <p class="text-[11px] text-slate-400 truncate">${doc.category} • ${sizeKb} KB</p>
                            ${expiredBadge}
                        </div>
                    </div>
                    <div class="flex items-center gap-1 shrink-0 ml-2">
                        <a href="${doc.file_path}" target="_blank" title="Ver" class="p-1.5 text-blue-600 hover:bg-blue-100 rounded transition">
                            <i class="fa-solid fa-eye"></i>
                        </a>
                        <a href="/api/documents/${doc.id}/download" title="Descargar" class="p-1.5 text-emerald-600 hover:bg-emerald-100 rounded transition">
                            <i class="fa-solid fa-download"></i>
                        </a>
                        ${canDelete ? `
                        <button onclick="deleteDocConfirm(${doc.id})" title="Eliminar" class="p-1.5 text-rose-500 hover:bg-rose-100 rounded transition">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                        ` : ''}
                    </div>
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500 col-span-2">Error al cargar documentos.</p>';
    }
}

function openUploadDocModal() {
    if (!currentEmployeeDetail) return;
    document.getElementById('upload-doc-form').reset();
    document.getElementById('upload-doc-modal').classList.remove('hidden');
}

function closeUploadDocModal() {
    document.getElementById('upload-doc-modal').classList.add('hidden');
}

async function saveUploadDocForm(event) {
    event.preventDefault();
    if (!currentEmployeeDetail) return;

    const fileInput = document.getElementById('doc-file');
    if (!fileInput.files[0]) {
        showToast('Debes seleccionar un archivo', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('employee_id', currentEmployeeDetail.id);
    formData.append('category', document.getElementById('doc-category').value);
    formData.append('title', document.getElementById('doc-title').value.trim());
    formData.append('issue_date', document.getElementById('doc-issue-date').value || '');
    formData.append('expiry_date', document.getElementById('doc-expiry-date').value || '');
    formData.append('file', fileInput.files[0]);

    try {
        await API.uploadDocument(formData);
        showToast('Documento subido y anexado al legajo con éxito', 'success');
        closeUploadDocModal();
        await loadEmployeeDocumentsList(currentEmployeeDetail.id);
    } catch (e) {
        showToast(e.message || 'Error al subir documento', 'error');
    }
}

async function deleteDocConfirm(docId) {
    if (!confirm('¿Estás seguro de eliminar este documento del legajo?')) return;
    try {
        await API.deleteDocument(docId);
        showToast('Documento eliminado', 'info');
        if (currentEmployeeDetail) {
            await loadEmployeeDocumentsList(currentEmployeeDetail.id);
        }
    } catch (e) {
        showToast('Error eliminando documento', 'error');
    }
}

// ----------------- LICENCIAS EN EL LEGAJO -----------------

async function loadEmployeeLicensesList(employeeId) {
    const container = document.getElementById('employee-licenses-list');
    container.innerHTML = '<p class="text-xs text-slate-400">Cargando licencias...</p>';

    try {
        const licenses = await API.getLicenses({ employee_id: employeeId });
        container.innerHTML = '';

        if (licenses.length === 0) {
            container.innerHTML = '<p class="text-xs text-slate-400 italic">No hay licencias registradas para este empleado.</p>';
            return;
        }

        licenses.forEach(lic => {
            container.innerHTML += `
                <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs">
                    <div>
                        <div class="flex items-center gap-2">
                            <span class="font-bold text-slate-800">${licenseTypeLabel(lic.license_type)}</span>
                            <span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-100 text-blue-700">${lic.status}</span>
                        </div>
                        <p class="text-[11px] text-slate-500 mt-0.5">
                            Del ${formatDate(lic.start_date)} al ${formatDate(lic.end_date)} (${lic.days_count} días)
                        </p>
                        ${lic.reason ? `<p class="text-[11px] text-slate-600 italic mt-0.5">${lic.reason}</p>` : ''}
                    </div>
                    ${lic.certificate_file ? `
                    <a href="${lic.certificate_file}" target="_blank" class="px-2.5 py-1 bg-amber-50 text-amber-700 border border-amber-200 rounded text-[11px] font-semibold flex items-center gap-1.5 hover:bg-amber-100 transition">
                        <i class="fa-solid fa-paperclip"></i>
                        <span>Certificado</span>
                    </a>
                    ` : ''}
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500">Error al cargar licencias.</p>';
    }
}

// ----------------- HORAS EXTRAS EN EL LEGAJO -----------------

async function loadEmployeeOvertimesList(employeeId) {
    const container = document.getElementById('employee-overtimes-list');
    container.innerHTML = '<p class="text-xs text-slate-400">Cargando horas extras...</p>';

    try {
        const overtimes = await API.getOvertimes({ employee_id: employeeId });
        container.innerHTML = '';

        if (overtimes.length === 0) {
            container.innerHTML = '<p class="text-xs text-slate-400 italic">No hay registros de horas extras para este empleado.</p>';
            return;
        }

        overtimes.forEach(ot => {
            container.innerHTML += `
                <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs">
                    <div>
                        <span class="font-bold text-slate-800">${formatDate(ot.date)}</span>
                        <span class="text-slate-500 ml-2">${ot.reason || 'Guardia / Servicio'}</span>
                    </div>
                    <div class="flex items-center gap-3">
                        <span class="font-bold text-blue-600">${ot.total_hours} hs</span>
                    </div>
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500">Error al cargar horas extras.</p>';
    }
}

// ----------------- EVENTOS EN EL LEGAJO -----------------

async function loadEmployeeEventsList(employeeId) {
    const container = document.getElementById('employee-events-list');
    container.innerHTML = '<p class="text-xs text-slate-400">Cargando eventos...</p>';

    try {
        const events = await API.getEvents({ employee_id: employeeId });
        container.innerHTML = '';

        if (events.length === 0) {
            container.innerHTML = '<p class="text-xs text-slate-400 italic">No hay eventos o novedades registradas.</p>';
            return;
        }

        events.forEach(ev => {
            container.innerHTML += `
                <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs space-y-1">
                    <div class="flex items-center justify-between">
                        <span class="font-bold text-slate-800">${ev.title}</span>
                        <span class="text-[11px] text-slate-400">${formatDate(ev.date)}</span>
                    </div>
                    <span class="inline-block px-2 py-0.5 rounded text-[10px] font-semibold bg-purple-100 text-purple-700">${ev.event_type}</span>
                    ${ev.description ? `<p class="text-slate-600 mt-1">${ev.description}</p>` : ''}
                    ${ev.attachment_path ? `
                    <div class="pt-1">
                        <a href="${ev.attachment_path}" target="_blank" class="text-blue-600 hover:underline font-semibold flex items-center gap-1">
                            <i class="fa-solid fa-paperclip"></i> Ver Acta / Comprobante
                        </a>
                    </div>
                    ` : ''}
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500">Error al cargar eventos.</p>';
    }
}

// ----------------- GENERADOR DE DOCUMENTOS CON GEMINI -----------------

async function generateDocumentForDetail(docType) {
    if (!currentEmployeeDetail) return;
    const notes = document.getElementById('gen-doc-custom-notes').value.trim();

    try {
        showToast('Generando documento...', 'info');
        const res = await API.generateDocument(docType, currentEmployeeDetail.id, notes);
        document.getElementById('gen-doc-result-container').classList.remove('hidden');
        document.getElementById('gen-doc-result-text').value = res.markdown_content;
        showToast('Documento generado con éxito', 'success');
    } catch (e) {
        showToast(e.message || 'Error al generar documento', 'error');
    }
}

function copyGeneratedDocText() {
    const textEl = document.getElementById('gen-doc-result-text');
    textEl.select();
    navigator.clipboard.writeText(textEl.value);
    showToast('¡Texto copiado al portapapeles!', 'success');
}

// ----------------- CREAR / EDITAR EMPLEADO -----------------

function openEmployeeModal(editData = null) {
    const form = document.getElementById('employee-form');
    form.reset();

    const titleEl = document.getElementById('employee-form-title');
    const idInput = document.getElementById('emp-id');

    if (editData) {
        titleEl.textContent = 'Editar Datos de Personal';
        idInput.value = editData.id;

        document.getElementById('emp-base').value = editData.base_operativa || 'Base Operativa 1';
        document.getElementById('emp-sector').value = editData.sector || 'Choferes';
        document.getElementById('emp-status').value = editData.status || 'Activo';

        document.getElementById('emp-lic-num').value = editData.professional_license_number || '';
        document.getElementById('emp-lic-cat').value = editData.professional_license_category || '';
        document.getElementById('emp-lic-exp').value = editData.professional_license_expiry || '';

        document.getElementById('emp-legajo').value = editData.legajo || '';
        document.getElementById('emp-dni').value = editData.document_number;
        document.getElementById('emp-lastname').value = editData.last_name;
        document.getElementById('emp-firstname').value = editData.first_name;
        document.getElementById('emp-birthdate').value = editData.birth_date || '';
        document.getElementById('emp-gender').value = editData.gender || 'Masculino';

        document.getElementById('emp-phone').value = editData.phone || '';
        document.getElementById('emp-pemail').value = editData.personal_email || '';
        document.getElementById('emp-address').value = editData.address || '';
        document.getElementById('emp-notes').value = editData.notes || '';
        document.getElementById('emp-department').value = editData.department || '';
        document.getElementById('emp-condition').value = editData.employment_condition || '';
        document.getElementById('emp-legal-regime').value = editData.legal_regime || '';
        document.getElementById('emp-seniority').value = editData.recognized_seniority_date || '';
        document.getElementById('emp-wemail').value = editData.work_email || '';
        document.getElementById('emp-jobtitle').value = editData.job_title;
        document.getElementById('emp-schedule').value = editData.work_schedule || 'Guardia 24x48 hs';
        document.getElementById('emp-hiredate').value = editData.hire_date || '';
        document.getElementById('emp-salary').value = editData.salary || 0;

        document.getElementById('emp-em-name').value = editData.emergency_contact_name || '';
        document.getElementById('emp-em-phone').value = editData.emergency_contact_phone || '';
        document.getElementById('emp-em-rel').value = editData.emergency_contact_relationship || '';
    } else {
        titleEl.textContent = 'Registrar nuevo agente';
        idInput.value = '';
    }

    updateEmployeeLicenseLabels();
    setEmployeeStatusColor(document.getElementById('emp-status'));
    document.getElementById('employee-form-modal').classList.remove('hidden');
}

function employmentConditionLabel(value) {
    return ({PLANTA_PERMANENTE: 'Planta permanente', BECADO: 'Becado',
        BECA_IRAB: 'Beca/IRAB (contingencia)', ART_48: 'Art. 48 (por guardia)'})[value] || 'Sin informar';
}

function updateEmployeeLicenseLabels() {
    const driver = document.getElementById('emp-sector').value === 'Choferes';
    document.getElementById('emp-lic-title').textContent = driver ? '2. Licencia de conducir' : '2. Habilitación / Matrícula';
    document.getElementById('emp-lic-number-label').textContent = driver ? 'N° de licencia de conducir' : 'N° de matrícula o habilitación';
    document.getElementById('emp-lic-expiry-label').textContent = driver ? 'Vencimiento de licencia de conducir' : 'Fecha de vencimiento';
}

function focusEmployeeSearch() {
    document.getElementById('employee-search-filter').focus();
}

function setEmployeeStatusColor(element, status = element.value) {
    element.classList.toggle('agent-status-active', status === 'Activo');
    element.classList.toggle('agent-status-inactive', status === 'Inactivo');
}

function syncEmployeeActivityDetail(employee) {
    const select = document.getElementById('detail-status-select');
    select.value = employee.status;
    setEmployeeStatusColor(select);
    const badge = document.getElementById('detail-status-badge');
    badge.textContent = employee.status.toUpperCase();
    setEmployeeStatusColor(badge, employee.status);
    for (const selector of ['#tab-licenses button', '#tab-overtime button', '#tab-events button']) {
        document.querySelectorAll(selector).forEach(button => {
            button.disabled = employee.status !== 'Activo';
            button.title = employee.status === 'Activo' ? '' : 'Agente INACTIVO: solo consulta del historial';
        });
    }
}

async function changeCurrentEmployeeStatus() {
    if (!currentEmployeeDetail) return;
    const select = document.getElementById('detail-status-select');
    const employee = currentEmployeeDetail;
    const previous = employee.status;
    select.disabled = true;
    try {
        const updated = await API.updateEmployee(employee.id, { status: select.value });
        allEmployeesCache = allEmployeesCache.map(item => item.id === updated.id ? updated : item);
        if (currentEmployeeDetail?.id === updated.id) {
            currentEmployeeDetail = updated;
            syncEmployeeActivityDetail(updated);
        }
        filterEmployeesTable();
        await loadDashboard();
        showToast(`Agente ${updated.status.toUpperCase()}. Historial conservado.`, 'success');
    } catch (error) {
        if (currentEmployeeDetail?.id === employee.id) {
            select.value = previous;
            setEmployeeStatusColor(select);
        }
        showToast(error.message || 'No se pudo cambiar el estado laboral', 'error');
    } finally {
        select.disabled = false;
    }
}

function currentEmployeeCanReceiveNovelties() {
    if (!currentEmployeeDetail) return false;
    if (currentEmployeeDetail.status === 'Activo') return true;
    showToast('El agente está INACTIVO. Solo se puede consultar su historial.', 'info');
    return false;
}

function closeEmployeeModal() {
    document.getElementById('employee-form-modal').classList.add('hidden');
}

function editCurrentEmployee() {
    if (!currentEmployeeDetail) return;
    const employee = currentEmployeeDetail;
    closeEmployeeDetailModal();
    openEmployeeModal(employee);
}

async function editEmployeeById(id) {
    try {
        const emp = await API.getEmployee(id);
        openEmployeeModal(emp);
    } catch (e) {
        showToast('Error cargando empleado', 'error');
    }
}

async function saveEmployeeForm(event) {
    event.preventDefault();

    const empId = document.getElementById('emp-id').value;
    const data = {
        legajo: document.getElementById('emp-legajo').value.trim() || null,
        document_number: document.getElementById('emp-dni').value.replace(/[.\s]/g, ''),
        base_operativa: document.getElementById('emp-base').value,
        sector: document.getElementById('emp-sector').value,
        status: document.getElementById('emp-status').value,

        professional_license_number: document.getElementById('emp-lic-num').value.trim() || null,
        professional_license_category: document.getElementById('emp-lic-cat').value.trim() || null,
        professional_license_expiry: document.getElementById('emp-lic-exp').value || null,

        last_name: document.getElementById('emp-lastname').value.trim(),
        first_name: document.getElementById('emp-firstname').value.trim(),
        birth_date: document.getElementById('emp-birthdate').value || null,
        gender: document.getElementById('emp-gender').value,

        phone: document.getElementById('emp-phone').value.trim() || null,
        personal_email: document.getElementById('emp-pemail').value.trim() || null,
        address: document.getElementById('emp-address').value.trim() || null,
        notes: document.getElementById('emp-notes').value.trim() || null,
        employment_condition: document.getElementById('emp-condition').value || null,
        legal_regime: document.getElementById('emp-legal-regime').value || null,
        recognized_seniority_date: document.getElementById('emp-seniority').value || null,
        work_email: document.getElementById('emp-wemail').value.trim() || null,
        job_title: document.getElementById('emp-jobtitle').value.trim(),
        department: document.getElementById('emp-department').value.trim(),
        hire_date: document.getElementById('emp-hiredate').value || null,
        work_schedule: document.getElementById('emp-schedule').value.trim(),
        salary: parseFloat(document.getElementById('emp-salary').value) || 0.0,

        emergency_contact_name: document.getElementById('emp-em-name').value.trim() || null,
        emergency_contact_phone: document.getElementById('emp-em-phone').value.trim() || null,
        emergency_contact_relationship: document.getElementById('emp-em-rel').value.trim() || null,
    };

    try {
        if (empId) {
            await API.updateEmployee(empId, data);
            showToast('Personal actualizado exitosamente', 'success');
        } else {
            await API.createEmployee(data);
            showToast('Personal registrado exitosamente en la nómina', 'success');
        }
        closeEmployeeModal();
        await loadEmployees();
        await loadDashboard();
    } catch (err) {
        showToast(err.message || 'Error guardando datos', 'error');
    }
}

async function deleteEmployeeConfirm(id, fullName) {
    if (!confirm(`¿Estás seguro de ELIMINAR definitivamente el legajo de "${fullName}" y todos sus documentos asociados? Esta acción no se puede deshacer.`)) {
        return;
    }
    try {
        await API.deleteEmployee(id);
        showToast('Legajo eliminado exitosamente', 'info');
        await loadEmployees();
        await loadDashboard();
    } catch (e) {
        showToast(e.message || 'Error al eliminar legajo', 'error');
    }
}

// ----------------- LICENCIAS / AUSENCIAS -----------------

async function loadLicenses() {
    const type = document.getElementById('license-filter-type').value;
    const status = document.getElementById('license-filter-status').value;
    const activeToday = document.getElementById('license-filter-active-today').checked;

    try {
        const licenses = await API.getLicenses({
            license_type: type,
            status: status,
            active_today: activeToday
        });

        const tbody = document.getElementById('licenses-table-body');
        tbody.innerHTML = '';

        if (licenses.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center py-8 text-slate-400 text-xs">No hay registros de licencias con los filtros seleccionados</td></tr>';
            return;
        }

        const user = API.getUser() || {};
        const isOperator = user.role !== 'viewer';

        licenses.forEach(lic => {
            const statusClass = lic.status === 'Aprobada' ? 'bg-emerald-50 text-emerald-700 border-emerald-200' :
                (lic.status === 'Pendiente' ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-rose-50 text-rose-700 border-rose-200');

            tbody.innerHTML += `
                <tr class="hover:bg-slate-50/80 transition">
                    <td class="py-3 px-4 font-semibold text-slate-800">
                        ${lic.employee_name}
                        <span class="block text-[11px] text-slate-400 font-mono">DNI ${lic.employee_dni || "Sin informar"}</span>
                    </td>
                    <td class="py-3 px-4 text-slate-700 font-medium">${licenseTypeLabel(lic.license_type)}</td>
                    <td class="py-3 px-4 text-slate-600">${formatDate(lic.start_date)} al ${formatDate(lic.end_date)}</td>
                    <td class="py-3 px-4 font-bold text-slate-700">${lic.days_count} d</td>
                    <td class="py-3 px-4 text-slate-600 italic max-w-xs truncate">${lic.reason || '--'}</td>
                    <td class="py-3 px-4">
                        ${lic.certificate_file ? `
                        <a href="${lic.certificate_file}" target="_blank" class="text-blue-600 hover:underline flex items-center gap-1 font-medium">
                            <i class="fa-solid fa-paperclip"></i> Ver
                        </a>
                        ` : '<span class="text-slate-400 text-[11px]">No adjunto</span>'}
                    </td>
                    <td class="py-3 px-4">
                        <span class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${statusClass}">${lic.status}</span>
                    </td>
                    <td class="py-3 px-4 text-center">
                        ${isOperator ? `
                        <button onclick="deleteLicenseConfirm(${lic.id})" class="p-1.5 text-rose-500 hover:bg-rose-50 rounded transition" title="Eliminar Licencia">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                        ` : '--'}
                    </td>
                </tr>
            `;
        });
    } catch (e) {
        showToast('Error cargando licencias', 'error');
    }
}

async function populateEmployeeSelect(selectId, selectedId = null) {
    const select = document.getElementById(selectId);
    select.replaceChildren(new Option('Cargando agentes...', ''));
    select.disabled = true;
    try {
        select.employeeOptions = await API.getEmployees({ status: 'Activo' });
        const search = document.getElementById(`${selectId}-search`);
        if (search) search.value = '';
        filterEmployeeSelect(selectId, '', selectedId);
    } catch (error) {
        select.replaceChildren(new Option('No se pudieron cargar los agentes', ''));
        showToast('Error cargando agentes. Cerrá y volvé a abrir el formulario.', 'error');
    } finally {
        select.disabled = false;
    }
}

function filterEmployeeSelect(selectId, query = '', selectedId = null) {
    const select = document.getElementById(selectId);
    const selection = selectedId === null ? select.value : String(selectedId);
    const needle = query.toLowerCase().trim();
    const dni = needle.replace(/[.\s]/g, '');
    select.replaceChildren(new Option('-- Seleccionar agente --', ''));
    for (const emp of select.employeeOptions || []) {
        const names = `${emp.last_name} ${emp.first_name}`.toLowerCase();
        if (needle && !names.includes(needle) && !`${emp.first_name} ${emp.last_name}`.toLowerCase().includes(needle)
            && !emp.document_number.includes(dni) && !(emp.legajo || '').toLowerCase().includes(needle)) continue;
        const option = new Option(`${emp.last_name}, ${emp.first_name} — DNI ${emp.document_number}`, String(emp.id));
        option.selected = option.value === selection;
        select.add(option);
    }
}

async function openLicenseModal(employee = null) {
    document.getElementById('license-form').reset();
    const locked = employee !== null;
    licenseFormEmployeeId = locked ? employee.id : null;
    document.getElementById('lic-employee-picker').classList.toggle('hidden', locked);
    document.getElementById('lic-fixed-employee-box').classList.toggle('hidden', !locked);
    const select = document.getElementById('lic-employee-id');
    select.required = !locked;
    if (locked) {
        const label = `${employee.last_name}, ${employee.first_name} — DNI ${employee.document_number}`;
        document.getElementById('lic-fixed-employee').textContent = label;
        select.replaceChildren(new Option(label, String(employee.id)));
        select.value = String(employee.id);
        select.disabled = true;
    } else {
        document.getElementById('lic-fixed-employee').textContent = '';
    }
    document.getElementById('license-form-modal').classList.remove('hidden');
    if (!locked) await populateEmployeeSelect('lic-employee-id');
}

function openLicenseModalForCurrent() {
    if (!currentEmployeeCanReceiveNovelties()) return;
    openLicenseModal(currentEmployeeDetail);
}

function closeLicenseModal() {
    document.getElementById('license-form-modal').classList.add('hidden');
    licenseFormEmployeeId = null;
}

async function saveLicenseForm(event) {
    event.preventDefault();
    const employeeId = licenseFormEmployeeId || document.getElementById('lic-employee-id').value;
    if (!employeeId) {
        showToast('Seleccioná un agente para registrar la licencia.', 'info');
        return;
    }
    const formData = new FormData();
    formData.append('employee_id', employeeId);
    formData.append('license_type', document.getElementById('lic-type').value);
    formData.append('start_date', document.getElementById('lic-start-date').value);
    formData.append('end_date', document.getElementById('lic-end-date').value);
    formData.append('reason', document.getElementById('lic-reason').value.trim());

    const certFile = document.getElementById('lic-certificate-file').files[0];
    if (certFile) formData.append('certificate_file', certFile);

    try {
        await API.createLicense(formData);
        showToast('Licencia registrada con éxito', 'success');
        closeLicenseModal();
        await loadLicenses();
        await loadDashboard();
        if (currentEmployeeDetail) {
            await loadEmployeeLicensesList(currentEmployeeDetail.id);
        }
    } catch (e) {
        showToast(e.message || 'Error al registrar licencia', 'error');
    }
}

async function deleteLicenseConfirm(id) {
    if (!confirm('¿Deseas eliminar este registro de licencia?')) return;
    try {
        await API.deleteLicense(id);
        showToast('Licencia eliminada', 'info');
        await loadLicenses();
        await loadDashboard();
    } catch (e) {
        showToast('Error eliminando licencia', 'error');
    }
}

// ----------------- HORAS EXTRAS -----------------

async function loadOvertime() {
    const period = document.getElementById('overtime-period-selector').value;

    try {
        const [overtimes, summary] = await Promise.all([
            API.getOvertimes({ period }),
            API.getOvertimeSummary(period)
        ]);

        document.getElementById('ot-sum-total').textContent = `${summary.total_period_hours} hs`;

        const tbody = document.getElementById('overtime-table-body');
        tbody.innerHTML = '';

        if (overtimes.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center py-8 text-slate-400 text-xs">No hay registros de horas extras para el período seleccionado</td></tr>';
            return;
        }

        const user = API.getUser() || {};
        const isOperator = user.role !== 'viewer';

        overtimes.forEach(ot => {
            const statusClass = ot.status === 'Liquidada' ? 'bg-purple-50 text-purple-700 border-purple-200' :
                (ot.status === 'Aprobada' ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-amber-50 text-amber-700 border-amber-200');

            tbody.innerHTML += `
                <tr class="hover:bg-slate-50/80 transition">
                    <td class="py-3 px-4 font-mono">${formatDate(ot.date)}</td>
                    <td class="py-3 px-4 font-bold text-slate-800">
                        ${ot.employee_name}
                        <span class="block text-[11px] text-slate-400 font-normal">(DNI ${ot.employee_dni || "Sin informar"})</span>
                    </td>
                    <td class="py-3 px-4 text-slate-600">${ot.employee_department}</td>
                    <td class="py-3 px-4 text-center font-extrabold text-blue-700">${ot.total_hours} hs</td>
                    <td class="py-3 px-4 text-slate-600 italic max-w-xs truncate">${ot.reason || '--'}</td>
                    <td class="py-3 px-4 text-center">
                        ${isOperator ? `
                        <button onclick="deleteOvertimeConfirm(${ot.id})" class="p-1.5 text-rose-500 hover:bg-rose-50 rounded transition" title="Eliminar">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                        ` : '--'}
                    </td>
                </tr>
            `;
        });
    } catch (e) {
        showToast('Error cargando horas extras', 'error');
    }
}

let otFormEmployeeId = null;
async function openOvertimeModal(employee = null) {
    document.getElementById('overtime-form').reset();
    document.getElementById('ot-date').value = new Date().toISOString().slice(0, 10);
    document.getElementById('overtime-form-modal').classList.remove('hidden');
    otFormEmployeeId = employee ? employee.id : null;
    const picker = document.getElementById('ot-employee-id');
    picker.disabled = !!employee;
    picker.required = !employee;
    document.getElementById('ot-employee-picker').classList.toggle('hidden', !!employee);
    document.getElementById('ot-fixed-employee-box').classList.toggle('hidden', !employee);
    document.getElementById('ot-fixed-employee').textContent = employee
        ? `${employee.last_name}, ${employee.first_name} — DNI ${employee.document_number}` : '';
    if (!employee) await populateEmployeeSelect('ot-employee-id');
}

function openOvertimeModalForCurrent() {
    if (!currentEmployeeCanReceiveNovelties()) return;
    openOvertimeModal(currentEmployeeDetail);
}

function closeOvertimeModal() {
    otFormEmployeeId = null;
    document.getElementById('overtime-form-modal').classList.add('hidden');
}

async function saveOvertimeForm(event) {
    event.preventDefault();
    const rawHours = document.getElementById('ot-hours').value.trim();
    const hours = Number(rawHours);
    if (!/^\d+(?:[.]\d+)?$/.test(rawHours) || !Number.isFinite(hours) || hours <= 0) {
        showToast('Ingresá una cantidad de horas válida, usando solo números', 'error');
        return;
    }


    const data = {
        employee_id: otFormEmployeeId || parseInt(document.getElementById('ot-employee-id').value),
        date: document.getElementById('ot-date').value,
        // Compatibility storage: generic hours occupy the first legacy bucket.
        hours_50: hours,
        hours_100: 0,
        reason: document.getElementById('ot-reason').value.trim() || null,
    };

    try {
        await API.createOvertime(data);
        showToast('Horas extras registradas correctamente', 'success');
        closeOvertimeModal();
        await loadOvertime();
        await loadDashboard();
        if (currentEmployeeDetail) {
            await loadEmployeeOvertimesList(currentEmployeeDetail.id);
        }
    } catch (e) {
        showToast(e.message || 'Error guardando horas extras', 'error');
    }
}

async function deleteOvertimeConfirm(id) {
    if (!confirm('¿Eliminar este registro de horas extras?')) return;
    try {
        await API.deleteOvertime(id);
        showToast('Registro eliminado', 'info');
        await loadOvertime();
        await loadDashboard();
    } catch (e) {
        showToast('Error al eliminar', 'error');
    }
}

// ----------------- EVENTOS & EPP -----------------

async function loadEvents() {
    const type = document.getElementById('event-type-filter').value;

    try {
        const events = await API.getEvents({ event_type: type });
        const container = document.getElementById('events-list-container');
        container.innerHTML = '';

        if (events.length === 0) {
            container.innerHTML = '<div class="p-8 text-center text-slate-400 text-xs">No hay eventos registrados</div>';
            return;
        }

        const user = API.getUser() || {};
        const isOperator = user.role !== 'viewer';

        events.forEach(ev => {
            const eventIcons = {
                'Entrega de EPP / Indumentaria': 'fa-vest text-amber-600 bg-amber-50',
                'Sanción / Apercibimiento': 'fa-triangle-exclamation text-rose-600 bg-rose-50',
                'Felicitación / Reconocimiento': 'fa-award text-emerald-600 bg-emerald-50',
                'Capacitación': 'fa-graduation-cap text-blue-600 bg-blue-50',
                'Accidente ART': 'fa-user-injured text-red-600 bg-red-50',
                'Evaluación de Desempeño': 'fa-chart-line text-indigo-600 bg-indigo-50',
            };
            const iconClass = eventIcons[ev.event_type] || 'fa-clipboard-list text-slate-600 bg-slate-100';

            container.innerHTML += `
                <div class="p-4 hover:bg-slate-50/70 transition flex items-start justify-between text-xs gap-4">
                    <div class="flex items-start gap-3">
                        <div class="w-10 h-10 rounded-xl flex items-center justify-center text-base ${iconClass} shrink-0">
                            <i class="fa-solid ${iconClass.split(' ')[0]}"></i>
                        </div>
                        <div>
                            <div class="flex items-center gap-2 flex-wrap">
                                <h4 class="font-bold text-slate-800 text-sm">${ev.title}</h4>
                                <span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-100 text-slate-700 border border-slate-200">${ev.event_type}</span>
                            </div>
                            <p class="text-[11px] text-blue-700 font-semibold mt-0.5">${ev.employee_name} <span class="text-slate-400 font-normal">(DNI ${ev.employee_dni || "Sin informar"})</span></p>
                            ${ev.description ? `<p class="text-slate-600 mt-1 max-w-2xl">${ev.description}</p>` : ''}
                            <div class="flex items-center gap-4 text-[11px] text-slate-400 mt-2">
                                <span><i class="fa-regular fa-calendar mr-1"></i> ${formatDate(ev.date)}</span>
                                <span><i class="fa-solid fa-user-pen mr-1"></i> Registrado por: ${ev.registered_by || 'RRHH'}</span>
                                ${ev.attachment_path ? `
                                <a href="${ev.attachment_path}" target="_blank" class="text-blue-600 hover:underline font-bold flex items-center gap-1">
                                    <i class="fa-solid fa-paperclip"></i> Acta / Archivo
                                </a>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                    ${isOperator ? `
                    <button onclick="deleteEventConfirm(${ev.id})" class="p-1.5 text-slate-400 hover:text-rose-500 rounded transition" title="Eliminar Evento">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                    ` : ''}
                </div>
            `;
        });
    } catch (e) {
        showToast('Error cargando eventos', 'error');
    }
}

let evFormEmployeeId = null;
async function openEventModal(employee = null) {
    document.getElementById('event-form').reset();
    document.getElementById('ev-date').value = new Date().toISOString().slice(0, 10);
    document.getElementById('event-form-modal').classList.remove('hidden');
    evFormEmployeeId = employee ? employee.id : null;
    const picker = document.getElementById('ev-employee-id');
    picker.disabled = !!employee;
    picker.required = !employee;
    document.getElementById('ev-employee-picker').classList.toggle('hidden', !!employee);
    document.getElementById('ev-fixed-employee-box').classList.toggle('hidden', !employee);
    document.getElementById('ev-fixed-employee').textContent = employee
        ? `${employee.last_name}, ${employee.first_name} — DNI ${employee.document_number}` : '';
    if (!employee) await populateEmployeeSelect('ev-employee-id');
}

function openEventModalForCurrent() {
    if (!currentEmployeeCanReceiveNovelties()) return;
    openEventModal(currentEmployeeDetail);
}

function closeEventModal() {
    evFormEmployeeId = null;
    document.getElementById('event-form-modal').classList.add('hidden');
}

async function saveEventForm(event) {
    event.preventDefault();

    const formData = new FormData();
    formData.append('employee_id', evFormEmployeeId || document.getElementById('ev-employee-id').value);
    formData.append('event_type', 'Evento');
    formData.append('title', document.getElementById('ev-title').value.trim());
    formData.append('date', document.getElementById('ev-date').value);
    formData.append('description', document.getElementById('ev-desc').value.trim());


    try {
        await API.createEvent(formData);
        showToast('Evento registrado exitosamente', 'success');
        closeEventModal();
        await loadEvents();
        if (currentEmployeeDetail) {
            await loadEmployeeEventsList(currentEmployeeDetail.id);
        }
    } catch (e) {
        showToast(e.message || 'Error guardando evento', 'error');
    }
}

async function deleteEventConfirm(id) {
    if (!confirm('¿Deseas eliminar este registro de evento?')) return;
    try {
        await API.deleteEvent(id);
        showToast('Evento eliminado', 'info');
        await loadEvents();
    } catch (e) {
        showToast('Error al eliminar', 'error');
    }
}

// ----------------- REPORTES & EXCEL -----------------

async function loadReportsView() {
    try {
        const expiring = await API.getExpiringDocs(60);
        const container = document.getElementById('reports-expiring-docs-list');
        container.innerHTML = '';

        if (expiring.length === 0) {
            container.innerHTML = '<p class="text-xs text-slate-400 py-3 italic">No hay documentos vencidos ni a punto de vencer en los próximos 60 días.</p>';
            return;
        }

        expiring.forEach(doc => {
            const badgeClass = doc.is_expired ? 'bg-rose-100 text-rose-800 border-rose-300' : 'bg-amber-100 text-amber-800 border-amber-300';
            const badgeText = doc.is_expired ? `VENCIDO (${Math.abs(doc.days_to_expire)} días atrás)` : `Vence en ${doc.days_to_expire} días`;

            container.innerHTML += `
                <div class="p-3 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs">
                    <div>
                        <span class="font-bold text-slate-800">${doc.title}</span>
                        <p class="text-[11px] text-slate-500">${doc.employee_name} (DNI ${doc.employee_dni || "Sin informar"}) • Categoría: ${doc.category}</p>
                    </div>
                    <div class="flex items-center gap-3">
                        <span class="px-2.5 py-0.5 rounded text-[11px] font-bold border ${badgeClass}">${badgeText}</span>
                        <a href="${doc.file_path}" target="_blank" class="p-1 text-blue-600 hover:text-blue-800" title="Ver archivo"><i class="fa-solid fa-eye"></i></a>
                    </div>
                </div>
            `;
        });
    } catch (e) {
        showToast('Error cargando reportes', 'error');
    }
}

function exportEmployeesExcel() {
    downloadProtectedUrl('/api/reports/excel/employees', 'nomina_personal.xlsx');
}

function exportOvertimeExcel() {
    const period = document.getElementById('overtime-period-selector')?.value || '';
    downloadProtectedUrl(`/api/reports/excel/overtime?period=${period}`, `horas_extras_${period}.xlsx`);
}

function exportLicensesExcel() {
    downloadProtectedUrl('/api/reports/excel/licenses', 'reporte_licencias.xlsx');
}

async function downloadProtectedUrl(url, fallbackFilename) {
    try {
        const blob = await API.request(url);
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = fallbackFilename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        showToast('Descarga iniciada exitosamente', 'success');
    } catch (e) {
        showToast('Error al descargar archivo Excel', 'error');
    }
}

// ----------------- ASISTENTE IA GEMINI -----------------

function toggleGeminiModal() {
    const modal = document.getElementById('gemini-chat-modal');
    modal.classList.toggle('hidden');
    if (!modal.classList.contains('hidden')) {
        document.getElementById('gemini-input-text').focus();
    }
}

async function checkGeminiStatus() {
    try {
        const status = await API.getAiStatus();
        const badge = document.getElementById('gemini-key-status-badge');
        if (badge) {
            if (status.configured) {
                badge.className = 'p-3 bg-purple-50 border border-purple-200 text-purple-900 rounded-xl flex items-center gap-2';
                badge.innerHTML = `<i class="fa-solid fa-circle-check text-purple-600 text-base"></i> Gemini AI activo (${status.model}). Clave configurada: <code>${status.masked_key}</code>`;
            } else {
                badge.className = 'p-3 bg-slate-100 border border-slate-200 text-slate-600 rounded-xl flex items-center gap-2';
                badge.innerHTML = `<i class="fa-solid fa-circle-info text-slate-400 text-base"></i> Sin clave configurada. Ingresa tu API Key para activar el asistente de inmediato.`;
            }
        }
    } catch (e) {
        // ignore
    }
}

async function saveGeminiConfig() {
    const key = document.getElementById('setting-gemini-key').value.trim();
    if (!key) {
        showToast('Ingresa una clave válida', 'error');
        return;
    }
    try {
        await API.saveAiConfig(key, 'gemini-1.5-flash');
        showToast('Clave de Gemini guardada exitosamente', 'success');
        document.getElementById('setting-gemini-key').value = '';
        await checkGeminiStatus();
    } catch (e) {
        showToast(e.message || 'Error guardando clave', 'error');
    }
}

async function sendQuickGeminiPrompt(promptText) {
    document.getElementById('gemini-input-text').value = promptText;
    await executeGeminiQuery(promptText);
}

async function handleGeminiSubmit(event) {
    event.preventDefault();
    const input = document.getElementById('gemini-input-text');
    const prompt = input.value.trim();
    if (!prompt) return;
    input.value = '';
    await executeGeminiQuery(prompt);
}

async function executeGeminiQuery(prompt) {
    const container = document.getElementById('gemini-messages-container');

    // Append user message
    container.innerHTML += `
        <div class="flex items-start justify-end gap-2.5">
            <div class="bg-purple-600 text-white rounded-2xl p-3 max-w-[85%] leading-relaxed">
                ${prompt}
            </div>
            <div class="w-7 h-7 rounded-lg bg-slate-800 text-white flex items-center justify-center shrink-0 text-xs">
                <i class="fa-solid fa-user"></i>
            </div>
        </div>
    `;

    // Append loading placeholder
    const loadingId = `loading-${Date.now()}`;
    container.innerHTML += `
        <div id="${loadingId}" class="flex items-start gap-2.5">
            <div class="w-7 h-7 rounded-lg bg-purple-600 text-white flex items-center justify-center shrink-0 text-xs">
                <i class="fa-solid fa-robot"></i>
            </div>
            <div class="bg-slate-100 rounded-2xl p-3 text-slate-500 max-w-[85%] flex items-center gap-2">
                <i class="fa-solid fa-spinner fa-spin text-purple-600"></i> Consultando a Gemini...
            </div>
        </div>
    `;
    container.scrollTop = container.scrollHeight;

    try {
        const res = await API.chatWithAi(prompt, geminiChatHistory);
        document.getElementById(loadingId)?.remove();

        geminiChatHistory.push({ role: 'user', content: prompt });
        geminiChatHistory.push({ role: 'model', content: res.response });

        // Simple markdown formatter
        let formatted = res.response
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n\n/g, '<br><br>')
            .replace(/\n/g, '<br>');

        container.innerHTML += `
            <div class="flex items-start gap-2.5">
                <div class="w-7 h-7 rounded-lg bg-purple-600 text-white flex items-center justify-center shrink-0 text-xs">
                    <i class="fa-solid fa-robot"></i>
                </div>
                <div class="bg-slate-100 rounded-2xl p-3 text-slate-800 max-w-[85%] leading-relaxed border border-slate-200">
                    ${formatted}
                </div>
            </div>
        `;
    } catch (e) {
        document.getElementById(loadingId)?.remove();
        container.innerHTML += `
            <div class="flex items-start gap-2.5">
                <div class="w-7 h-7 rounded-lg bg-rose-600 text-white flex items-center justify-center shrink-0 text-xs">
                    <i class="fa-solid fa-circle-exclamation"></i>
                </div>
                <div class="bg-rose-50 border border-rose-200 rounded-2xl p-3 text-rose-700 max-w-[85%]">
                    ${e.message || 'Error al comunicarse con Gemini'}
                </div>
            </div>
        `;
    }
    container.scrollTop = container.scrollHeight;
}

// ----------------- CONFIGURACIÓN, DRIVE & BACKUPS -----------------

async function checkDriveHeaderStatus() {
    try {
        const config = await API.getBackupConfig();
        const driveHeaderPill = document.getElementById('drive-header-pill');
        const driveStatusText = document.getElementById('drive-status-text');

        if (config.custom_drive_path && config.custom_drive_valid) {
            driveHeaderPill.className = "flex items-center gap-2 px-3 py-1.5 bg-emerald-50 text-emerald-700 border border-emerald-300 rounded-full text-xs font-semibold hover:bg-emerald-100 transition";
            driveStatusText.textContent = "Google Drive Sincronizado";
        } else if (config.custom_drive_path && !config.custom_drive_valid) {
            driveHeaderPill.className = "flex items-center gap-2 px-3 py-1.5 bg-amber-50 text-amber-700 border border-amber-300 rounded-full text-xs font-semibold hover:bg-amber-100 transition";
            driveStatusText.textContent = "Ruta Drive no accesible";
        } else {
            driveHeaderPill.className = "flex items-center gap-2 px-3 py-1.5 bg-slate-100 text-slate-600 border border-slate-300 rounded-full text-xs font-medium hover:bg-slate-200 transition";
            driveStatusText.textContent = "Configurar Google Drive";
        }
    } catch (e) {
        // ignore
    }
}

async function loadSettingsView() {
    try {
        const config = await API.getBackupConfig();
        document.getElementById('setting-drive-path').value = config.custom_drive_path || '';

        const badge = document.getElementById('drive-path-status-badge');
        if (config.custom_drive_path && config.custom_drive_valid) {
            badge.className = 'p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl text-xs flex items-center gap-2';
            badge.innerHTML = `<i class="fa-solid fa-circle-check text-emerald-600 text-base"></i> Carpeta activa. Cada backup se enviará a tu Google Drive.`;
        } else if (config.custom_drive_path && !config.custom_drive_valid) {
            badge.className = 'p-3 bg-amber-50 border border-amber-200 text-amber-800 rounded-xl text-xs flex items-center gap-2';
            badge.innerHTML = `<i class="fa-solid fa-triangle-exclamation text-amber-600 text-base"></i> La ruta no se encuentra disponible actualmente en esta máquina.`;
        } else {
            badge.className = 'p-3 bg-slate-100 border border-slate-200 text-slate-600 rounded-xl text-xs flex items-center gap-2';
            badge.innerHTML = `<i class="fa-solid fa-circle-info text-blue-500 text-base"></i> Sin carpeta de Google Drive configurada en esta máquina.`;
        }

        await checkGeminiStatus();
        await loadBackupsList();
        await loadUsersAdminList();
    } catch (e) {
        showToast('Error cargando configuración', 'error');
    }
}

async function saveDriveConfig() {
    const path = document.getElementById('setting-drive-path').value.trim();
    try {
        await API.saveBackupConfig(path);
        showToast('Ruta de Google Drive guardada con éxito', 'success');
        await loadSettingsView();
        await checkDriveHeaderStatus();
    } catch (e) {
        showToast(e.message || 'Error guardando ruta', 'error');
    }
}

async function triggerFullBackup() {
    const btn = document.getElementById('btn-create-backup');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generando Backup...';
    }

    try {
        const res = await API.createBackup();
        let msg = `¡Copia de seguridad generada! (${res.size_mb} MB)`;
        if (res.copied_to_drive) {
            msg += ' y sincronizada en Google Drive.';
        }
        showToast(msg, 'success');
        await loadBackupsList();
        await checkDriveHeaderStatus();
    } catch (e) {
        showToast(e.message || 'Error creando copia', 'error');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-shield-cat"></i> <span>Crear Backup Ahora</span>';
        }
    }
}

async function triggerQuickBackup() {
    await triggerFullBackup();
}

async function loadBackupsList() {
    const container = document.getElementById('backups-history-list');
    container.innerHTML = '<p class="text-xs text-slate-400 py-3">Cargando copias...</p>';

    try {
        const list = await API.getBackupsList();
        container.innerHTML = '';

        if (list.length === 0) {
            container.innerHTML = '<p class="text-xs text-slate-400 py-3 italic">Aún no se han generado copias de seguridad.</p>';
            return;
        }

        list.forEach(b => {
            const locBadge = b.location === 'Google Drive / Nube' ?
                '<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800"><i class="fa-brands fa-google-drive mr-1"></i> Drive</span>' :
                '<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-100 text-blue-800">Local</span>';

            container.innerHTML += `
                <div class="py-2.5 flex items-center justify-between text-xs">
                    <div class="flex items-center gap-3">
                        <i class="fa-solid fa-file-zipper text-blue-600 text-base"></i>
                        <div>
                            <p class="font-bold text-slate-800">${b.filename}</p>
                            <p class="text-[11px] text-slate-400">${b.created_at} • ${b.size_mb} MB</p>
                        </div>
                    </div>
                    <div class="flex items-center gap-2">
                        ${locBadge}
                        <a href="/api/backup/download/${b.filename}" class="px-2.5 py-1 bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-600 rounded text-xs font-semibold transition" title="Descargar ZIP">
                            <i class="fa-solid fa-download"></i>
                        </a>
                    </div>
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500 py-2">Error al cargar historial.</p>';
    }
}

// ----------------- USUARIOS Y ROLES DE SECTORES -----------------

async function loadUsersAdminList() {
    const container = document.getElementById('users-admin-list');
    const user = API.getUser() || {};

    if (user.role !== 'admin') {
        container.innerHTML = '<p class="text-xs text-slate-400 italic">Solo administradores pueden gestionar usuarios.</p>';
        return;
    }

    try {
        const users = await API.getUsers();
        container.innerHTML = '';

        users.forEach(u => {
            const roleBadges = {
                admin: 'bg-purple-100 text-purple-800',
                rrhh: 'bg-blue-100 text-blue-800',
                choferes: 'bg-amber-100 text-amber-800',
                medicos: 'bg-emerald-100 text-emerald-800',
                enfermeros: 'bg-cyan-100 text-cyan-800',
                radioperadores: 'bg-indigo-100 text-indigo-800',
                administracion: 'bg-slate-100 text-slate-800',
                viewer: 'bg-slate-100 text-slate-600',
            };
            const roleBadge = roleBadges[u.role] || 'bg-slate-100 text-slate-700';

            container.innerHTML += `
                <div class="p-2.5 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs">
                    <div>
                        <p class="font-bold text-slate-800">${u.full_name} <span class="text-slate-400 font-normal">(@${u.username})</span></p>
                        <div class="flex items-center gap-2 mt-0.5">
                            <span class="px-2 py-0.5 rounded text-[10px] font-semibold ${roleBadge}">${u.role}</span>
                            <span class="text-[10px] text-slate-400">${u.base_operativa || 'Todas'}</span>
                        </div>
                    </div>
                    ${u.id !== user.id ? `
                    <button onclick="deleteUserConfirm(${u.id}, '${u.username}')" class="text-slate-400 hover:text-rose-500 p-1" title="Eliminar">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                    ` : '<span class="text-[10px] text-slate-400">(Tú)</span>'}
                </div>
            `;
        });
    } catch (e) {
        container.innerHTML = '<p class="text-xs text-rose-500">Error al cargar usuarios.</p>';
    }
}

function openUserModal() {
    document.getElementById('user-form').reset();
    document.getElementById('user-form-modal').classList.remove('hidden');
}

function closeUserModal() {
    document.getElementById('user-form-modal').classList.add('hidden');
}

async function saveUserForm(event) {
    event.preventDefault();

    const data = {
        full_name: document.getElementById('usr-fullname').value.trim(),
        username: document.getElementById('usr-username').value.trim(),
        password: document.getElementById('usr-password').value,
        role: document.getElementById('usr-role').value,
        sector: document.getElementById('usr-role').value.toUpperCase(),
        base_operativa: document.getElementById('usr-base').value,
        is_active: true,
    };

    try {
        await API.createUser(data);
        showToast('Usuario creado con éxito', 'success');
        closeUserModal();
        await loadUsersAdminList();
    } catch (e) {
        showToast(e.message || 'Error al crear usuario', 'error');
    }
}

async function deleteUserConfirm(userId, username) {
    if (!confirm(`¿Eliminar al usuario @${username}?`)) return;
    try {
        await API.deleteUser(userId);
        showToast('Usuario eliminado', 'info');
        await loadUsersAdminList();
    } catch (e) {
        showToast(e.message || 'Error eliminando usuario', 'error');
    }
}

// ----------------- GLOBAL SEARCH -----------------

async function handleGlobalSearch(event) {
    const q = event.target.value.trim();
    if (event.key === 'Enter') {
        document.getElementById('employee-search-filter').value = q;
        await navigateTo('employees');
    }
}

// ----------------- UTILS -----------------

function licenseTypeLabel(type) {
    return ({ 'Vacaciones': 'Licencia Anual', 'Médica / Enfermedad': 'Licencia Médica',
        'STRESS': 'Licencia STRESS' })[type] || type;
}

function formatDate(dateStr) {
    if (!dateStr) return '--';
    try {
        const parts = dateStr.split('-');
        if (parts.length === 3) {
            return `${parts[2]}/${parts[1]}/${parts[0]}`;
        }
        return dateStr;
    } catch {
        return dateStr;
    }
}

