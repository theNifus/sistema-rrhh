// Global settings and current-session authorization controls.
let companyDisplayName = 'RRHH Operativo';
let operatingBases = [];
let configurationSectors = [];
let editingUser = null;
let administrationUsers = [];
let permissionFingerprint = null;
function escapeHtml(value) {
    const node = document.createElement('span'); node.textContent = String(value ?? ''); return node.innerHTML.replaceAll('"', '&quot;').replaceAll("'", '&#39;');
}
function sectorPermission(sector, user = API.getUser() || {}) {
    if (user.role === 'admin') return 'editar';
    if (user.sector_permissions !== null && user.sector_permissions !== undefined) return user.sector_permissions[sector] || 'oculto';
    if (['rrhh', 'operator'].includes(user.role)) return 'editar';
    if (['viewer', 'administracion'].includes(user.role)) return 'lectura';
    const own = {choferes:'Choferes',medicos:'Médicos',enfermeros:'Enfermeros',radioperadores:'Radioperadores'}[user.role] || user.sector;
    return sector === own ? 'editar' : 'oculto';
}
function canEditSector(sector) {
    if (sector) return sectorPermission(sector) === 'editar';
    const user = API.getUser() || {};
    if (user.role === 'admin') return true;
    if (user.sector_permissions != null) return Object.values(user.sector_permissions).includes('editar');
    return !['viewer','administracion'].includes(user.role) && !!user.role;
}
let permissionGeneration = 0;
let permissionRefreshPromise = null;
function clearSensitiveUI() {
    permissionGeneration++;
    if (typeof resetForumState === 'function') resetForumState();
    allEmployeesCache = []; geminiChatHistory = []; currentEmployeeDetail = null;
    administrationUsers = []; editingUser = null;
    licenseFormEmployeeId = null; otFormEmployeeId = null;
    document.querySelectorAll('.view-panel tbody, #events-list, #toast-container, #employee-documents-list, #employee-licenses-list, #employee-overtimes-list, #employee-events-list, #reports-expiring-docs-list, #dashboard-licenses-alert-list, #dashboard-sectors-container, #dashboard-absent-list, #dashboard-birthdays-list, #users-admin-list, #backups-history-list, #configuration-options, #configuration-profile, #gemini-key-status-badge, #drive-path-status-badge').forEach(el => el.replaceChildren());
    document.querySelectorAll('[id^="stat-"], [id^="ot-sum-"], #badge-absent-count, #badge-birthdays-count').forEach(el => el.textContent = '—');
    document.getElementById('dashboard-licenses-alert-box')?.classList.add('hidden');
    document.getElementById('drive-status-text').textContent = 'Configuración';
    document.getElementById('automatic-backup-status')?.replaceChildren();
    document.querySelectorAll('select').forEach(el => {
        if (el.employeeOptions) { el.employeeOptions = []; el.replaceChildren(new Option('-- Seleccionar agente --', '')); }
    });
    document.querySelectorAll('img[data-object-url]').forEach(img => { URL.revokeObjectURL(img.dataset.objectUrl); delete img.dataset.objectUrl; img.removeAttribute('src'); });
    document.querySelectorAll('img[data-protected-src]').forEach(img => { delete img.dataset.protectedSrc; img.removeAttribute('src'); });
    document.querySelectorAll('[id$="-modal"]').forEach(el => { if (el.id !== 'login-modal') { el.classList.add('hidden'); el.querySelectorAll('form').forEach(form => form.reset()); } });
    document.querySelectorAll('#employee-detail-modal [id^="dg-"], #employee-detail-modal [id^="detail-"]').forEach(el => { if (!el.children.length && el.tagName !== 'IMG' && el.tagName !== 'SELECT') el.textContent = ''; });
    document.getElementById('detail-avatar')?.removeAttribute('src');
    document.getElementById('gen-doc-result-container')?.classList.add('hidden');
    for (const id of ['setting-drive-path','setting-gemini-key','gen-doc-result-text','gemini-input-text']) { const el = document.getElementById(id); if (el) el.value = ''; }
    const messages = document.getElementById('gemini-messages-container');
    if (messages) { const greeting = document.createElement('p'); greeting.className = 'p-3 bg-slate-100 rounded-xl'; greeting.textContent = 'Asistente de RRHH. Podés consultar los datos habilitados para tu usuario.'; messages.replaceChildren(greeting); }
}
async function refreshCurrentPermissions() {
    if (permissionRefreshPromise) return permissionRefreshPromise;
    const token = API.getToken();
    if (!token) return false;
    permissionRefreshPromise = (async () => {
        const me = await API.getMe();
        if (API.getToken() !== token) return false;
        const fingerprint = JSON.stringify([me.id, me.role, me.sector, me.base_operativa, me.sector_permissions]);
        const changed = permissionFingerprint !== fingerprint;
        API.setSession(token, me);
        if (changed) { clearSensitiveUI(); permissionFingerprint = fingerprint; }
        setAuthenticatedState(me);
        return changed;
    })();
    try { return await permissionRefreshPromise; } finally { permissionRefreshPromise = null; }
}
let permissionPollRunning = false;
async function checkPermissionsInBackground() {
    if (permissionPollRunning || !API.getToken() || document.visibilityState === 'hidden') return;
    permissionPollRunning = true;
    try { if (await refreshCurrentPermissions()) await reloadCurrentView(); }
    catch (_) { /* API handles expired sessions; connectivity retries on next check. */ }
    finally { permissionPollRunning = false; }
}
window.addEventListener('focus', checkPermissionsInBackground);
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') checkPermissionsInBackground(); });
setInterval(checkPermissionsInBackground, 15000);

