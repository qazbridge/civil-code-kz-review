(function(){
  var API='https://civil-code-comments.bagdat.workers.dev/comments';
  function setupComments(){
    var cards=document.querySelectorAll('.question-card');if(!cards.length)return;
    var store={};function get(k){try{return localStorage.getItem(k)||'';}catch(e){return '';}}function set(k,v){try{localStorage.setItem(k,v);}catch(e){}}
    var fmt=function(s){try{return new Date(s).toLocaleDateString('ru-RU',{day:'numeric',month:'long',year:'numeric'});}catch(e){return s;}};
    function render(li,c){li.innerHTML='';var m=document.createElement('div');m.className='cmts-meta';var b=document.createElement('b');b.textContent=c.name||'Без имени';m.appendChild(b);m.appendChild(document.createTextNode((c.role?', '+c.role:'')+' · '+fmt(c.created)));var t=document.createElement('div');t.className='cmts-body';t.textContent=c.body;li.appendChild(m);li.appendChild(t);}
    var boxes={};
    cards.forEach(function(card){
      var h=card.querySelector('h2[id^="vopros-"]');if(!h)return;var id=h.id;
      var s=document.createElement('div');s.className='cmts';
      s.innerHTML='<h3>Мнения юристов <span class="cmts-n"></span></h3><p class="cmts-empty">Пока никто не ответил. Будьте первым.</p><ul class="cmts-list"></ul>'+
      '<form novalidate><input name="name" id="'+id+'-name" maxlength="80" placeholder="Ваше имя" autocomplete="name" required><input name="role" id="'+id+'-role" maxlength="80" placeholder="Кто вы: адвокат, юрист компании, учёный (необязательно)">'+
      '<textarea name="body" id="'+id+'-body" maxlength="4000" required placeholder="Ваше мнение по этому вопросу"></textarea><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'+
      '<div class="cmts-row"><button type="submit">Опубликовать</button><span class="cmts-status" role="status"></span></div>'+
      '<p class="cmts-note">Регистрация не нужна, достаточно имени. Комментарий сразу появится на сайте и будет виден всем. Не указывайте персональные данные клиентов.</p></form>';
      card.appendChild(s);boxes[id]=s;
      var f=s.querySelector('form');f.name.value=get('cc-name');f.role.value=get('cc-role');
      f.addEventListener('submit',function(e){e.preventDefault();var st=s.querySelector('.cmts-status'),btn=f.querySelector('button');
        var body=f.body.value.trim();if(f.name.value.trim().length<2){st.textContent='Укажите имя.';f.name.focus();return;}if(body.length<3){st.textContent='Напишите хотя бы пару слов.';f.body.focus();return;}
        btn.disabled=true;st.textContent='Отправляем…';set('cc-name',f.name.value.trim());set('cc-role',f.role.value.trim());
        fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({page:'voprosy',item:id,name:f.name.value,role:f.role.value,body:body,website:f.website.value})})
        .then(function(r){return r.json().then(function(d){return{ok:r.ok,status:r.status,d:d};});})
        .then(function(x){btn.disabled=false;if(x.ok&&x.d.comment){add(id,x.d.comment);f.body.value='';st.textContent='Опубликовано. Спасибо!';}
          else st.textContent=x.status===429?'Слишком много комментариев подряд. Попробуйте через 10 минут.':'Не удалось отправить. Попробуйте ещё раз.';})
        .catch(function(){btn.disabled=false;st.textContent='Нет связи с сервером. Попробуйте позже.';});
      });
    });
    function add(id,c){var s=boxes[id];if(!s)return;var ul=s.querySelector('.cmts-list'),li=document.createElement('li');render(li,c);ul.appendChild(li);
      s.querySelector('.cmts-empty').hidden=true;s.querySelector('.cmts-n').textContent='('+ul.children.length+')';}
    fetch(API+'?page=voprosy').then(function(r){return r.json();}).then(function(d){(d.comments||[]).forEach(function(c){add(c.item,c);});}).catch(function(){});
  }
  var prose=document.querySelector('.prose'); if(!prose) return;
  prose.querySelectorAll('table').forEach(function(t){var w=document.createElement('div');w.className='table-wrap';t.parentNode.insertBefore(w,t);w.appendChild(t);});
  prose.querySelectorAll('h2[id^="vopros-"]').forEach(function(h){
    var card=document.createElement('section'),node=h;card.className='question-card';h.parentNode.insertBefore(card,h);
    while(node&&node.tagName!=='HR'){var next=node.nextSibling;card.appendChild(node);node=next;}
    if(node)node.remove();
    var q=card.querySelector('h2 + p, h2 + * + p');var first=card.querySelector('p');if(first)first.classList.add('q-main');
    card.querySelectorAll('p').forEach(function(p){if(/^Заключение юриста:?\s*$/.test(p.textContent.trim()))p.remove();});
  });
  setupComments();
  var h2=prose.querySelectorAll('h2');
  if(h2.length>=4&&document.body.dataset.toc!=='0'){
    var box=document.createElement('details');box.className='toc';box.open=window.innerWidth>900;
    var s=document.createElement('summary');s.textContent='На этой странице';box.appendChild(s);
    var ol=document.createElement('ol');
    h2.forEach(function(h,i){if(!h.id)h.id='r'+i;var li=document.createElement('li'),a=document.createElement('a');a.href='#'+h.id;a.textContent=h.textContent;li.appendChild(a);ol.appendChild(li);});
    box.appendChild(ol);var h1=prose.querySelector('h1');var anchor=h1&&h1.nextElementSibling&&h1.nextElementSibling.tagName==='P'?h1.nextElementSibling:h1;
    (anchor||prose.firstChild).insertAdjacentElement('afterend',box);
  }
  var FATE={keep:'сохранить',simplify:'упростить',repeal:'признать утратившей силу',add:'добавить'};
  var RE=/(ст\.|стать[яиеюей]{1,2})\s(\d{1,4}(?:-\d{1,2})?)(?![\d,-])/g;
  var OTHER=/^[^.;]{0,25}(ПК|Закон|закон|Кодекса об|Кодекс об|Правил|приказ|AIFC|Limitation|Constitution|Конституц|УК|ГПК|НК|АППК)/;
  var walker=document.createTreeWalker(prose,NodeFilter.SHOW_TEXT,{acceptNode:function(n){var p=n.parentNode;if(!p||p.closest('a,button,code,pre,.pop,h1'))return NodeFilter.FILTER_REJECT;return RE.test(n.nodeValue)?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP;}});
  var nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
  if(!nodes.length) return;
  fetch(window.STATI_URL).then(function(r){return r.json();}).then(function(D){
    nodes.forEach(function(n){
      var t=n.nodeValue,out=document.createDocumentFragment(),last=0,m;RE.lastIndex=0;var changed=false;
      while((m=RE.exec(t))){
        var num=m[2],after=t.slice(m.index+m[0].length);
        if(!D[num]||OTHER.test(after))continue;
        out.appendChild(document.createTextNode(t.slice(last,m.index)));
        var b=document.createElement('button');b.type='button';b.className='art';b.textContent=m[0];b.dataset.n=num;b.setAttribute('popovertarget','art-pop');
        out.appendChild(b);last=m.index+m[0].length;changed=true;
      }
      if(!changed)return;out.appendChild(document.createTextNode(t.slice(last)));n.parentNode.replaceChild(out,n);
    });
    var pop=document.getElementById('art-pop');
    prose.addEventListener('click',function(e){
      var b=e.target.closest('button.art');if(!b)return;var a=D[b.dataset.n];
      var code=a[2]==='о'?'K940001000_':'K990000409_';
      pop.querySelector('.pop-h').textContent='Статья '+b.dataset.n+' ГК. '+a[0];
      var body='<p class="pop-m">'+(a[2]==='о'?'Общая часть':'Особенная часть')+'</p><p><strong>Предложение:</strong> '+FATE[a[1]]+'.</p>';
      if(a[3])body+='<p>'+a[3].replace(/[<>&]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;'}[c];})+'</p>';
      body+='<p><a href="https://adilet.zan.kz/rus/docs/'+code+'" target="_blank" rel="noopener">Текст кодекса на adilet.zan.kz</a></p>';
      pop.querySelector('.pop-b').innerHTML=body;
    });
  }).catch(function(){});
})();
(function(){
  var t=[...document.querySelectorAll('.prose table')].find(function(x){var h=x.querySelector('th:nth-child(3)');return h&&h.textContent.trim()==='Решение'&&x.rows.length>100;});
  if(!t)return;t.classList.add('dec');
  var rows=[...t.tBodies[0].rows],cnt={};rows.forEach(function(r){var f=r.cells[2].textContent.trim();r.dataset.f=f;r.cells[2].classList.add('f-'+(f==='упростить'?'s':f==='добавить'?'a':'r'));cnt[f]=(cnt[f]||0)+1;});
  var bar=document.createElement('div');bar.className='filters';
  var opts=[['','Все',rows.length],['упростить','Упростить',cnt['упростить']||0],['утратить силу','Утратить силу',cnt['утратить силу']||0],['добавить','Добавить',cnt['добавить']||0]];
  var cur='',q='';
  function apply(){var n=0;rows.forEach(function(r){var ok=(!cur||r.dataset.f===cur)&&(!q||(r.cells[0].textContent+' '+r.cells[1].textContent).toLowerCase().indexOf(q)>=0);r.hidden=!ok;if(ok)n++;});info.textContent='Показано: '+n;}
  opts.forEach(function(o,i){var b=document.createElement('button');b.type='button';b.textContent=o[1]+' ('+o[2]+')';b.setAttribute('aria-pressed',i===0?'true':'false');b.addEventListener('click',function(){cur=o[0];bar.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed','false');});b.setAttribute('aria-pressed','true');apply();});bar.appendChild(b);});
  var inp=document.createElement('input');inp.type='search';inp.id='dec-search';inp.placeholder='Номер или название статьи';inp.setAttribute('aria-label','Поиск статьи');inp.addEventListener('input',function(){q=inp.value.trim().toLowerCase();apply();});bar.appendChild(inp);
  var info=document.createElement('span');info.className='filters-info';bar.appendChild(info);
  var wrap=t.closest('.table-wrap')||t;wrap.parentNode.insertBefore(bar,wrap);apply();
})();

(function(){
  var b=document.getElementById('tab-benchmark'),s=document.getElementById('tab-spravka');if(!b||!s)return;
  var nb=document.querySelector('.topnav a[href$="#benchmark"]'),ns=nb&&document.querySelector('.topnav a[href="'+nb.getAttribute('href').split('#')[0]+'"]');
  function mark(){if(!nb||!ns)return;var on=b.checked;if(on){nb.setAttribute('aria-current','page');ns.removeAttribute('aria-current');}else{ns.setAttribute('aria-current','page');nb.removeAttribute('aria-current');}}
  function sync(){if(location.hash==='#benchmark'){b.checked=true;window.scrollTo(0,0);}mark();}
  sync();window.addEventListener('hashchange',sync);
  b.addEventListener('change',function(){if(b.checked)history.replaceState(null,'','#benchmark');mark();});
  s.addEventListener('change',function(){if(s.checked)history.replaceState(null,'',location.pathname);mark();});
})();
