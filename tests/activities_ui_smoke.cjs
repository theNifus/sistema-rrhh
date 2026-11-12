const fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const tabs=await(await fetch('http://127.0.0.1:9223/json')).json();const ws=new WebSocket(tabs[0].webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));let n=0;const p=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const q=p.get(m.id);p.delete(m.id);m.error?q.reject(m.error):q.resolve(m.result);}});const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++n;p.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await send('Page.navigate',{url:'http://127.0.0.1:8766/'});
 for(let i=0;i<100;i++){if(await ev("typeof API!=='undefined' && typeof renderConfiguration==='function' && getComputedStyle(document.querySelector('aside')).width==='256px'"))break;await new Promise(r=>setTimeout(r,100));}
 await ev("(async()=>{const r=await API.login('rrhh','rrhh123');setAuthenticatedState(r.user);hideLoginOverlay();await initApp();await navigateTo('overtime')})()");
 assert.equal(await ev("document.querySelector('#view-overtime h2').textContent"),'Horas Extras');
 assert.equal(await ev("document.getElementById('nav-events')"),null);
 assert.equal(await ev("document.getElementById('activity-type-filter').value"),'all');
 assert.equal(await ev("document.querySelectorAll('#user-sector-permissions').length"),1);
 assert.equal(await ev("document.getElementById('user-sector-permissions').closest('form').id"),'user-form');
 const agent=await ev("API.createEmployee({document_number:String(44000000+Math.floor(Math.random()*999999)),first_name:'Actividad',last_name:'UnificadoQA',job_title:'Chofer',department:'QA',sector:'Choferes',base_operativa:'Base Operativa 1'})");
 await ev("openOvertimeModal()");
 await ev(`document.getElementById('ot-employee-id').value='${agent.id}';document.getElementById('ot-date').value='2026-11-15';document.getElementById('ot-hours').value='2.5';document.getElementById('ot-reason').value='Extra QA';`);
 assert.ok(await ev("document.getElementById('overtime-form').checkValidity()"));
 await ev("saveOvertimeForm({preventDefault(){}})");
 await ev("openOvertimeModal()");
 await ev(`document.getElementById('ot-employee-id').value='${agent.id}';document.getElementById('ot-entry-type').value='event';updateActivityTypeFields();document.getElementById('ot-date').value='2026-11-16';document.getElementById('ot-event-title').value='Evento unificado QA';document.getElementById('ot-reason').value='Detalle QA';`);
 assert.ok(await ev("document.getElementById('ot-hours').disabled && document.getElementById('overtime-form').checkValidity()"));
 await ev("saveOvertimeForm({preventDefault(){}})");
 const count=()=>ev(`Array.from(document.querySelectorAll('#overtime-table-body tr')).filter(row=>row.dataset.employeeId==='${agent.id}').length`);
 assert.equal(await count(),2);
 for(const type of ['overtime','event']){
  await ev(`(async()=>{document.getElementById('activity-type-filter').value='${type}';await loadOvertime()})()`);
  assert.equal(await count(),1);
  assert.ok(await ev(`Array.from(document.querySelectorAll('#overtime-table-body tr[data-activity-kind]')).every(row=>row.dataset.activityKind==='${type}')`));
 }
 await ev("navigateTo('employees')");await ev("navigateTo('overtime')");assert.equal(await ev("document.getElementById('activity-type-filter').value"),'all');
 await ev(`viewEmployeeDetail(${agent.id})`);await ev("openEventModalForCurrent()");
 assert.ok(await ev("document.getElementById('ot-employee-picker').classList.contains('hidden')"));
 await ev("document.getElementById('ot-entry-type').value='overtime';updateActivityTypeFields();document.getElementById('ot-entry-type').value='event';updateActivityTypeFields();document.getElementById('ot-employee-id').replaceChildren(new Option('Otro','999999'));document.getElementById('ot-date').value='2026-11-17';document.getElementById('ot-event-title').value='Evento fijo QA';");
 await ev("saveOvertimeForm({preventDefault(){}})");
 const events=await ev(`API.getEvents({employee_id:${agent.id},period:'2026-11'})`);assert.equal(events.length,2);assert.ok(events.every(e=>e.employee_id===agent.id));
 assert.equal(await ev("(async()=>{const blob=await API.request('/api/reports/excel/events?period=2026-11');return blob.size>0})()"),true);
 assert.equal(await ev("(async()=>{const blob=await API.request('/api/reports/excel/overtime?period=2026-11');return blob.size>0})()"),true);
 assert.ok(await ev("document.querySelector('#view-overtime button[onclick=\"exportEventsExcel()\"]') && document.querySelector('#view-overtime button[onclick=\"exportOvertimeExcel()\"]')"));
 console.log('Browser PASS: lista combinada, TODO predeterminado, filtros EXTRAS/EVENTOS, formulario por tipo, agente fijo al cambiar tipo y dos exportaciones.');ws.close();
})().catch(e=>{console.error(e);process.exit(1)});
