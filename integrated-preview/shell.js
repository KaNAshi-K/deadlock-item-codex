'use strict';
(() => {
  const frame=document.getElementById('module'), future=document.getElementById('future');
  const routes={items:{src:'../docs/index.html',title:'Item encyclopedia'},heroes:{src:'../hero-preview/index.html',title:'Hero directory'},'build-lab':{src:'../build-lab/index.html',title:'Build Lab'},rankings:{src:'../analytics-preview/index.html',title:'Synthetic build rankings'},advisor:{src:'../counter-advisor/index.html',title:'Editorial counter advisor'},combat:{src:'../combat-preview/index.html',title:'Hypothetical combat calculator'},meta:{src:'../meta-preview/index.html',title:'Synthetic patch and meta history'},map:{src:'../map-preview/index.html',title:'Fictional interactive map'},learn:{src:'../learning-preview/index.html',title:'Learning Center'}};
  let view=null;
  function select(){const fragment=location.hash.slice(1),parts=fragment.split('?'),requested=parts[0],share=requested==='build-lab'?new URLSearchParams(parts.slice(1).join('?')).get('share'):null;const next=['items','heroes','build-lab','rankings','advisor','combat','meta','map','learn'].includes(requested)?requested:'items';
    document.querySelectorAll('[data-view]').forEach(a=>{const active=a.dataset.view===next;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
    const isFuture=false;future.hidden=true;frame.hidden=false;
    if(!isFuture&&(next!==view||(next==='build-lab'&&share))){frame.title=routes[next].title;const target=new URL(routes[next].src+(next==='build-lab'&&share?'#share='+encodeURIComponent(share):''),location.href).href;let current='';try{current=frame.contentWindow.location.href}catch{}if(current!==target)frame.src=target;}view=next;
  }
  frame.addEventListener('load',()=>{try{
    const doc=frame.contentDocument, pathname=frame.contentWindow.location.pathname;
    if(pathname.endsWith('/docs/index.html')&&view==='heroes')location.hash='#items';
    const style=doc.createElement('style');
    if(pathname.includes('/docs/')){
      style.textContent='.top .brand,.top .patch{display:none}.top{min-height:54px;height:auto;justify-content:flex-start;padding:6px 28px}.top nav{height:auto;order:0}';
      const nav=doc.querySelector('.top nav');if(nav)nav.setAttribute('aria-label','Item views');
    }else if(pathname.includes('/hero-preview/'))style.textContent='.top{display:none}';
    doc.head.append(style);
  }catch{}});
  window.addEventListener('hashchange',select);select();
})();
