// General forum: independent of employee-sector permissions, scoped to the session.
let forumSelectedTopicId = null;
let forumOffset = 0;
let forumTotal = 0;
const forumPageSize = 20;
let forumSequence = 0;
let forumBadgeSequence = 0;
let forumPolling = false;
const forumReadCursors = new Map();

function forumContext() { return {generation:permissionGeneration, token:API.getToken()}; }
function forumContextValid(context) { return context.generation === permissionGeneration && context.token === API.getToken() && !!context.token; }
function forumDate(value) {
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? '' : date.toLocaleString('es-AR', {dateStyle:'short',timeStyle:'short'});
}
function forumAuthor(message) { return `${message.author_name || 'Usuario eliminado'}${message.author_username ? ` (@${message.author_username})` : ''}`; }
function forumElement(tag, className, text) {
    const node = document.createElement(tag); node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}
function resetForumState() {
    forumSequence++; forumBadgeSequence++; forumSelectedTopicId = null; forumOffset = 0; forumTotal = 0; forumReadCursors.clear();
    for (const id of ['forum-topics-list','forum-topic-title','forum-topic-author','forum-topic-body','forum-replies','forum-reply-count','forum-count-summary','forum-page-label']) document.getElementById(id)?.replaceChildren();
    document.getElementById('forum-reply-form')?.reset();
    document.getElementById('forum-topic-form')?.reset();
    document.getElementById('forum-topic-modal')?.classList.add('hidden');
    document.getElementById('forum-topic-panel')?.classList.add('hidden');
    document.getElementById('forum-topics-panel')?.classList.remove('hidden');
    document.getElementById('forum-pagination')?.classList.add('hidden');
    const badge = document.getElementById('forum-unread-badge'); if (badge) { badge.textContent = '0'; badge.classList.add('hidden'); }
    document.getElementById('forum-delete-topic-button')?.classList.add('hidden');
}
function prepareForumView() {
    forumSequence++; forumSelectedTopicId = null; forumOffset = 0;
    document.getElementById('forum-reply-form').reset();
    document.getElementById('forum-topic-panel').classList.add('hidden');
    document.getElementById('forum-topics-panel').classList.remove('hidden');
}
async function refreshForumBadge() {
    if (!API.getToken() || document.visibilityState === 'hidden') return;
    const context = forumContext(); const sequence = ++forumBadgeSequence;
    try {
        const unread = await API.request('/api/forum/unread');
        if (!forumContextValid(context) || sequence !== forumBadgeSequence) return;
        const count = Number(unread.topics) || 0;
        const badge = document.getElementById('forum-unread-badge');
        badge.textContent = count > 99 ? '99+' : String(count);
        badge.classList.toggle('hidden', count < 1);
        badge.setAttribute('aria-label', `${count} temas sin leer`);
        badge.title = `${Number(unread.messages) || 0} mensajes sin leer`;
    } catch (_) { /* Authentication is handled by the API client; retry on the next check. */ }
}
async function loadForumView() {
    if (forumSelectedTopicId !== null) await showForumTopic(forumSelectedTopicId, true);
    else await loadForumTopics();
}
async function loadForumTopics(quiet = false) {
    const context = forumContext(); const sequence = ++forumSequence;
    try {
        const data = await API.request(`/api/forum/topics?offset=${forumOffset}&limit=${forumPageSize}`);
        if (!forumContextValid(context) || sequence !== forumSequence || currentView !== 'observations' || forumSelectedTopicId !== null) return;
        forumTotal = data.total;
        if (forumOffset > 0 && !data.items.length && data.total <= forumOffset) { forumOffset = Math.max(0, Math.floor((data.total - 1) / forumPageSize) * forumPageSize); return loadForumTopics(quiet); }
        const list = document.getElementById('forum-topics-list'); list.replaceChildren();
        document.getElementById('forum-count-summary').textContent = `${data.total} ${data.total === 1 ? 'tema' : 'temas'} · Ordenados por última actividad`;
        if (!data.items.length) list.append(forumElement('div','forum-message-card text-center text-sm text-slate-500','Todavía no hay observaciones. Creá el primer tema para el equipo.'));
        data.items.forEach(topic => {
            const card = forumElement('article','forum-topic-card' + (topic.unread_count ? ' forum-topic-unread' : ''));
            const heading = forumElement('div','flex flex-wrap items-center gap-3');
            const title = forumElement('button','forum-topic-link',topic.title); title.type = 'button'; title.onclick = () => showForumTopic(topic.id);
            heading.append(title);
            if (topic.unread_count) heading.append(forumElement('span','forum-new-label',topic.reply_count ? 'Nueva respuesta' : 'Nuevo tema'));
            if (API.getUser()?.role === 'admin') {
                const remove = forumElement('button','settings-delete-button ml-auto','Eliminar tema'); remove.type = 'button'; remove.onclick = () => deleteForumTopic(topic.id); heading.append(remove);
            }
            const excerpt = forumElement('p','forum-topic-excerpt',topic.body);
            const footer = forumElement('div','forum-topic-meta');
            footer.append(forumElement('span','',`${forumAuthor(topic)} · ${forumDate(topic.created_at)}`),forumElement('span','',`${topic.reply_count} ${topic.reply_count === 1 ? 'respuesta' : 'respuestas'} · Última actividad: ${forumDate(topic.last_activity_at)}`));
            card.append(heading,excerpt,footer); list.append(card);
        });
        const pages = Math.max(1,Math.ceil(data.total / forumPageSize));
        document.getElementById('forum-page-label').textContent = `Página ${Math.floor(forumOffset / forumPageSize) + 1} de ${pages}`;
        document.getElementById('forum-page-prev').disabled = forumOffset === 0;
        document.getElementById('forum-page-next').disabled = forumOffset + forumPageSize >= data.total;
        document.getElementById('forum-pagination').classList.toggle('hidden', pages <= 1);
        await refreshForumBadge();
    } catch(e) { if (!quiet && forumContextValid(context)) showToast(e.message || 'No se pudieron cargar las observaciones.','error'); }
}
function changeForumPage(direction) {
    forumOffset = Math.max(0,Math.min(Math.max(0,Math.floor((forumTotal-1)/forumPageSize)*forumPageSize),forumOffset+direction*forumPageSize));
    return loadForumTopics();
}
function backToForumTopics() { prepareForumView(); return loadForumTopics(); }
async function showForumTopic(topicId, quiet = false) {
    const context = forumContext(); const sequence = ++forumSequence;
    if (forumSelectedTopicId !== topicId) document.getElementById('forum-reply-form').reset();
    forumSelectedTopicId = topicId;
    try {
        const topic = await API.request(`/api/forum/topics/${Number(topicId)}`);
        if (!forumContextValid(context) || sequence !== forumSequence || forumSelectedTopicId !== topicId || currentView !== 'observations') return;
        document.getElementById('forum-topic-title').textContent = topic.title;
        document.getElementById('forum-delete-topic-button').classList.toggle('hidden', API.getUser()?.role !== 'admin');
        document.getElementById('forum-topic-author').textContent = `${forumAuthor(topic)} · ${forumDate(topic.created_at)}`;
        document.getElementById('forum-topic-body').textContent = topic.body;
        document.getElementById('forum-reply-count').textContent = `${topic.replies.length} ${topic.replies.length === 1 ? 'respuesta' : 'respuestas'}`;
        const replies = document.getElementById('forum-replies'); replies.replaceChildren();
        topic.replies.forEach(reply => {
            const card = forumElement('article','forum-message-card forum-reply-card');
            card.append(forumElement('p','text-xs font-semibold text-slate-600',`${forumAuthor(reply)} · ${forumDate(reply.created_at)}`),forumElement('div','forum-message-body mt-3',reply.body)); replies.append(card);
        });
        document.getElementById('forum-topics-panel').classList.add('hidden');
        document.getElementById('forum-topic-panel').classList.remove('hidden');
        if (document.visibilityState !== 'hidden' && forumReadCursors.get(topic.id) !== topic.last_reply_id) {
            await API.request(`/api/forum/topics/${topic.id}/read`, {method:'POST',body:JSON.stringify({last_reply_id:topic.last_reply_id})});
            if (!forumContextValid(context)) return;
            forumReadCursors.set(topic.id,topic.last_reply_id);
        }
        await refreshForumBadge();
    } catch(e) {
        if (!forumContextValid(context) || sequence !== forumSequence) return;
        if (e.status === 404) {
            document.getElementById('forum-topic-title').textContent = '';
            document.getElementById('forum-topic-author').textContent = '';
            document.getElementById('forum-topic-body').textContent = '';
            document.getElementById('forum-replies').replaceChildren();
            forumReadCursors.delete(topicId);
            await backToForumTopics();
            showToast('Este tema ya no está disponible en el foro.','info');
        } else if (!quiet) showToast(e.message || 'No se pudo abrir la observación.','error');
    }
}
async function deleteForumTopic(topicId) {
    if (API.getUser()?.role !== 'admin' || topicId === null) return;
    if (!confirm('¿Eliminar este tema y todas sus respuestas del foro?')) return;
    const context = forumContext();
    try {
        await API.request(`/api/forum/topics/${Number(topicId)}`, {method:'DELETE'});
        if (!forumContextValid(context)) return;
        forumReadCursors.delete(topicId);
        if (forumSelectedTopicId === topicId) await backToForumTopics();
        else await loadForumTopics();
        await refreshForumBadge();
        showToast('Tema eliminado del foro.','success');
    } catch(e) { if (forumContextValid(context)) showToast(e.message || 'No se pudo eliminar el tema.','error'); }
}
function openForumTopicModal() {
    if (!API.getToken()) return;
    document.getElementById('forum-topic-form').reset();
    document.getElementById('forum-topic-modal').classList.remove('hidden');
    document.getElementById('forum-new-title').focus();
}
function closeForumTopicModal() { document.getElementById('forum-topic-modal').classList.add('hidden'); }
async function createForumTopic(event) {
    event.preventDefault();
    const title = document.getElementById('forum-new-title').value.trim(); const body = document.getElementById('forum-new-body').value.trim();
    if (!title || !body) { showToast('Completá el título y el mensaje.','error'); return; }
    const button = document.getElementById('forum-topic-submit'); if (button.disabled) return; button.disabled = true;
    const context = forumContext();
    try {
        const topic = await API.request('/api/forum/topics',{method:'POST',body:JSON.stringify({title,body})});
        if (!forumContextValid(context) || currentView !== 'observations') return;
        closeForumTopicModal(); forumOffset = 0; await showForumTopic(topic.id); showToast('Observación publicada.','success');
    } catch(e) { if (forumContextValid(context)) showToast(e.message || 'No se pudo publicar.','error'); }
    finally { button.disabled = false; }
}
async function postForumReply(event) {
    event.preventDefault();
    const topicId = forumSelectedTopicId; const input = document.getElementById('forum-reply-body'); const body = input.value.trim();
    if (!body || topicId === null) { showToast('Escribí una respuesta.','error'); return; }
    const button = document.getElementById('forum-reply-submit'); if (button.disabled) return; button.disabled = true; input.disabled = true;
    const context = forumContext();
    try {
        await API.request(`/api/forum/topics/${topicId}/replies`,{method:'POST',body:JSON.stringify({body})});
        if (!forumContextValid(context) || forumSelectedTopicId !== topicId || currentView !== 'observations') return;
        input.value = ''; await showForumTopic(topicId); showToast('Respuesta publicada.','success');
    } catch(e) { if (forumContextValid(context)) showToast(e.message || 'No se pudo responder.','error'); }
    finally { button.disabled = false; input.disabled = false; }
}
async function pollForum() {
    if (forumPolling || !API.getToken() || document.visibilityState === 'hidden') return;
    forumPolling = true;
    try {
        await refreshForumBadge();
        if (currentView === 'observations') {
            if (forumSelectedTopicId !== null) await showForumTopic(forumSelectedTopicId,true);
            else await loadForumTopics(true);
        }
    } finally { forumPolling = false; }
}
setInterval(pollForum,30000);
window.addEventListener('focus',pollForum);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState === 'visible')pollForum();});
document.addEventListener('keydown',event=>{if(event.key === 'Escape')closeForumTopicModal();});
