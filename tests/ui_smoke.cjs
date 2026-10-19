// Ejecutar contra una instancia local de prueba, con usuarios predeterminados.
// Requiere playwright y Chrome (o RRHH_TEST_BROWSER con la ruta del navegador).
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
    const browser = await chromium.launch(process.env.RRHH_TEST_BROWSER
        ? { executablePath: process.env.RRHH_TEST_BROWSER }
        : { channel: 'chrome' });
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    const base = process.env.RRHH_TEST_URL || 'http://127.0.0.1:8765';
    const dni = String(70000000 + Math.floor(Math.random() * 9000000));
    let createdId;
    const request = page.request;
    const login = async username => {
        const result = await request.post(`${base}/api/auth/login`, {data:{username,password:username+'123'}});
        assert.equal(result.status(), 200);
        return (await result.json()).access_token;
    };
    const adminToken = await login('admin');
    try {
        await page.goto(base);
        await page.locator('#login-username').fill('rrhh');
        await page.locator('#login-password').fill('rrhh123');
        await page.locator('#login-form button[type=submit]').click();
        await page.locator('#app-container').waitFor({state:'visible'});
        await page.locator('#nav-employees').click();
        await page.getByRole('button', {name:'Nuevo agente',exact:true}).click({timeout:6000});
        assert.equal(await page.locator('#emp-legajo').getAttribute('required'), null);
        await page.locator('#emp-dni').fill(dni);
        await page.locator('#emp-lastname').fill('PruebaUI');
        await page.locator('#emp-firstname').fill('Agente');
        await page.locator('#emp-sector').selectOption('Choferes');
        await page.locator('#emp-jobtitle').fill('Chofer de prueba');
        await page.locator('#emp-department').fill('SIES VI');
        await page.locator('#emp-condition').selectOption('PLANTA_PERMANENTE');
        await page.locator('#emp-legal-regime').selectOption('10430');
        await page.locator('#emp-seniority').fill('2008-03-01');
        await page.locator('#emp-lic-exp').fill('2027-03-01');
        await page.locator('#emp-pemail').fill('prueba@example.invalid');
        await page.locator('#emp-address').fill('Domicilio de prueba');
        await page.locator('#emp-notes').fill('Observación de prueba persistente.');
        assert.deepEqual(await page.locator('#emp-status option').allTextContents(), ['ACTIVO','INACTIVO']);
        assert.equal(await page.locator('#emp-status').evaluate(el=>getComputedStyle(el).color), 'rgb(4, 120, 87)');
        const saved = page.waitForResponse(r=>r.url().endsWith('/api/employees')&&r.request().method()==='POST');
        await page.locator('#employee-form button[type=submit]').click();
        const response = await saved;
        assert.equal(response.status(),200, await response.text());
        createdId = (await response.json()).id;
        await page.locator('#employee-form-modal').waitFor({state:'hidden'});
        await page.getByRole('button',{name:'Consultar / buscar agente',exact:true}).click();
        await page.locator('#employee-search-filter').fill(dni.slice(0,2)+'.'+dni.slice(2,5)+'.'+dni.slice(5));
        const row = page.locator('#employees-table-body tr').filter({hasText:dni});
        await row.getByRole('button',{name:'PruebaUI, Agente',exact:true}).click();
        await page.locator('#employee-detail-modal').waitFor({state:'visible'});
        assert((await page.locator('#detail-legajo-dni').textContent()).startsWith('DNI: '+dni));
        assert.equal(await page.locator('#dg-pemail').textContent(),'prueba@example.invalid');
        assert.equal(await page.locator('#dg-notes').textContent(),'Observación de prueba persistente.');
        await page.locator('#btn-tab-overtime').click();
        await page.locator('#tab-overtime button').click();
        await page.waitForFunction(id=>document.getElementById('ot-employee-id').value===String(id),createdId);
        assert((await page.locator('#ot-employee-id option:checked').textContent()).includes(dni));
        await page.locator('#ot-date').fill('2026-10-19');
        await page.locator('#ot-hours-50').fill('2');
        const otSaved=page.waitForResponse(r=>r.url().endsWith('/api/overtime')&&r.request().method()==='POST');
        await page.locator('#overtime-form button[type=submit]').click();
        assert.equal((await otSaved).status(),200);
        await page.locator('#overtime-form-modal').waitFor({state:'hidden'});
        await page.locator('#btn-tab-events').click();
        await page.locator('#tab-events button').click();
        await page.waitForFunction(id=>document.getElementById('ev-employee-id').value===String(id),createdId);
        await page.locator('#ev-title').fill('Evento de prueba UI');
        await page.locator('#ev-date').fill('2026-10-19');
        const evSaved=page.waitForResponse(r=>r.url().endsWith('/api/events')&&r.request().method()==='POST');
        await page.locator('#event-form button[type=submit]').click();
        assert.equal((await evSaved).status(),200);
        await page.locator('#event-form-modal').waitFor({state:'hidden'});
        await page.locator('#employee-detail-modal button').filter({hasText:'Editar'}).click();
        assert.equal(await page.locator('#emp-id').inputValue(), String(createdId));
        await page.locator('#emp-legajo').fill('CAMBIO-UI');
        const editSaved=page.waitForResponse(r=>r.url().endsWith('/api/employees/'+createdId)&&r.request().method()==='PUT');
        await page.locator('#employee-form button[type=submit]').click();
        assert.equal((await editSaved).status(),200);
        const token = await page.evaluate(()=>localStorage.getItem('rrhh_auth_token'));
        for (const route of ['events','overtime']) {
            const res=await request.get(`${base}/api/${route}?employee_id=${createdId}`, {headers:{Authorization:`Bearer ${token}`}});
            const rows=await res.json();
            assert.equal(rows.length,1);
            assert.equal(rows[0].employee_dni,dni);
        }
        await page.locator('#employee-form-modal').waitFor({state:'hidden'});
        await page.locator('#employee-search-filter').fill(dni);
        await page.locator('#employees-table-body tr').filter({hasText:dni}).getByRole('button',{name:'PruebaUI, Agente',exact:true}).click();
        await page.locator('#employee-detail-modal').waitFor({state:'visible'});
        const disabled=page.waitForResponse(r=>r.url().endsWith('/api/employees/'+createdId)&&r.request().method()==='PUT');
        await page.locator('#detail-status-select').selectOption('Inactivo');
        assert.equal((await disabled).status(),200);
        await page.waitForFunction(()=>document.getElementById('detail-status-select').classList.contains('agent-status-inactive'));
        assert.equal(await page.locator('#detail-status-select').evaluate(el=>getComputedStyle(el).color), 'rgb(190, 18, 60)');
        assert.equal(await page.locator('#dg-notes').textContent(),'Observación de prueba persistente.');
        assert.equal(await page.locator('#tab-overtime button').isDisabled(),true);
        await page.locator('#employee-detail-modal button').filter({hasText:/^\s*Cerrar\s*$/}).click();
        await page.locator('#nav-overtime').click();
        await page.locator('#view-overtime button[onclick="openOvertimeModal()"]').click();
        await page.waitForFunction(()=>!document.getElementById('ot-employee-id').disabled);
        assert.equal(await page.locator(`#ot-employee-id option[value="${createdId}"]`).count(),0);
        await page.locator('#overtime-form-modal button[onclick="closeOvertimeModal()"]').last().click();
        const blocked=await request.post(`${base}/api/overtime`,{headers:{Authorization:`Bearer ${token}`},data:{employee_id:createdId,date:'2026-10-19',hours_50:2}});
        assert.equal(blocked.status(),400);
        assert.deepEqual(errors,[]);
        console.log('UI OK: alta, búsqueda DNI, ficha, observaciones, extra/evento, cambio de legajo, ACTIVO verde / INACTIVO rojo y bloqueo de nuevas novedades conservando historial.');
    } finally {
        if(createdId) await request.delete(`${base}/api/employees/${createdId}`,{headers:{Authorization:`Bearer ${adminToken}`}});
        await browser.close();
    }
})().catch(e=>{console.error(e);process.exitCode=1;});
