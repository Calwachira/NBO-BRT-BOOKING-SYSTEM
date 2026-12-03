const $=s=>document.querySelector(s),api=(p,o)=>fetch('/api'+p,o).then(async r=>{const j=await r.json();if(!r.ok)throw new Error(typeof j.detail==='string'?j.detail:'Check your details and try again');return j});
const S={route:null,dir:'to_cbd',dep:null,routes:[]};
const iso=d=>d.toISOString().slice(0,10),today=new Date(Date.now()+3*36e5);
$('#date').min=iso(today);$('#date').max=iso(new Date(+today+30*864e5));$('#date').value=iso(today);
$('#pax').innerHTML=[1,2,3,4,5,6].map(n=>`<option>${n}</option>`).join('');
const dur=m=>m<90?m+' min':Math.floor(m/60)+'h '+(m%60)+'m';
const KES=n=>'KES '+n.toLocaleString();
async function init(){S.routes=await api('/routes');
 $('#routes').innerHTML=S.routes.map(r=>`<button class="rt" style="--c:${r.color}" data-id="${r.id}" aria-pressed="false"><b>${r.name}</b><small>CBD ↔ ${r.terminus} · ${r.length_km} km</small></button>`).join('');
 $('#routes').onclick=e=>{const b=e.target.closest('.rt');if(!b)return;S.route=S.routes.find(r=>r.id===b.dataset.id);
  document.querySelectorAll('.rt').forEach(x=>x.setAttribute('aria-pressed',x===b));S.sacco=S.route.saccos[0].name;renderSaccos();stops();};}
function stops(){if(!S.route)return;let s=[...S.route.stops];if(S.dir==='to_cbd')s.reverse();
 const o=s.map(n=>`<option>${n}</option>`).join('');$('#board').innerHTML=o;$('#alight').innerHTML=o;$('#alight').value=s[s.length-1];load();}
async function load(){S.dep=null;$('#pay').classList.add('hide');if(!S.route)return;
 const q=`route=${S.route.id}&direction=${S.dir}&date=${$('#date').value}`;
 const f=await api('/forecast?'+q);
 $('#bars').innerHTML=f.map(x=>`<i class="${x.level}" style="height:${Math.round(x.load*100)}%" title="${x.hour}:00 – ${x.level}"></i>`).join('');
 const b=$('#board').value,a=$('#alight').value,names=[...$('#board').options].map(o=>o.value);
 if(names.indexOf(b)>=names.indexOf(a)){$('#deps').innerHTML='<p class="err">Choose a boarding stop that comes before your destination.</p>';return;}
 try{const d=await api(`/departures?${q}&sacco=${encodeURIComponent(S.sacco)}&board=${encodeURIComponent(b)}&alight=${encodeURIComponent(a)}`);
  $('#rainNote').textContent=d.rain?'· rain expected':'';
  $('#deps').innerHTML=d.departures.length?d.departures.map(x=>`<button class="dep ${x.level}" data-dep="${x.dep}" data-fare="${x.fare}" aria-pressed="false" ${x.seats_left<1?'disabled':''}>
   <span class="t">${x.board_time}</span><span>Arrives ${x.arrive_time} · ${dur(x.minutes)}<small>${x.seats_left} seats left</small></span>
   <span><span class="price">${KES(x.fare)}</span><span class="tag">${x.level}</span></span></button>`).join(''):'<p class="note">No more departures today. Try another date.</p>';
 }catch(e){$('#deps').innerHTML=`<p class="err">${e.message}</p>`}}
$('#dir').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.dir=b.dataset.d;document.querySelectorAll('#dir button').forEach(x=>x.setAttribute('aria-pressed',x===b));stops();};
['date','board','alight'].forEach(i=>$('#'+i).onchange=load);
$('#deps').onclick=e=>{const b=e.target.closest('.dep');if(!b)return;S.dep=+b.dataset.dep;S.fare=+b.dataset.fare;
 document.querySelectorAll('.dep').forEach(x=>x.setAttribute('aria-pressed',x===b));$('#pay').classList.remove('hide');upd();$('#pay').scrollIntoView({behavior:'smooth'});};
