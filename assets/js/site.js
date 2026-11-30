(function(){
  var prose=document.querySelector('.prose'); if(!prose) return;
  prose.querySelectorAll('table').forEach(function(t){var w=document.createElement('div');w.className='table-wrap';t.parentNode.insertBefore(w,t);w.appendChild(t);});
  prose.querySelectorAll('h2[id^="vopros-"]').forEach(function(h){
    var card=document.createElement('section'),node=h;card.className='question-card';h.parentNode.insertBefore(card,h);
    while(node&&node.tagName!=='HR'){var next=node.nextSibling;card.appendChild(node);node=next;}
    if(node)node.remove();
  });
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
