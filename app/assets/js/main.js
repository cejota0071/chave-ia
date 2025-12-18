// ===== Índice (TOC) + Scrollspy + Voltar ao topo =====
(function(){
  const tocToggle = document.getElementById('tocToggle');
  const tocPanel  = document.getElementById('tocPanel');
  const tocClose  = document.getElementById('tocClose');
  const tocList   = document.getElementById('tocList');
  const backTop   = document.getElementById('backTop');

  if(!tocToggle || !tocPanel || !tocList || !backTop) return;

  // Coleta seções: aqui estou usando todos os H2 dentro do main/card
  const sections = Array.from(document.querySelectorAll('main h2'));
  // Gera IDs estáveis
  sections.forEach((h, idx)=>{
    if(!h.id){
      const base = h.textContent.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
                    .replace(/[^a-z0-9]+/g,'-').replace(/(^-|-$)/g,'');
      const id = base || ('sec-'+(idx+1));
      h.id = id;
    }
  });

  // Monta a lista do TOC
  tocList.innerHTML = sections.map(s=>{
    return `<li><a href="#${s.id}" data-id="${s.id}">${s.textContent}</a></li>`;
  }).join('');

  // Abre/fecha painel
  function openTOC(){
    tocPanel.classList.add('open');
    tocPanel.setAttribute('aria-hidden','false');
    tocToggle.setAttribute('aria-expanded','true');
  }
  function closeTOC(){
    tocPanel.classList.remove('open');
    tocPanel.setAttribute('aria-hidden','true');
    tocToggle.setAttribute('aria-expanded','false');
  }
  tocToggle.addEventListener('click', ()=>{
    if(tocPanel.classList.contains('open')) closeTOC(); else openTOC();
  });
  tocClose.addEventListener('click', closeTOC);
  // Fecha clicando fora
  document.addEventListener('click', (e)=>{
    if(!tocPanel.classList.contains('open')) return;
    const inside = e.target.closest('#tocPanel') || e.target.closest('#tocToggle');
    if(!inside) closeTOC();
  });

  // Navegação suave + fecha TOC ao clicar
  tocList.addEventListener('click', (e)=>{
    const a = e.target.closest('a[href^="#"]');
    if(!a) return;
    e.preventDefault();
    const id = a.getAttribute('href');
    const el = document.querySelector(id);
    if(el){
      el.scrollIntoView({behavior:'smooth', block:'start'});
      closeTOC();
      history.replaceState(null,'',id); // URL amigável
    }
  });

  // Scrollspy com IntersectionObserver
  const links = Array.from(tocList.querySelectorAll('a'));
  const byId = Object.fromEntries(links.map(a=>[a.dataset.id, a]));
  const obs = new IntersectionObserver((entries)=>{
    entries.forEach(en=>{
      if(en.isIntersecting){
        links.forEach(l=>l.classList.remove('active'));
        const a = byId[en.target.id];
        if(a) a.classList.add('active');
      }
    });
  }, { rootMargin: '-35% 0px -55% 0px', threshold: 0.01 });
  sections.forEach(s=>obs.observe(s));

  // Botão voltar ao topo
  function toggleBackTop(){
    if(window.scrollY > 400) backTop.classList.add('show');
    else backTop.classList.remove('show');
  }
  toggleBackTop();
  window.addEventListener('scroll', toggleBackTop);
  backTop.addEventListener('click', ()=>{
    window.scrollTo({top:0, behavior:'smooth'});
  });
})();