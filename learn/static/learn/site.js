"use strict";
const $ = (id) => document.getElementById(id);
const main = $("main");
const modal = $("modal");
const state = {user: null, page: "catalog", course: null, search: "", order: "title", offset: 0, tokens: JSON.parse(sessionStorage.getItem("lectorTokens") || "null")};
const escape = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
function toast(message) {
  $("toast").textContent = message;
  $("toast").classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => $("toast").classList.remove("show"), 4500);
}
function tokens(value) {
  state.tokens = value;
  if (value) sessionStorage.setItem("lectorTokens", JSON.stringify(value));
  else sessionStorage.removeItem("lectorTokens");
}
let refreshPromise;
async function api(path, method = "GET", data, options = {}) {
  const headers = {};
  if (state.tokens && !options.public) headers.Authorization = "Bearer " + state.tokens.access;
  if (data !== undefined && !(data instanceof FormData)) headers["Content-Type"] = "application/json";
  const response = await fetch(path, {method, headers, body: data === undefined ? undefined : data instanceof FormData ? data : JSON.stringify(data)});
  if (response.status === 401 && state.tokens && !options.public && !options.retried) {
    if (!refreshPromise) refreshPromise = api("/refresh/", "POST", {refresh:state.tokens.refresh}, {public:true}).then(tokens).finally(() => {refreshPromise = null;});
    try {await refreshPromise;} catch {tokens(null); state.user = null; render(); throw Error("Сесія завершилася. Увійдіть ще раз.");}
    return api(path, method, data, {...options, retried:true});
  }
  if (options.blob && response.ok) return {blob:await response.blob(), name:response.headers.get("Content-Disposition")};
  const body = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) throw Error(body?.errors ? JSON.stringify(body.errors) : body?.detail || body?.title || "Помилка HTTP " + response.status);
  return body;
}
const post = (path, data, options) => api(path, "POST", data, options);
const click = (id, fn) => {const el = $(id); if (el) el.onclick = () => Promise.resolve().then(fn).catch(e => toast(e.message));};
const canEdit = (course) => state.user && (state.user.role === "admin" || (state.user.role === "teacher" && course.teacher === state.user.id));
const writer = () => state.user && state.user.role !== "student";
const names = {student:"Студент", teacher:"Викладач", admin:"Адміністратор"};
function field(name, label, value = "", type = "text", extra = "") {
  return '<label class="field-label">'+escape(label)+(type === "textarea" ? '<textarea name="'+name+'" '+extra+'>'+escape(value)+'</textarea>' : '<input name="'+name+'" type="'+type+'" value="'+escape(value)+'" '+extra+'>')+'</label>';
}
function promptForm(title, fields, save, label = "Зберегти") {
  $("modalTitle").textContent = title; $("fields").innerHTML = fields; $("formError").textContent = ""; $("submitModal").textContent = label;
  $("modalForm").onsubmit = async (event) => {
    event.preventDefault(); $("submitModal").disabled = true;
    try {await save(new FormData(event.target)); modal.close();} catch(e) {$("formError").textContent = e.message;}
    finally {$("submitModal").disabled = false;}
  };
  modal.showModal();
}
click("closeModal", () => modal.close());
async function profile(){state.user = await api("/me/");}
async function signIn(username,password){tokens(await post("/login/",{username,password},{public:true})); await profile(); state.page="catalog"; await render();}
function auth(register=false){
  promptForm(register ? "Створити обліковий запис" : "Увійти до Lector", field("username","Ім’я користувача","","text",'required autocomplete="username"')+field("password","Пароль","","password",register?'required minlength="12" autocomplete="new-password"':'required autocomplete="current-password"'),async data=>{
    const username=data.get("username"), password=data.get("password");
    if(register) await post("/register/",{username,password},{public:true});
    await signIn(username,password); toast(register?"Обліковий запис створено":"Ви увійшли");
  },register?"Зареєструватися":"Увійти");
}
async function navigate(page){state.page=page; state.course=null; state.offset=0; await render();}
function header(){
  $("topnav").innerHTML = state.user ? '<div class="row"><span class="user">'+escape(state.user.username)+' · '+names[state.user.role]+'</span><button class="outline" id="logout">Вийти</button></div>' : '<div class="row"><button class="outline" id="topLogin">Увійти</button><button class="primary" id="topRegister">Реєстрація</button></div>';
  click("topLogin",()=>auth()); click("topRegister",()=>auth(true));
  click("logout",async()=>{await profile(); await post("/logout/",{refresh:state.tokens.refresh}); tokens(null);state.user=null;state.page="catalog";await render();});
  const pages=[["catalog","▦","Каталог"],...(state.user?[["study","▤","Моє навчання"],["preview","▶","Відеоматеріали"],...(writer()?[["manage","✎","Керування курсами"]]:[]),...(state.user.role==="admin"?[["users","♙","Користувачі"]]:[])]:[])];
  $("nav").innerHTML=pages.map(([key,icon,label])=>'<button data-page="'+key+'" class="'+(state.page===key?"active":"")+'"><span class="navicon">'+icon+'</span>'+label+'</button>').join("");
  $("nav").querySelectorAll("button").forEach(el=>el.onclick=()=>navigate(el.dataset.page).catch(e=>toast(e.message)));
}
function guest(){
  main.innerHTML='<section class="hero"><div><span class="eyebrow">LECTOR / ОНЛАЙН-НАВЧАННЯ</span><h1>Навчайтеся у своєму темпі.</h1><p>Знаходьте курси, опрацьовуйте матеріали, проходьте тести та відстежуйте прогрес.</p><div class="row"><button class="primary" id="guestJoin">Створити акаунт</button><button class="outline" id="guestLogin">Увійти</button></div></div></section><h2>Ваш навчальний простір</h2><div class="stats"><article class="stat"><span class="tag">01</span><h3>Каталог курсів</h3><p>Знайдіть тему та оберіть курс.</p></article><article class="stat"><span class="tag">02</span><h3>Уроки й матеріали</h3><p>Читайте, переглядайте та завантажуйте файли.</p></article><article class="stat"><span class="tag">03</span><h3>Перевірка знань</h3><p>Виконуйте тести й відстежуйте результати.</p></article></div><section class="panel"><h2>Вхід до платформи</h2><p>Використовуйте власний акаунт або зареєструйтеся.</p><button class="outline" id="github">Увійти через GitHub</button></section>';
  click("guestJoin",()=>auth(true));click("guestLogin",()=>auth());click("github",()=>{if(document.body.dataset.oauth!=="true") throw Error("GitHub OAuth ще не налаштовано. Потрібні GITHUB_ID та GITHUB_SECRET."); location.href="/oauth/start/?web=1";});
}
const listAll = async (url) => {let result=[], next=url;while(next){const data=await api(next);result.push(...data.results);next=data.next?new URL(data.next).pathname+new URL(data.next).search:null;}return result;};
async function catalog(){
  const managing=state.page==="manage", studying=state.page==="study";
  let data;
  if(managing||studying){let all=await listAll("/courses/?limit=100&ordering="+state.order+"&search="+encodeURIComponent(state.search));all=all.filter(c=>managing?canEdit(c):state.user.enrollments.includes(c.id));data={count:all.length,results:all.slice(state.offset,state.offset+9)};}
  else data=await api("/courses/?limit=9&offset="+state.offset+"&ordering="+state.order+"&search="+encodeURIComponent(state.search));
  const title=managing?"Керування курсами":studying?"Моє навчання":"Каталог курсів";
  main.innerHTML=(!managing&&!studying?'<section class="hero"><div><span class="eyebrow">ПРОСТІР ЗНАНЬ</span><h1>Вітаємо, '+escape(state.user.username)+'!</h1><p>Відкрийте для себе нові теми та продовжуйте навчання у зручному темпі.</p><button class="primary" id="myStudy">Моє навчання →</button></div></section><div class="stats"><div class="stat"><span>У каталозі</span><b>'+data.count+'</b></div><div class="stat"><span>Мої курси</span><b>'+state.user.enrollments.length+'</b></div><div class="stat"><span>Пройдені уроки</span><b>'+state.user.completed.length+'</b></div></div>':'')+'<div class="row between"><div><span class="eyebrow">НАВЧАННЯ</span><h2>'+title+'</h2></div>'+(writer()?'<button class="primary" id="newCourse">+ Створити курс</button>':'')+'</div><form class="toolbar" id="filters"><input name="search" aria-label="Пошук курсів" placeholder="Пошук за назвою…" value="'+escape(state.search)+'"><select name="order" aria-label="Сортування"><option value="title">Назва А–Я</option><option value="-title">Назва Я–А</option><option value="-id">Нові спочатку</option></select><button class="outline">Знайти</button></form><div class="cards">'+data.results.map((c,i)=>{
    const completed=c.lessons.filter(l=>state.user.completed.includes(l.id)).length;
    return '<article class="card"><div class="cover '+["","alt","third"][i%3]+'"><b>'+escape(c.title.slice(0,2).toUpperCase())+'</b></div><div class="card-body"><span class="tag">'+(state.user.enrollments.includes(c.id)?"Ви записані":"Курс")+'</span><h3>'+escape(c.title)+'</h3><p>'+c.lessons.length+' уроків · викладач №'+c.teacher+'</p><div class="progress"><div style="width:'+(c.lessons.length?completed/c.lessons.length*100:0)+'%"></div></div><p>Прогрес '+completed+' / '+c.lessons.length+'</p><div class="row"><button class="primary" data-course="'+c.id+'">Відкрити →</button></div></div></article>';
  }).join("")+'</div>'+(data.count===0?'<div class="empty"><h3>Курсів поки немає</h3><p>Спробуйте змінити пошук або створіть новий курс, якщо маєте права.</p></div>':'')+'<div class="row between" style="margin-top:20px"><span class="muted">'+(data.count?state.offset+1:0)+'–'+Math.min(state.offset+9,data.count)+' із '+data.count+'</span><div class="row"><button id="prev" class="outline" '+(!state.offset?"disabled":"")+'>←</button><button id="next" class="outline" '+(state.offset+9>=data.count?"disabled":"")+'>→</button></div></div>';
  $("filters").order.value=state.order;
  $("filters").onsubmit=e=>{e.preventDefault();state.search=e.target.search.value;state.order=e.target.order.value;state.offset=0;render().catch(e=>toast(e.message));};
  click("myStudy",()=>navigate("study")); click("newCourse",()=>courseForm());click("prev",()=>{state.offset=Math.max(0,state.offset-9);return render();});click("next",()=>{state.offset+=9;return render();});
  main.querySelectorAll("[data-course]").forEach(el=>el.onclick=()=>openCourse(Number(el.dataset.course)).catch(e=>toast(e.message)));
}
function courseForm(course){
  promptForm(course?"Редагувати курс":"Створити курс",field("title","Назва курсу",course?.title,"text",'required maxlength="120"')+(state.user.role==="admin"?field("teacher","ID викладача",course?.teacher||state.user.id,"number",'required min="1"'): ""),async data=>{
    const value={title:data.get("title"),teacher:Number(data.get("teacher")||state.user.id)};
    const result=await api(course?"/courses/"+course.id+"/":"/courses/",course?"PATCH":"POST",value);await openCourse(result.id);toast("Курс збережено");
  });
}
async function openCourse(id){state.course=id;await render();}
async function lessonForm(course,lesson){
  promptForm(lesson?"Редагувати урок":"Новий урок",field("title","Назва",lesson?.title,"text",'required maxlength="120"')+field("body","Матеріал уроку",lesson?.body,"textarea"),async data=>{
    await api(lesson?"/lessons/"+lesson.id+"/":"/lessons/",lesson?"PATCH":"POST",{course:course.id,title:data.get("title"),body:data.get("body")});await openCourse(course.id);toast("Урок збережено");
  });
}
const lessonUrl=(id)=>"/lessons/"+id+"/";
async function coursePage(){
  const course=await api("/courses/"+state.course+"/");const edit=canEdit(course),enrolled=state.user.enrollments.includes(course.id);
  main.innerHTML='<button id="back" class="outline">← До курсів</button><section class="hero" style="margin-top:16px"><div><span class="eyebrow">КУРС · '+course.lessons.length+' УРОКІВ</span><h1>'+escape(course.title)+'</h1><p>Перегляньте навчальні матеріали та перевірте свої знання.</p><div class="row">'+(state.user.role==="student"?'<button id="enroll" class="primary" '+(enrolled?"disabled":"")+'>'+(enrolled?"✓ Ви записані":"Записатися на курс")+'</button>':'')+(edit?'<button id="editCourse" class="outline">Редагувати</button><button id="deleteCourse" class="danger">Видалити курс</button>':'')+'</div></div></section><div class="row between"><h2>Уроки</h2>'+(edit?'<button class="primary" id="newLesson">+ Додати урок</button>':'')+'</div>'+course.lessons.map((l,i)=>'<article class="lesson"><span class="number">УРОК '+String(i+1).padStart(2,"0")+(state.user.completed.includes(l.id)?" · ✓ ПРОЙДЕНО":"")+'</span><h3>'+escape(l.title)+'</h3><p class="lesson-body">'+escape(l.body||"Матеріал уроку ще не додано.")+'</p><div class="row"><button class="outline" data-download="'+l.id+'">↓ Завантажити матеріал</button>'+(enrolled?'<button class="soft" data-quiz="'+l.id+'">Пройти тест</button>':'')+(edit?'<button class="outline" data-edit="'+l.id+'">Редагувати</button><button class="outline" data-upload="'+l.id+'">Додати PDF/MP4</button><button class="outline" data-managequiz="'+l.id+'">Налаштувати тест</button><button class="danger" data-delete="'+l.id+'">Видалити</button>':'')+'</div><div id="quiz-'+l.id+'"></div></article>').join("")+(!course.lessons.length?'<div class="empty">У цьому курсі ще немає уроків.</div>':'');
  click("back",()=>navigate(state.page));click("enroll",async()=>{await post("/enroll/"+course.id+"/",{});await profile();await render();toast("Ви записані на курс");});
  click("editCourse",()=>courseForm(course));click("newLesson",()=>lessonForm(course));
  click("deleteCourse",async()=>{if(confirm("Видалити курс і всі його уроки?")){await api("/courses/"+course.id+"/","DELETE");await navigate("manage");toast("Курс видалено");}});
  function bind(name,fn){main.querySelectorAll("[data-"+name+"]").forEach(btn=>btn.onclick=()=>Promise.resolve().then(()=>fn(course.lessons.find(l=>l.id===Number(btn.getAttribute("data-"+name))))).catch(e=>toast(e.message)));}
  bind("edit",l=>lessonForm(course,l));bind("delete",async l=>{if(confirm("Видалити урок?")){await api(lessonUrl(l.id),"DELETE");await render();toast("Урок видалено");}});
  bind("download",async l=>{const file=await api(lessonUrl(l.id)+"download/","GET",undefined,{blob:true});const a=document.createElement("a");a.href=URL.createObjectURL(file.blob);const match=file.name?.match(/filename="?([^";]+)"?/);a.download=match?.[1]||"material";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);});
  bind("upload",l=>promptForm("Додати матеріал",field("file","PDF або MP4 (до 20 МіБ)","","file",'required accept=".pdf,.mp4"'),async data=>{await post(lessonUrl(l.id)+"upload/",data);toast("Матеріал завантажено");}));
  bind("managequiz",async l=>{const quiz=await api("/manage-quiz/"+l.id+"/");promptForm("Налаштування тесту",field("question","Питання",quiz?.question,"textarea","required")+field("answer","Правильна відповідь",quiz?.answer,"text",'required maxlength="200"'),async data=>{await api("/manage-quiz/"+l.id+"/","PUT",{question:data.get("question"),answer:data.get("answer")});toast("Тест збережено");});});
  bind("quiz",async l=>{const q=await api("/quiz/"+l.id+"/");const root=$("quiz-"+l.id);root.innerHTML='<form class="quiz"><h3>'+escape(q.question)+'</h3><p>'+(q.completed?"✓ Тест уже пройдено":"Введіть відповідь")+'</p><input name="answer" required maxlength="200" placeholder="Ваша відповідь"><button class="primary">Перевірити</button><p role="status"></p></form>';root.querySelector("form").onsubmit=async e=>{e.preventDefault();const status=e.target.querySelector("[role=status]");try{const r=await post("/quiz/"+l.id+"/",{answer:e.target.answer.value});status.textContent=r.correct?"Правильно! Прогрес збережено.":"Відповідь неправильна. Спробуйте ще.";await profile();}catch(err){status.textContent=err.message;}};});
}
async function users(){
  const data=await api("/people/");main.innerHTML='<span class="eyebrow">АДМІНІСТРУВАННЯ</span><h1>Користувачі</h1><p>Керуйте ролями користувачів платформи.</p><section class="panel tablewrap"><table class="table"><thead><tr><th>ID</th><th>Користувач</th><th>Роль</th><th>Дія</th></tr></thead><tbody>'+data.map(u=>'<tr><td>'+u.id+'</td><td>'+escape(u.username)+'</td><td><select id="role-'+u.id+'" '+(u.is_superuser||u.id===state.user.id?"disabled":"")+'>'+Object.entries(names).map(([v,n])=>'<option value="'+v+'" '+(u.role===v?"selected":"")+'>'+n+'</option>').join("")+'</select></td><td><button class="outline" data-user="'+u.id+'" '+(u.is_superuser||u.id===state.user.id?"disabled":"")+'>Зберегти</button></td></tr>').join("")+'</tbody></table></section>';
  main.querySelectorAll("[data-user]").forEach(btn=>btn.onclick=async()=>{try{const id=Number(btn.dataset.user);await api("/people/","PATCH",{id,role:$("role-"+id).value});toast("Роль збережено");}catch(e){toast(e.message);}});
}
function preview(){
  main.innerHTML='<span class="eyebrow">ІНТЕГРАЦІЇ</span><h1>Відеоматеріали</h1><section class="panel"><h2>YouTube · метадані</h2><p>Введіть 11-символьний ID відео. Сервер завантажить назву у фоновому режимі.</p><form id="videoForm"><input name="video" placeholder="dQw4w9WgXcQ" pattern="[A-Za-z0-9_-]{11}" required><button class="primary">Перевірити відео</button><p id="videoStatus" role="status"></p></form></section>';
  $("videoForm").onsubmit=async e=>{e.preventDefault();const video=e.target.video.value,button=e.target.querySelector("button");button.disabled=true;try{for(let i=0;i<10;i++){const r=await post("/preview/",{video});$("videoStatus").textContent=r.state==="ready"?"Назва: "+r.title:r.state==="pending"?"Обробка відео…":"Зовнішній сервіс недоступний. Спробуйте пізніше.";if(r.state!=="pending")break;await new Promise(resolve=>setTimeout(resolve,1000));}}catch(error){$("videoStatus").textContent=error.message;}finally{button.disabled=false;}};
}
async function render(){
  header(); if(!state.user)return guest();
  if(state.course)return coursePage();
  if(state.page==="users")return users();
  if(state.page==="preview")return preview();
  return catalog();
}
(async()=>{try{
  const oauth=document.getElementById("oauth-tokens");if(oauth){tokens(JSON.parse(oauth.textContent));history.replaceState(null,"","/");}
  if(state.tokens)try{await profile();}catch{tokens(null);}
  await render();
  const health=await api("/health","GET",undefined,{public:true});$("health").textContent=health.status==="ok"?"Сервер працює":"Перевірте сервер";
}catch(e){main.textContent=e.message;}})();

