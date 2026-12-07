{
// Old links such as /services.html still open; show the clean address instead.
if(/(^|\.)victoriavonberg\.com$/.test(location.hostname)&&/\.html$/.test(location.pathname))
  history.replaceState(null,'',location.pathname.replace(/index\.html$/,'').replace(/\.html$/,'')+location.search+location.hash);
const b=document.querySelector('.menu'),n=document.getElementById('nav');
if(b)b.addEventListener('click',()=>{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
const f=document.getElementById('inquiry');
if(f)f.addEventListener('submit',async e=>{
  e.preventDefault();
  const s=f.querySelector('.status'),btn=f.querySelector('button[type=submit]'),say=(t,bad)=>{s.textContent=t;s.classList.toggle('bad',!!bad)};
  if(btn.disabled)return;
  if(!f.fullname.value.trim()||!f.email.checkValidity()||!f.email.value||!f.adult.checked){say('Please add your name, a valid email, and confirm the checkbox.',true);return}
  const d=new FormData(f),url='https://script.google.com/macros/s/AKfycbxLcrJBXYNZfnV9-lGBj3arhqVD3fp89eLcApnTWm84isDA0j11oSiFBIVazhyZa5UkKA/exec';
  if(!url){
    const body=['Name: '+d.get('fullname'),'Email: '+d.get('email'),'Phone: '+(d.get('phone')||''),'Format: '+d.get('format'),'Insurance: '+(d.get('insurance')||''),'',d.get('message')||''].join('\n');
    location.href='mailto:care@victoriavonberg.com?subject='+encodeURIComponent('New client inquiry')+'&body='+encodeURIComponent(body);
    say('Your email app should open with the message ready to send. If it does not, write to care@victoriavonberg.com or call (917) 536-3710.');return;
  }
  const label=btn.textContent;btn.disabled=true;btn.textContent='Sending…';say('');
  const stop=new AbortController(),timer=setTimeout(()=>stop.abort(),30000);
  try{
    const r=await fetch(url,{method:'POST',body:new URLSearchParams(d),signal:stop.signal}),j=await r.json();
    if(j.error==='invalid'){say('Please check your name and email address, then try again.',true);btn.disabled=false;btn.textContent=label;return}
    if(!j.ok)throw 0;
    const t=document.createElement('div');t.className='sent';t.tabIndex=-1;t.setAttribute('role','status');
    t.innerHTML='<h2>Thank you. Your inquiry has been sent.</h2><p>We will reply within one business day. If you need us sooner, call <a href="tel:+19175363710">(917) 536-3710</a>.</p><p>If you are in crisis, call or text <a href="tel:988">988</a> or call <a href="tel:911">911</a>.</p>';
    f.replaceWith(t);t.focus({preventScroll:true});t.scrollIntoView({block:'center'});
  }catch(x){
    say('Sorry, we could not confirm that your inquiry was sent. Please call (917) 536-3710 or write to care@victoriavonberg.com.',true);
    btn.disabled=false;btn.textContent=label;
  }finally{clearTimeout(timer)}
});
}