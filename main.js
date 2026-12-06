{
// Old links such as /services.html still open; show the clean address instead.
if(/(^|\.)victoriavonberg\.com$/.test(location.hostname)&&/\.html$/.test(location.pathname))
  history.replaceState(null,'',location.pathname.replace(/index\.html$/,'').replace(/\.html$/,'')+location.search+location.hash);
const b=document.querySelector('.menu'),n=document.getElementById('nav');
if(b)b.addEventListener('click',()=>{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
const f=document.getElementById('inquiry');
if(f)f.addEventListener('submit',e=>{
  e.preventDefault();
  const s=f.querySelector('.status');
  if(!f.fullname.value.trim()||!f.email.checkValidity()||!f.email.value||!f.adult.checked){s.textContent='Please add your name, a valid email, and confirm the checkbox.';return}
  const d=new FormData(f),body=['Name: '+d.get('fullname'),'Email: '+d.get('email'),'Phone: '+(d.get('phone')||''),'Format: '+d.get('format'),'Insurance: '+(d.get('insurance')||''),'',d.get('message')||''].join('\n');
  location.href='mailto:care@victoriavonberg.com?subject='+encodeURIComponent('New client inquiry: '+d.get('fullname'))+'&body='+encodeURIComponent(body);
  s.textContent='Your email app should open with the message ready to send. If it does not, write to care@victoriavonberg.com or call (917) 536-3710.';
});
}