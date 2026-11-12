const fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const tabs=await(await fetch('http://127.0.0.1:9223/json')).json();const ws=new WebSocket(tabs[0].webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));let n=0;const p=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const q=p.get(m.id);p.delete(m.id);m.error?q.reject(m.error):q.resolve(m.result);}});const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++n;p.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await ev("(async()=>{logout();const r=await API.login('admin','admin123');setAuthenticatedState(r.user);hideLoginOverlay();await initApp();await navigateTo('settings');})()");
 const colors=[];for(const theme of ['azul','verde','violeta','gris','claro']){await ev(`(async()=>{await saveTheme('${theme}')})()`);colors.push(await ev("getComputedStyle(document.querySelector('aside')).backgroundColor"));}assert.equal(new Set(colors).size,5);
 await ev("(async()=>{const blob=await(await fetch('/static/images/default-logo.png')).blob();await saveCompanyLogo({files:[new File([blob],'logo.png',{type:'image/png'})],value:''})})()");
 assert.ok((await ev("document.querySelector('.company-logo').src")).includes('/api/configuration/logo/'));
 await ev('resetCompanyLogo()');assert.ok((await ev("document.querySelector('.company-logo').src")).includes('/static/images/default-logo.png'));
 await ev("openOperatingBaseModal(operatingBases.find(b=>b.name==='Base QA').id)");
 assert.equal(await ev("document.getElementById('base-location').value"),'Calle QA 123');
 assert.ok(await ev("document.getElementById('base-name').readOnly && document.getElementById('base-location').readOnly && document.getElementById('base-observations').readOnly && document.getElementById('base-save-button').classList.contains('hidden')"));
 await ev("closeOperatingBaseModal();openOperatingBaseModal(operatingBases.find(b=>b.name==='Base QA').id,true)");
 assert.ok(await ev("!document.getElementById('base-name').readOnly && document.getElementById('base-save-button').textContent==='Guardar cambios'"));
 await ev("document.getElementById('employee-base-filter').value='Base QA';document.getElementById('base-name').value='Base QA corregida';document.getElementById('base-location').value='Dirección corregida 456';createOperatingBase({preventDefault(){}})");
 for(let i=0;i<100;i++){if(await ev("operatingBases.some(b=>b.name==='Base QA corregida')"))break;await new Promise(r=>setTimeout(r,50));}
 assert.ok(await ev("operatingBases.some(b=>b.name==='Base QA corregida' && b.location==='Dirección corregida 456')"));
 assert.equal(await ev("document.getElementById('employee-base-filter').value"),'Base QA corregida');
 assert.equal(await ev("(async()=>{const agents=await API.getEmployees();return agents.find(e=>e.document_number==='44999111').base_operativa})()"),'Base QA corregida');
 await ev("closeOperatingBaseModal();openOperatingBaseModal();document.getElementById('base-name').value='Base temporal QA';createOperatingBase({preventDefault(){}})");
 for(let i=0;i<100;i++){if(await ev("operatingBases.some(b=>b.name==='Base temporal QA')"))break;await new Promise(r=>setTimeout(r,50));}
 await ev("(async()=>{const before=window.confirm;window.confirm=()=>true;try{await deleteOperatingBase(operatingBases.find(b=>b.name==='Base temporal QA').id)}finally{window.confirm=before}})()");
 assert.ok(await ev("!operatingBases.some(b=>b.name==='Base temporal QA')"));
 await ev('openUserModal()');await ev("document.getElementById('usr-fullname').value='Borrador conservado';window.dispatchEvent(new Event('focus'))");await new Promise(r=>setTimeout(r,400));assert.equal(await ev("document.getElementById('usr-fullname').value"),'Borrador conservado');assert.ok(await ev("!document.getElementById('user-form-modal').classList.contains('hidden')"));
 const box=await ev("document.querySelector('#user-form-modal > div').getBoundingClientRect().toJSON()");assert.ok(box.top>=0&&box.bottom<=768);const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync('/tmp/rrhh-new-user-config.png',Buffer.from(shot.data,'base64'));
 await ev("closeUserModal();saveTheme('azul')");
 console.log('Browser PASS: cinco paletas distintas, subida/restablecimiento de logo, ficha de base de solo lectura, modificación con personal asignado y eliminación, formulario conservado al refrescar permisos sin cambios y modal dentro de pantalla.');ws.close();
})().catch(e=>{console.error(e);process.exit(1)});
