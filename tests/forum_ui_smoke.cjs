const fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const tabs=await(await fetch('http://127.0.0.1:9223/json')).json();const ws=new WebSocket(tabs[0].webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));let n=0;const p=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const q=p.get(m.id);p.delete(m.id);m.error?q.reject(m.error):q.resolve(m.result);}});const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++n;p.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 const BASE='http://127.0.0.1:8766';
 await send('Page.navigate',{url:BASE});
 for(let i=0;i<100;i++){if(await ev("typeof API!=='undefined' && typeof loadForumView==='function' && getComputedStyle(document.querySelector('aside')).width==='256px'"))break;await new Promise(r=>setTimeout(r,100));}
 await ev("(async()=>{const r=await API.login('rrhh','rrhh123');setAuthenticatedState(r.user);hideLoginOverlay();await initApp();await navigateTo('observations')})()");
 assert.ok(await ev("document.getElementById('nav-overtime').nextElementSibling.id==='nav-observations' && document.getElementById('nav-observations').nextElementSibling.id==='nav-reports'"));
 await ev("openForumTopicModal();document.getElementById('forum-new-title').value='Tema antiguo QA';document.getElementById('forum-new-body').value='<img src=x onerror=\"window.__forumXss=true\"> Mensaje general';createForumTopic({preventDefault(){}})");
 for(let i=0;i<100;i++){if(await ev("forumSelectedTopicId!==null && document.getElementById('forum-topic-title').textContent==='Tema antiguo QA'"))break;await new Promise(r=>setTimeout(r,50));}
 const tid=await ev('forumSelectedTopicId');assert.ok(tid);
 assert.ok(await ev("document.getElementById('forum-topic-author').textContent.includes('@rrhh')"));
 assert.ok(await ev("document.getElementById('forum-topic-body').textContent.includes('<img') && !document.querySelector('#forum-topic-body img')"));assert.notEqual(await ev('window.__forumXss'),true);
 const login=await(await fetch(BASE+'/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'admin',password:'admin123'})})).json();
 const request=async(path,body)=>{const response=await fetch(BASE+path,{method:body?'POST':'GET',headers:{Authorization:'Bearer '+login.access_token,'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{})});assert.ok(response.ok);return response.json();};
 assert.equal((await request('/api/forum/unread')).topics,1);
 await request('/api/forum/topics',{title:'Otro tema posterior',body:'Segundo tema'});
 await ev("navigateTo('overtime')");
 await request(`/api/forum/topics/${tid}/replies`,{body:'Respuesta nueva de administración'});
 await ev('refreshForumBadge()');assert.equal(await ev("document.getElementById('forum-unread-badge').textContent"),'2');
 await ev("navigateTo('observations')");
 assert.equal(await ev("document.querySelector('#forum-topics-list .forum-topic-link').textContent"),'Tema antiguo QA');
 assert.equal(await ev("document.querySelector('#forum-topics-list .forum-new-label').textContent"),'Nueva respuesta');
 await ev(`showForumTopic(${tid})`);
 assert.ok(await ev("document.getElementById('forum-replies').textContent.includes('Respuesta nueva de administración')"));
 assert.equal((await request('/api/forum/unread')).topics,1,'Leer como RRHH no debe marcar leído para admin');
 await ev("document.getElementById('forum-reply-body').value='Borrador conservado';pollForum()");
 await new Promise(r=>setTimeout(r,300));assert.equal(await ev("document.getElementById('forum-reply-body').value"),'Borrador conservado');
 await ev("document.getElementById('forum-reply-body').value='Respuesta desde RRHH';postForumReply({preventDefault(){}})");
 for(let i=0;i<100;i++){if(await ev("document.getElementById('forum-replies').textContent.includes('Respuesta desde RRHH')"))break;await new Promise(r=>setTimeout(r,50));}
 await ev("(async()=>{logout();const r=await API.login('consulta','consulta123');setAuthenticatedState(r.user);hideLoginOverlay();await initApp();await navigateTo('observations')})()");
 assert.ok(await ev("getComputedStyle(document.getElementById('forum-new-topic-button')).display!=='none'"));
 await ev(`showForumTopic(${tid})`);await ev("document.getElementById('forum-reply-body').value='Consulta también participa';postForumReply({preventDefault(){}})");
 for(let i=0;i<100;i++){if(await ev("document.getElementById('forum-replies').textContent.includes('Consulta también participa')"))break;await new Promise(r=>setTimeout(r,50));}
 assert.ok(await ev("document.getElementById('forum-replies').textContent.includes('@consulta')"));
 assert.equal(await ev("getComputedStyle(document.getElementById('forum-delete-topic-button')).display"),'none');
 await ev("(async()=>{logout();const r=await API.login('admin','admin123');setAuthenticatedState(r.user);hideLoginOverlay();await initApp();await navigateTo('observations')})()");
 await ev(`showForumTopic(${tid})`);assert.notEqual(await ev("getComputedStyle(document.getElementById('forum-delete-topic-button')).display"),'none');
 await ev(`(async()=>{const original=window.confirm;window.confirm=()=>false;try{await deleteForumTopic(${tid})}finally{window.confirm=original}})()`);
 assert.equal((await request('/api/forum/topics/'+tid)).id,tid);
 await ev(`(async()=>{const original=window.confirm;window.confirm=()=>true;try{await deleteForumTopic(${tid})}finally{window.confirm=original}})()`);
 assert.equal(await ev('forumSelectedTopicId'),null);
 const deleted=await fetch(BASE+'/api/forum/topics/'+tid,{headers:{Authorization:'Bearer '+login.access_token}});assert.equal(deleted.status,404);
 await ev('logout()');assert.equal(await ev("document.getElementById('forum-topic-body').textContent"),'');assert.equal(await ev("document.getElementById('forum-replies').textContent"),'');
 console.log('Browser PASS: foro entre Extras y Reportes, temas y respuestas generales, autor real, texto seguro, nueva respuesta mueve tema arriba, lectura individual, borrador conservado, borrado exclusivo del administrador con confirmación y limpieza al salir.');ws.close();
})().catch(e=>{console.error(e);process.exit(1)});