const upd=()=>$('#go').textContent=`Pay ${KES(S.fare*$('#pax').value)} with M-Pesa`;$('#pax').onchange=upd;
$('#go').onclick=async()=>{$('#err').textContent='';$('#go').disabled=true;$('#go').textContent='Waiting for M-Pesa prompt…';
 try{await new Promise(r=>setTimeout(r,1400));
  const t=await api('/bookings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({route:S.route.id,sacco:S.sacco,direction:S.dir,date:$('#date').value,dep:S.dep,
   board:$('#board').value,alight:$('#alight').value,pax:+$('#pax').value,name:$('#name').value.trim(),phone:$('#phone').value.trim()})});
  show(t);}catch(e){$('#err').textContent=e.message;}$('#go').disabled=false;upd();};
function bars(ref){let x=4,o='';for(const ch of ref+'|'+ref){const c=ch.charCodeAt(0);for(let i=6;i>=0;i--){const w=(c>>i&1)?3:1.5;o+=`<rect x="${x}" width="${w}" height="50" fill="currentColor"/>`;x+=w+1.5}}
 return `<svg viewBox="0 0 ${x+4} 50" preserveAspectRatio="none" aria-label="Barcode ${ref}">${o}</svg>`}
function show(t){$('#flow').classList.add('hide');const v=t.status!=='confirmed';
 $('#ticketBox').innerHTML=`<div class="ticket ${v?'void':''}" style="--c:${t.color}"><div class="tk-h"><span>${t.sacco}</span><span>${v?'CANCELLED':'CONFIRMED'}</span></div>
 <div class="tk-b"><div class="big"><span>${t.board}</span><span>→</span><span>${t.alight}</span></div>
 <div><small>Passenger</small><b>${t.name}</b></div><div><small>Boarding time</small><b class="hr">${t.board_time}</b></div>
 <div><small>SACCO</small><b>${t.sacco}</b></div><div><small>Route</small><b>${t.route}</b></div>
 <div><small>Date</small><b>${t.date}</b></div><div><small>Arrives</small><b>${t.arrive_time}</b></div>
 <div><small>Seats (${t.pax})</small><b>${t.seats.join(', ')}</b></div><div><small>Paid</small><b>${KES(t.fare)}</b></div></div>
 <div class="tk-f"><img class="qr" src="/api/bookings/${t.ref}/qr.svg" alt="Ticket QR code ${t.ref}" width="170" height="170"><br><b>${t.ref}</b><br><small>M-Pesa ${t.pay_ref} · scan at the gate</small></div></div>
 <div class="row" style="max-width:520px;margin:auto"><button class="btn" onclick="print()">Print or save ticket</button>
 ${v?'':`<button class="ghost" id="cx">Cancel ticket</button>`}<button class="ghost" onclick="location.reload()">Book another</button></div><p class="err" id="cerr" style="text-align:center"></p>`;
 const c=$('#cx');if(c)c.onclick=async()=>{const p=prompt('Enter the phone number used to book');if(!p)return;
  try{show(await api(`/bookings/${t.ref}/cancel`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:p})}))}catch(e){$('#cerr').textContent=e.message}};
 scrollTo(0,0)}
$('#find').onsubmit=async e=>{e.preventDefault();try{show(await api('/bookings/'+encodeURIComponent($('#fref').value.trim())))}catch(x){alert(x.message)}};
function renderSaccos(){$('#saccos').innerHTML=S.route.saccos.map(s=>`<button class="sac" style="--c:${S.route.color}" data-n="${s.name}" aria-pressed="${s.name===S.sacco}"><b>${s.name}</b><small>${s.tier}</small></button>`).join('')}
$('#saccos').onclick=e=>{const b=e.target.closest('.sac');if(!b)return;S.sacco=b.dataset.n;renderSaccos();load();};
init();