function renderAutomaticBackupStatus(status) {
    const container = document.getElementById('automatic-backup-status');
    if (!container) return;
    container.replaceChildren();
    const title = document.createElement('p'); title.className = 'font-bold text-slate-800';
    title.textContent = status?.enabled ? 'Respaldo automático · Cada 1 hora' : 'Estado de respaldo no disponible';
    container.append(title);
    if (!status) return;
    const description = document.createElement('p'); description.className = 'text-slate-600';
    description.textContent = `Se realiza mientras el servidor está encendido, aunque cierres el navegador. Se conservan las últimas ${status.retention} copias automáticas.`;
    container.append(description);
    const dateLabel = value => {
        if (!value) return 'Pendiente';
        const date = new Date(value);
        return Number.isNaN(date.getTime()) ? 'Pendiente' : date.toLocaleString('es-AR', {dateStyle:'short', timeStyle:'short'});
    };
    for (const [label,value] of [['Última copia correcta',status.last_success],['Próxima copia',status.next_run]]) {
        const line = document.createElement('p'); line.textContent = `${label}: ${dateLabel(value)}`; container.append(line);
    }
    for (const [message,prefix] of [[status.last_error,'Error de respaldo'],[status.drive_error,'Copia a Drive pendiente']]) {
        if (!message) continue;
        const line = document.createElement('p'); line.className = 'text-rose-700 font-semibold'; line.textContent = `${prefix}: ${message}`; container.append(line);
    }
    if (status.drive_pending && !status.drive_error) {
        const line = document.createElement('p'); line.className = 'text-amber-700'; line.textContent = 'La copia local está guardada. Se reintentará enviarla a la carpeta de Drive.'; container.append(line);
    }
}
let automaticBackupInfoLoading = false;
async function refreshAutomaticBackupInfo() {
    if (automaticBackupInfoLoading || API.getUser()?.role !== 'admin' || currentView !== 'settings' || document.visibilityState === 'hidden') return;
    automaticBackupInfoLoading = true;
    const generation = permissionGeneration;
    try {
        const config = await API.getBackupConfig();
        if (generation !== permissionGeneration) return;
        renderAutomaticBackupStatus(config.automatic);
        await loadBackupsList();
    } catch (_) { /* Preserve the last known state until the next refresh. */ }
    finally { automaticBackupInfoLoading = false; }
}
setInterval(refreshAutomaticBackupInfo, 60000);
async function applyAppearance() {
    try {
        const appearance = await API.request('/api/configuration/appearance');
        companyDisplayName = appearance.company_name || 'RRHH Operativo';
        document.getElementById('company-title').textContent = companyDisplayName;
        document.title = companyDisplayName;
        document.documentElement.dataset.theme = appearance.theme || 'azul';
        document.querySelectorAll('.company-logo').forEach(el => el.src = appearance.logo_url || '/static/images/default-logo.png');
    } catch (_) { /* Default appearance remains available while offline. */ }
}
function populateBaseSelect(id, current = '') {
    const select = document.getElementById(id); if (!select) return;
    const all = id !== 'emp-base';
    select.replaceChildren(...(all ? [new Option(id === 'usr-base' ? 'Todas las Bases' : 'Todas las Bases', id === 'usr-base' ? 'Todas' : '')] : []));
    operatingBases.filter(b => b.active || b.name === current || id === 'employee-base-filter').forEach(b => select.add(new Option(b.name + (!b.active ? ' (inactiva)' : ''), b.name)));
    if (current && !Array.from(select.options).some(o => o.value === current)) select.add(new Option(current + ' (histórica)', current));
    if (current) select.value = current;
}
async function loadOperatingBases() {
    const renderGeneration = permissionGeneration;
    try {
        const bases = await API.request('/api/configuration/bases');
        if (renderGeneration !== permissionGeneration) return;
        operatingBases = bases;
        for (const id of ['employee-base-filter','emp-base','usr-base']) populateBaseSelect(id, document.getElementById(id)?.value || '');
    } catch (e) { showToast('No se pudieron cargar las bases operativas', 'error'); }
}
const appearancePalettes = [
    {id:'azul', name:'Azul', colors:['#0f172a','#2563eb','#eff6ff']},
    {id:'verde', name:'Verde', colors:['#062f2a','#047857','#ecfdf5']},
    {id:'violeta', name:'Violeta', colors:['#24133f','#7c3aed','#f5f3ff']},
    {id:'gris', name:'Gris', colors:['#20252d','#475569','#f1f5f9']},
    {id:'claro', name:'Claro', colors:['#f8fafc','#0369a1','#f0f9ff']},
];
function updateThemeButtons() {
    const selected = document.documentElement.dataset.theme || 'azul';
    document.querySelectorAll('[data-theme-choice]').forEach(button => {
        const active = button.dataset.themeChoice === selected;
        button.setAttribute('aria-pressed', String(active));
        button.classList.toggle('selected', active);
    });
}
async function renderConfiguration() {
    const renderGeneration = permissionGeneration;
    const user = API.getUser() || {};
    document.getElementById('configuration-profile').textContent = `${user.full_name} · @${user.username} · ${user.role === 'admin' ? 'Administrador' : 'Permisos por sector: ' + (user.sector_permissions == null ? 'según rol actual' : Object.entries(user.sector_permissions).map(([s,p]) => `${s}: ${p}`).join(', ') || 'sin acceso a datos')}`;
    if (user.role !== 'admin') return;
    await loadOperatingBases();
    if (renderGeneration !== permissionGeneration) return;
    const host = document.getElementById('configuration-options');
    host.innerHTML = `
        <section class="settings-card">
            <div class="settings-card-heading"><div class="settings-icon"><i class="fa-solid fa-palette" aria-hidden="true"></i></div><div><h3>Apariencia global</h3><p>Personalizá la identidad visual de tu organización.</p></div></div>
            <div class="settings-card-body">
                <form onsubmit="saveCompanyName(event)" class="mb-6">
                    <label for="configuration-company-name" class="settings-section-label">Nombre de la empresa</label>
                    <div class="flex gap-3 mt-2"><input id="configuration-company-name" type="text" required maxlength="100" class="form-input flex-1 min-w-0" placeholder="Nombre de tu empresa"><button type="submit" class="configuration-button">Guardar nombre</button></div>
                    <p class="settings-hint mt-2">Se muestra como título de la aplicación para todos los usuarios.</p>
                </form>
                <div class="settings-section-label">Estilo de la aplicación</div>
                <p class="settings-hint">Elegí una paleta. El cambio se guarda automáticamente.</p>
                <div id="appearance-palettes" class="appearance-palettes" role="group" aria-label="Paletas de colores"></div>
                <div class="company-logo-settings">
                    <div class="company-logo-preview"><img id="configuration-logo-preview" class="company-logo" alt="Logo actual de la empresa"></div>
                    <div class="company-logo-actions"><h4>Logo de la empresa</h4><p class="settings-hint">PNG, JPG o WebP · Hasta 2 MB</p><div class="settings-actions"><label for="configuration-logo" class="settings-secondary-button cursor-pointer"><i class="fa-solid fa-arrow-up-from-bracket" aria-hidden="true"></i> Subir logo</label><input id="configuration-logo" type="file" class="sr-only" accept="image/png,image/jpeg,image/webp" onchange="saveCompanyLogo(this)"><button type="button" onclick="resetCompanyLogo()" class="settings-text-button">Restablecer logo</button></div></div>
                </div>
            </div>
        </section>
        <section class="settings-card">
            <div class="settings-card-heading bases-card-heading"><div class="settings-heading-content"><div class="settings-icon"><i class="fa-solid fa-location-dot" aria-hidden="true"></i></div><div><h3>Bases operativas</h3><p>Consultá la información de cada base.</p></div></div><button type="button" onclick="openOperatingBaseModal()" class="configuration-button"><i class="fa-solid fa-plus" aria-hidden="true"></i> Agregar base</button></div>
            <div id="operating-bases-list" class="operating-bases-list"></div>
        </section>`;
    document.getElementById('configuration-company-name').value = companyDisplayName;
    const palettes = document.getElementById('appearance-palettes');
    appearancePalettes.forEach(palette => {
        const button = document.createElement('button'); button.type = 'button'; button.className = 'theme-palette'; button.dataset.themeChoice = palette.id;
        button.setAttribute('aria-label', `Estilo ${palette.name}`);
        const swatches = document.createElement('span'); swatches.className = 'theme-palette-swatches'; swatches.setAttribute('aria-hidden','true');
        palette.colors.forEach(color => { const swatch = document.createElement('span'); swatch.style.backgroundColor = color; swatches.append(swatch); });
        const title = document.createElement('span'); title.className = 'theme-palette-label'; title.textContent = palette.name;
        const check = document.createElement('i'); check.className = 'fa-solid fa-circle-check theme-palette-check'; check.setAttribute('aria-hidden','true');
        button.append(swatches,title,check); button.onclick = () => saveTheme(palette.id); palettes.append(button);
    });
    updateThemeButtons();
    document.getElementById('configuration-logo-preview').src = document.querySelector('.company-logo').src;
    const list = document.getElementById('operating-bases-list');
    if (!operatingBases.length) { const empty = document.createElement('p'); empty.className = 'settings-empty'; empty.textContent = 'Todavía no hay bases. Agregá la primera para comenzar.'; list.append(empty); }
    operatingBases.forEach(base => {
        const row = document.createElement('div'); row.className = 'operating-base-row';
        const info = document.createElement('div'); info.className = 'operating-base-info';
        const link = document.createElement('button'); link.type = 'button'; link.className = 'operating-base-link'; link.textContent = base.name; link.onclick = () => openOperatingBaseModal(base.id);
        const location = document.createElement('p'); location.className = 'operating-base-location'; location.textContent = base.location || 'Sin ubicación informada';
        info.append(link,location);
        const actions = document.createElement('div'); actions.className = 'operating-base-actions';
        const modify = document.createElement('button'); modify.type = 'button'; modify.className = 'settings-secondary-button'; modify.textContent = 'Modificar'; modify.setAttribute('aria-label', `Modificar base ${base.name}`); modify.onclick = () => openOperatingBaseModal(base.id, true);
        const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'settings-delete-button'; remove.textContent = 'Eliminar'; remove.setAttribute('aria-label', `Eliminar base ${base.name}`); remove.onclick = () => deleteOperatingBase(base.id);
        actions.append(modify,remove); row.append(info,actions); list.append(row);
    });
}
async function settingsAction(action, message) { try { await action(); showToast(message, 'success'); } catch(e) { showToast(e.message || 'No se pudo guardar la configuración', 'error'); } }
async function saveCompanyName(event) {
    event.preventDefault();
    const name = document.getElementById('configuration-company-name').value.trim();
    if (!name) { showToast('Ingresá el nombre de la empresa', 'error'); return; }
    const button = event.target.querySelector('button'); button.disabled = true;
    try { await settingsAction(async () => {
        await API.request('/api/configuration/appearance', {method:'PUT', body:JSON.stringify({company_name:name})});
        await applyAppearance();
    }, 'Nombre de la empresa actualizado'); }
    finally { button.disabled = false; }
}
async function saveTheme(theme) {
    const buttons = document.querySelectorAll('[data-theme-choice]'); buttons.forEach(button => button.disabled = true);
    try { await settingsAction(async () => { await API.request('/api/configuration/appearance',{method:'PUT',body:JSON.stringify({theme})}); await applyAppearance(); updateThemeButtons(); },'Estilo actualizado'); }
    finally { buttons.forEach(button => button.disabled = false); }
}
async function saveCompanyLogo(input) { if (!input.files[0]) return; const body = new FormData(); body.append('file',input.files[0]); await settingsAction(async () => { await API.request('/api/configuration/logo',{method:'POST',body}); await applyAppearance(); },'Logo actualizado'); input.value = ''; }
async function resetCompanyLogo() { await settingsAction(async () => { await API.request('/api/configuration/logo',{method:'DELETE'}); await applyAppearance(); },'Logo inicial restablecido'); }
function closeOperatingBaseModal() { document.getElementById('operating-base-modal').classList.add('hidden'); }
async function openOperatingBaseModal(baseId = null, editable = false) {
    if (API.getUser()?.role !== 'admin') return;
    const generation = permissionGeneration;
    let base = null;
    if (baseId) {
        try { base = await API.request(`/api/configuration/bases/${encodeURIComponent(baseId)}`); }
        catch(e) { showToast(e.message,'error'); return; }
        if (generation !== permissionGeneration) return;
    }
    document.getElementById('operating-base-form').reset();
    const readOnly = !!base && !editable;
    document.getElementById('operating-base-modal-title').textContent = base ? (editable ? 'Modificar base' : 'Información de la base') : 'Agregar base';
    for (const [id,key] of [['base-name','name'],['base-location','location'],['base-observations','observations']]) {
        const field = document.getElementById(id); field.value = base?.[key] || ''; field.readOnly = readOnly;
        field.placeholder = readOnly ? (key === 'name' ? '' : 'Sin información') : field.dataset.placeholder;
    }
    document.getElementById('base-save-button').classList.toggle('hidden', readOnly);
    document.getElementById('base-save-button').textContent = base ? 'Guardar cambios' : 'Crear base';
    document.getElementById('base-close-button').textContent = readOnly ? 'Cerrar' : 'Cancelar';
    document.getElementById('operating-base-form').dataset.readonly = String(readOnly);
    document.getElementById('operating-base-form').dataset.baseId = base?.id || '';
    document.getElementById('operating-base-modal').classList.remove('hidden');
    if (!readOnly) document.getElementById('base-name').focus();
}
async function createOperatingBase(event) {
    event.preventDefault();
    if (document.getElementById('operating-base-form').dataset.readonly === 'true') return;
    const data = {name:document.getElementById('base-name').value.trim(), location:document.getElementById('base-location').value.trim(), observations:document.getElementById('base-observations').value.trim()};
    const baseId = document.getElementById('operating-base-form').dataset.baseId;
    if (!data.name) { showToast('Ingresá el nombre de la base.','error'); return; }
    const submit = document.getElementById('base-save-button'); submit.disabled = true;
    try { await settingsAction(async () => {
        const previousName = operatingBases.find(base => base.id === baseId)?.name;
        const saved = await API.request('/api/configuration/bases' + (baseId ? `/${encodeURIComponent(baseId)}` : ''),{method:baseId ? 'PUT' : 'POST',body:JSON.stringify(data)});
        if (baseId && previousName !== saved.name) {
            for (const id of ['employee-base-filter','emp-base','usr-base']) {
                const select = document.getElementById(id);
                const option = Array.from(select?.options || []).find(item => item.value === previousName);
                if (option) { option.value = saved.name; option.textContent = saved.name; }
            }
        }
        closeOperatingBaseModal();
        await renderConfiguration();
        if (baseId) await loadUsersAdminList();
    },baseId ? 'Base modificada' : 'Base agregada'); }
    finally { submit.disabled = false; }
}
async function deleteOperatingBase(baseId) {
    const base = operatingBases.find(item => item.id === baseId); if (!base) return;
    if (!confirm(`¿Eliminar la base «${base.name}»?`)) return;
    await settingsAction(async () => { await API.request(`/api/configuration/bases/${encodeURIComponent(baseId)}`,{method:'DELETE'}); await renderConfiguration(); },'Base eliminada');
}
async function loadUsersAdminList() {
    const container = document.getElementById('users-admin-list'); if (API.getUser()?.role !== 'admin') return;
    try {
        administrationUsers = await API.getUsers(); container.replaceChildren();
        administrationUsers.forEach(user => {
            const row = document.createElement('div'); row.className = 'p-3 border rounded-xl flex gap-2 items-center text-xs';
            const label = document.createElement('span'); label.className = 'flex-1'; label.textContent = `${user.full_name} (@${user.username}) · ${user.role}${user.is_active === false ? ' · Inactivo' : ''}`;
            const edit = document.createElement('button'); edit.textContent = 'Editar'; edit.className = 'configuration-button'; edit.onclick = () => openUserModal(user);
            row.append(label,edit);
            if (user.id !== API.getUser().id) { const del = document.createElement('button'); del.textContent = 'Eliminar'; del.onclick = () => deleteUserConfirm(user.id,user.username); row.append(del); }
            container.append(row);
        });
    } catch(e) { container.textContent = 'No se pudieron cargar los usuarios.'; }
}
async function openUserModal(user = null) {
    if (API.getUser()?.role !== 'admin') return;
    try { configurationSectors = await API.request('/api/configuration/sectors'); } catch(e) { showToast('No se pudieron cargar los sectores','error'); return; }
    editingUser = user;
    document.getElementById('user-form').reset();
    populateBaseSelect('usr-base',user?.base_operativa || 'Todas');
    for (const [id,key] of [['usr-fullname','full_name'],['usr-username','username'],['usr-role','role']]) if (user) document.getElementById(id).value = user[key];
    const roleSelect = document.getElementById('usr-role');
    roleSelect.replaceChildren(new Option('Administrador General', 'admin'), new Option('Usuario con permisos por sector', 'user'));
    if (user && !['admin','user'].includes(user.role)) roleSelect.add(new Option('Conservar perfil anterior: ' + user.role, user.role));
    document.getElementById('usr-role').value = user?.role || 'user';
    document.getElementById('usr-password').required = !user;
    document.getElementById('usr-password').placeholder = user ? 'Dejar vacía para conservar' : '';
    document.querySelector('#user-form-modal h3').textContent = user ? 'Editar usuario' : 'Nuevo usuario';
    document.querySelector('#user-form button[type="submit"]').textContent = user ? 'Guardar cambios' : 'Crear usuario';
    const permissions = document.getElementById('user-sector-permissions'); permissions.replaceChildren();
    const explanation = document.createElement('p'); explanation.textContent = 'El administrador accede a todo. Para otros roles, asigná permisos por sector. Editar permite consultar, crear y modificar; eliminar es exclusivo del administrador.'; permissions.append(explanation);
    const preserve = document.createElement('label'); const legacy = document.createElement('input'); legacy.type = 'checkbox'; legacy.id = 'usr-legacy-permissions'; legacy.checked = !!user && user.sector_permissions == null; preserve.append(legacy, ' Conservar permisos anteriores según rol'); permissions.append(preserve);
    const activeLabel = document.createElement('label'); const active = document.createElement('input'); active.type='checkbox'; active.id='usr-active'; active.checked=user?.is_active !== false; activeLabel.append(active,' Usuario activo'); permissions.append(activeLabel);
    configurationSectors.forEach(sector => {
        const label = document.createElement('label'); label.className = 'flex justify-between gap-2 items-center'; label.append(document.createTextNode(sector));
        const select = document.createElement('select'); select.dataset.permissionSector = sector; select.className = 'border rounded p-2';
        for (const [value,text] of [['oculto','Oculto'],['lectura','Lectura'],['editar','Editar']]) select.add(new Option(text,value));
        select.value = user ? sectorPermission(sector,user) : 'oculto';
        select.onchange = () => { legacy.checked = false; }; label.append(select); permissions.append(label);
    });
    document.getElementById('user-form-modal').classList.remove('hidden');
}
function closeUserModal() { document.getElementById('user-form-modal').classList.add('hidden'); }
async function saveUserForm(event) {
    event.preventDefault();
    const map = {}; document.querySelectorAll('[data-permission-sector]').forEach(el => { if (el.value !== 'oculto') map[el.dataset.permissionSector] = el.value; });
    const selectedRole = document.getElementById('usr-role').value;
    const role = selectedRole === 'admin' ? 'admin' : (editingUser?.role === selectedRole ? selectedRole : 'user');
    const data = {full_name:document.getElementById('usr-fullname').value.trim(),username:document.getElementById('usr-username').value.trim(),role,base_operativa:document.getElementById('usr-base').value,is_active:document.getElementById('usr-active').checked,sector_permissions:document.getElementById('usr-legacy-permissions').checked ? null : map};
    const password = document.getElementById('usr-password').value; if (password) data.password = password;
    await settingsAction(async () => { if (editingUser) await API.request(`/api/auth/users/${editingUser.id}`,{method:'PUT',body:JSON.stringify(data)}); else await API.createUser(data); closeUserModal(); await loadUsersAdminList(); },'Usuario guardado');
}
async function protectedBlob(url) {
    const target = new URL(url,location.origin);
    if (target.origin !== location.origin || !target.pathname.startsWith('/api/')) throw new Error('Archivo no disponible');
    const generation = permissionGeneration;
    const token = API.getToken();
    const response = await fetch(target,{headers:{Authorization:`Bearer ${token}`}});
    if (!response.ok) throw new Error(response.status === 403 ? 'No tenés permiso para consultar este archivo' : 'No se pudo abrir el archivo');
    const blob = await response.blob();
    if (generation !== permissionGeneration || token !== API.getToken()) throw new Error('Los permisos cambiaron. Volvé a abrir el archivo.');
    return blob;
}
async function setProtectedImage(img,url) {
    if (img.dataset.objectUrl) URL.revokeObjectURL(img.dataset.objectUrl);
    try { const blob = await protectedBlob(url); if (!img.isConnected) return; const objectUrl = URL.createObjectURL(blob); img.dataset.objectUrl = objectUrl; img.src = objectUrl; } catch (_) { img.removeAttribute('src'); }
}
document.addEventListener('click',async event => {
    const link = event.target.closest('[data-protected-url]'); if (!link) return; event.preventDefault();
    const preview = !link.dataset.download ? window.open('about:blank','_blank') : null;
    try {
        const url = URL.createObjectURL(await protectedBlob(link.dataset.protectedUrl));
        if (link.dataset.download) { const a = document.createElement('a'); a.href = url; a.download = link.dataset.download; a.click(); setTimeout(() => URL.revokeObjectURL(url),1000); }
        else if (preview) { preview.location.href = url; const timer = setInterval(() => { if (preview.closed) { URL.revokeObjectURL(url); clearInterval(timer); } },1000); }
        else URL.revokeObjectURL(url);
    } catch(e) { preview?.close(); showToast(e.message,'error'); }
});
new MutationObserver(() => {
    document.querySelectorAll('img[data-protected-src]').forEach(img => { const path = img.dataset.protectedSrc; delete img.dataset.protectedSrc; setProtectedImage(img,path); });
}).observe(document.documentElement,{childList:true,subtree:true});
window.addEventListener('pagehide', () => document.querySelectorAll('img[data-object-url]').forEach(img => URL.revokeObjectURL(img.dataset.objectUrl)));
document.addEventListener('DOMContentLoaded',applyAppearance);
