(function(){
  function setTokenToSwagger(token){
    try{
      const value = token.startsWith('Bearer ') ? token : 'Bearer ' + token;
      const authObj = {};
      authObj['bearerAuth'] = { name: 'bearerAuth', schema: { type: 'http', scheme: 'bearer', bearerFormat: 'JWT' }, value: value };
      if(window.ui && window.ui.authActions){
        window.ui.authActions.authorize(authObj);
      }
    }catch(e){/* ignore */}
  }

  function addUI(){
    const topbar = document.querySelector('.topbar') || document.body;
    const container = document.createElement('div');
    container.style = 'margin-left:10px;display:inline-block;align-items:center;';

    const input = document.createElement('input');
    input.placeholder = 'Collez JWT ici (avec ou sans "Bearer ")';
    input.style = 'width:320px;margin-right:6px;padding:4px;border-radius:4px;border:1px solid #ccc;';

    const btn = document.createElement('button');
    btn.innerText = 'Sauvegarder & Appliquer';
    btn.style = 'margin-right:6px;padding:4px 8px;';
    btn.onclick = function(){
      const t = input.value.trim();
      if(!t) return;
      const clean = t.replace(/^Bearer\s+/i,'');
      localStorage.setItem('swagger_token', clean);
      setTokenToSwagger(clean);
    };

    const clear = document.createElement('button');
    clear.innerText = 'Effacer';
    clear.style = 'padding:4px 8px;';
    clear.onclick = function(){
      localStorage.removeItem('swagger_token');
      input.value = '';
      try{ if(window.ui && window.ui.authActions){ window.ui.authActions.logout(); } }catch(e){}
    };

    container.appendChild(input);
    container.appendChild(btn);
    container.appendChild(clear);
    // try to append to right-most area in topbar
    topbar.appendChild(container);

    const stored = localStorage.getItem('swagger_token');
    if(stored){
      input.value = stored;
      setTokenToSwagger(stored);
    }
  }

  const interval = setInterval(function(){
    if(window.ui){ clearInterval(interval); addUI(); }
  }, 300);
})();
