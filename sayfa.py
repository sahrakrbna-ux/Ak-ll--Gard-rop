"""Web arayuzunun HTML, CSS ve JavaScript kodu."""
SAYFA = r"""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Akıllı Gardırop</title>
<style>
*{box-sizing:border-box}
body{margin:0;color:#3b2340;font:15px "Trebuchet MS",system-ui,sans-serif;min-height:100vh;
 background:radial-gradient(#fff6 2px,transparent 3px) 0 0/34px 34px,linear-gradient(160deg,#ffd9e8,#e6dcff 55%,#cfeeff)}
main{max-width:1100px;margin:auto;padding:16px}
h1{margin:6px 0;text-align:center;font:italic 34px Georgia,serif;color:#8a2f6b}
.bar{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center;margin:10px 0;padding:12px;background:#fffc;border-radius:18px;box-shadow:0 6px 18px #7a3b7a26}
button,input,select{font:inherit;color:inherit;border:2px solid #e3c4ee;border-radius:99px;padding:7px 14px;background:#fff}
button{cursor:pointer;transition:transform .15s}button:hover{transform:translateY(-3px)}
button.a{background:linear-gradient(135deg,#c2306f,#6a45d9);border:0;color:#fff;font-weight:bold}
.sahne{overflow-x:clip;display:flex;flex-wrap:wrap;gap:30px;justify-content:center;align-items:flex-end;margin:28px 0}
.dolap{flex:1 1 560px;max-width:720px;perspective:1400px;padding:16px 16px 22px;background:linear-gradient(90deg,#8b5330,#b9774a 50%,#8b5330);border-radius:20px 20px 8px 8px;box-shadow:12px 16px 0 #5d341c,0 36px 40px #0004;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.goz{position:relative;height:430px;transform-style:preserve-3d}
.ic{height:100%;overflow:auto;border-radius:8px;background:linear-gradient(#3d2314,#6b4128);box-shadow:inset 0 0 40px #000a;padding:8px}
.boru{height:7px;margin:34px 0 -4px;background:linear-gradient(#fff,#8c8c96);border-radius:4px}
.askilar{display:flex;flex-wrap:wrap;justify-content:center;gap:4px}
.giysi{width:104px;padding:0 2px 6px;border:0;border-radius:12px;background:none;color:#fff;font-size:12px;transform-origin:top center}
.giysi:hover{animation:salla 1s infinite;transform:none}.giysi.secili{background:#fff3;outline:2px dashed #ffe08a}
.giysi svg{display:block;width:84px;height:92px;margin:auto;filter:drop-shadow(4px 6px 3px #0007)}
@keyframes salla{25%{rotate:5deg}75%{rotate:-5deg}}
.kapak{position:absolute;inset:0;border-radius:8px;border:8px double #7a4526;padding:0;background:repeating-linear-gradient(92deg,#c98a57 0 9px,#bd7d4b 9px 13px);transition:transform 1.1s cubic-bezier(.6,0,.2,1);transform-origin:left;backface-visibility:hidden;font:bold 22px Georgia,serif;color:#4a2410}
.kapak.sag{transform-origin:right}
.kapak:after{content:"";position:absolute;top:48%;right:14px;width:16px;height:16px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fff7c2,#b8860b)}
.kapak.sag:after{left:14px;right:auto}.kapak:hover{transform:rotateY(-14deg)}.kapak.sag:hover{transform:rotateY(14deg)}
.acik .kapak{transform:rotateY(-108deg);pointer-events:none}.acik .kapak.sag{transform:rotateY(108deg)}
.makine{width:240px;padding:14px;border-radius:22px;background:linear-gradient(135deg,#fff,#cdd6e6);box-shadow:10px 12px 0 #9aa6bd,0 26px 28px #0003;text-align:center}
.panel{display:flex;justify-content:space-between;margin-bottom:10px;font-size:22px}
.cam{width:190px;height:190px;margin:auto;border-radius:50%;border:14px solid #8d99ae;overflow:hidden;position:relative;background:radial-gradient(circle at 35% 30%,#fff,#8fd3ff 40%,#2a6f9e)}
.tambur{position:absolute;inset:0}.tambur svg{position:absolute;width:82px;height:86px;left:40px;top:38px}
.dolu .tambur{animation:don 2.4s linear infinite}@keyframes don{to{rotate:360deg}}
#kuyruk{margin:10px 0;padding-left:22px;text-align:left}
#metin{width:100%;display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
.kart{min-width:240px;padding:14px 18px;border-radius:16px;background:linear-gradient(160deg,#fff,#fdeef7);border-top:6px solid #ff6fa8;box-shadow:0 6px 16px #7a3b7a30}
.kart h2{font-size:1em;margin:0 0 8px;color:#8a2f6b}.kart div{display:flex;justify-content:space-between;gap:16px;padding:3px 0;border-bottom:1px dashed #e3c4ee}
.lab{flex-direction:column;align-items:stretch}
.lab summary{cursor:pointer;font-weight:bold;color:#8a2f6b;text-align:center;font-size:16px}
.lab-btns{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:10px 0}
.lab-out{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:8px}
.lab-tablo{width:100%;border-collapse:collapse;font-size:13px}
.lab-tablo td{padding:5px 8px;border-bottom:1px dashed #e3c4ee}
.lab-tablo td:first-child{font-weight:bold;color:#5a265f}
.not{width:100%;margin:0;text-align:center}.kucuk{font-size:12px;opacity:.65}
.su{position:absolute;left:-50%;width:200%;height:200%;top:55%;border-radius:43%;background:#1f8fd680;animation:don 5s linear infinite}
.kopuk{position:absolute;bottom:8px;width:100%;text-align:center;opacity:0}.dolu .kopuk{opacity:1}
:focus-visible{outline:3px solid #2b1a8c;outline-offset:2px}.ic :focus-visible{outline-color:#ffe08a}
.acik .kapak{visibility:hidden;transition:transform 1.1s,visibility 0s 1.1s}
#kuyruk button{border:0;background:none;padding:2px 6px}
.kart{max-width:100%;overflow-x:auto;overflow-wrap:anywhere}input{max-width:100%}
.alt{display:block;text-align:center;color:#8a2f6b}
@media(max-width:560px){.dolap{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style><main><h1>✨ Akıllı Gardırobum ✨</h1>
<div class="bar"><b id="hava" role="status"></b><button data-k="yenile">🌤️ Yenile</button></div>
<div class="bar"><select id="ortam" aria-label="Ortam"><option>Okul</option><option>Spor</option></select><select id="grup" aria-label="Kıyafet grubu"></select>
<button class="a" data-k="oner">💡 Kombin öner</button><button data-k="gardiroptakiler">👗 Gardıroptakiler</button><button data-k="geri">↩️ Geri al</button><button data-k="ileri">↪️ İleri al</button><button id="hepsi">🚪 Dolabı aç / kapat</button></div>
<div class="sahne"><div class="dolap" id="dolap"></div>
<div class="makine"><div class="panel">🧼 <b>Çamaşır</b> 🫧</div><div class="cam" id="cam"><div class="tambur" id="tambur"></div><div class="su"></div><div class="kopuk">🫧🫧🫧</div></div>
<ol id="kuyruk"></ol><button data-k="yika">🧺 Yıkamaya at</button> <button data-k="temizle">✅ Seçileni al</button> <button data-k="fifo">⏮️ İlkini al</button></div></div>
<div class="bar"><input id="ad" aria-label="Parça adı" placeholder="Parça adı (ya da askıdan tıkla)" maxlength="60" size="30">
<select id="mevsim" aria-label="Mevsim"><option value="">Mevsim</option><option value="yaz">Yazlık</option><option value="kis">Kışlık</option><option value="ikisi">İkisi de</option></select>
<select id="tur" aria-label="Parça türü"><option value="">Tür</option><option value="dis">Dış giyim</option><option value="ust">Üst giyim</option><option value="alt">Alt giyim</option><option value="ayakkabi">Ayakkabı</option></select>
<button class="a" data-k="ekle">➕ Ekle</button><button data-k="cikar">➖ Çıkar</button><button data-k="giydim">👗 Bunu giydim</button><button data-k="uyumlu">🕸️ Uyumlu (Graf BFS)</button></div>
<div class="bar" style="flex-direction:column"><div id="metin" aria-live="polite"></div><button class="a" data-k="sirala" id="sirala-alt" hidden>🔤 Sırala</button></div>
<details class="bar lab" id="lab"><summary>🧪 Veri Yapıları Laboratuvarı</summary>
<div class="lab-btns">
<button data-k="lab_sirala">📊 Sıralama kıyası (n vs 600)</button>
<button data-k="lab_arama">🔎 Arama / İndeks maliyeti</button>
<button data-k="lab_hollanda">🇳🇱 Hollanda Bayrağı (3'lü bölüm)</button>
<button data-k="lab_bloom">🎯 Bloom Filter kontrolü</button>
<button data-k="lab_hash">🧩 Hash + DLL LRU + Graf</button>
<button data-k="lab_huffman">🗜️ Huffman sıkıştırma</button>
</div><div id="lab-out" class="lab-out" aria-live="polite"></div></details>
<a class="alt" href="https://open-meteo.com/" target="_blank" rel="noopener">Weather data by Open-Meteo.com</a></main>
<script>
const $=i=>document.getElementById(i);
const SEKIL={"Dış giyim":"M30 24L44 18 50 28 56 18 70 24 86 62 74 67 68 48V96H32V48L26 67 14 62Z",
"Üst giyim":"M30 24L42 19Q50 30 58 19L70 24 88 42 76 54 68 47V90H32V47L24 54 12 42Z",
"Alt giyim":"M32 20H68L76 96H56L50 48 44 96H24Z",
"Ayakkabı":"M16 40H42L52 58Q86 62 88 76V84H16Z",
"Aksesuar":"M22 70Q22 26 50 26T78 70L94 76V82H14V74Z"};
const RENK=['#ff6b81','#ffa94d','#ffd43b','#69db7c','#4dabf7','#9775fa','#f783ac','#38d9a9'];
const SOZLUK={Kalin:'Kalın',Sisirme:'Şişirme',Kapusonlu:'Kapüşonlu',Kase:'Kaşe',Bogazli:'Boğazlı',Kumas:'Kumaş',Sik:'Şık',Sicak:'Sıcak',Iclik:'İçlik',Kis:'Kış',Dis:'Dış',Mekan:'Mekân',Yuruyus:'Yürüyüş',Ayakkabisi:'Ayakkabısı',Ayakkabi:'Ayakkabı',Fermuarli:'Fermuarlı',Tisort:'Tişört',Ince:'İnce',Hirka:'Hırka',Gunluk:'Günlük',Gomlek:'Gömlek',Yazlik:'Yazlık',Sort:'Şort',Corap:'Çorap',Acik:'Açık',Sapka:'Şapka',Kosu:'Koşu'};
const tr=m=>m.replace(/[A-Za-z]+/g,k=>SOZLUK[k]||k);
const yol=(d,f,c='#0006',w=2)=>'<path d="'+d+'" fill="'+f+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round"/>';
function ciz(ad,tur,askisiz){let n=0;for(const c of ad)n=(n*31+c.charCodeAt(0))%997;
 const r=RENK[n%8],a=ad.toLowerCase(),var_=k=>new RegExp(k).test(a);
 let g=yol(SEKIL[tur]||SEKIL.Aksesuar,r);
 if(tur==='Dış giyim'){g+=yol('M50 30V95','none','#333',2)+yol('M38 17L50 32 62 17 56 14 50 24 44 14Z',r);
  g+=var_('mont')?yol('M32 46Q50 52 68 46M32 62Q50 68 68 62M32 78Q50 84 68 78','none','#0005',3):[46,60,74].map(y=>'<circle cx="56" cy="'+y+'" r="3" fill="#fff"/>').join('')}
 else if(tur==='Üst giyim'){if(var_('sweat|polar|kapu'))g+=yol('M36 22Q50 0 64 22Q50 42 36 22Z',r)+yol('M38 66H62L68 82H32Z','#0002')+yol('M45 34V50M55 34V50','none','#fff');
  else if(var_('gomlek'))g+=yol('M50 26V90','none')+yol('M40 19L50 30 60 19','#fff');else g+=yol('M41 20Q50 32 59 20','none','#fff',4)}
 else if(tur==='Alt giyim'){g=yol(var_('sort')?'M32 20H68L76 62H54L50 48 46 62H24Z':SEKIL[tur],r)+yol('M32 28H68M50 28V46M34 30Q36 42 44 40M66 30Q64 42 56 40','none')}
 else if(tur==='Ayakkabı'){if(var_('bot|bilekli'))g=yol('M26 22H54V58Q86 62 88 78H26Z',r)+yol('M24 78H90V88H24Z','#3b2a22')+yol('M44 32L54 36M44 44L54 48M44 56L56 60','none','#fff',3);
  else if(var_('babet'))g=yol('M12 70Q20 54 36 64Q50 74 88 68V80H12Z',r)+yol('M36 64l-7-5v10zM36 64l7-5v10z','#fff');
  else g=yol('M14 48L34 46Q48 66 72 64Q90 66 90 78H12Z',r)+yol('M10 76H92Q90 90 78 88H14Z','#fff')+yol('M38 54L48 50M46 61L56 56M56 65L64 60','none','#fff',3)}
 else{if(var_('bere'))g=yol('M22 70Q22 24 50 24T78 70Z',r)+yol('M18 68H82V84H18Z','#fff')+'<circle cx="50" cy="20" r="10" fill="#fff"/>';
  else if(var_('corap'))g=yol('M38 20H62V58L80 74Q84 90 66 88L38 66Z',r)+yol('M38 30H62','none','#fff',5)}
 const aski=askisiz||tur==='Ayakkabı'||tur==='Aksesuar'?'':yol('M50 20V10q0-8 7-6M50 14L28 25H72Z','none','#ddd',3);
 return '<svg viewBox="0 0 100 100">'+aski+g+'</svg>'}
function bloklar(m){const s=m.split('\n'),c=[];let k=null;
 if(m.startsWith('KIYAFETLER')){const i=s.lastIndexOf('');const j=s.slice(0,-1).lastIndexOf('');return j>0?[{not:tr(s.slice(j+1,i).join(' '))}]:[]}
 for(let i=0;i<s.length;i++){const l=s[i];if(!l||/^[=-]+$/.test(l)){if(!l)k=null;continue}
  if(/^[-=]+$/.test(s[i+1]||'')&&!l.startsWith('LRU')){k={baslik:tr(l),satirlar:[]};c.push(k)}
  else if(k&&l.startsWith('  '))k.satirlar.push(tr(l.trim()).split(/: (.*)/).filter(Boolean));
  else c.push({not:tr(l.replace(/^\[[^\]]*\] */,'')),kucuk:/LRU|Kiyas|Sistem/.test(l)})}
 return c}
function yaz(m){$('metin').replaceChildren(...bloklar(m).map(b=>{const el=(t,y,c)=>{const e=document.createElement(t);if(y)e.textContent=y;if(c)e.className=c;return e};
 if(b.not!==undefined)return el('p',b.not,'not'+(b.kucuk?' kucuk':''));
 const k=el('div','','kart');k.append(el('h2',b.baslik));
 for(const p of b.satirlar){const d=el('div');d.append(...p.map((x,i)=>el(i?'b':'span',x)));k.append(d)}return k}));
 $('metin').parentElement.hidden=!$('metin').children.length;
 $('sirala-alt').hidden=!m.startsWith('GARDIROPTAKİ TÜM KIYAFETLER')}
let acik=[false,false],turler={},yoklama;
function gozler(d){$('dolap').replaceChildren(...d.dolaplar.map((x,i)=>{
 const g=document.createElement('div');g.className='goz'+(acik[i]?' acik':'');
 g.innerHTML='<div class="ic"'+(acik[i]?'':' inert')+'><div class="boru"></div><div class="askilar"></div></div><button class="kapak'+(i?' sag':'')+'"></button>';
 const k=g.querySelector('.kapak');k.textContent=(i?'☀️ ':'❄️ ')+x.baslik;k.onclick=()=>{acik[i]=true;g.classList.add('acik');g.querySelector('.ic').inert=false;g.querySelector('.giysi')?.focus({preventScroll:true})};
 for(const [ad,tur] of x.parcalar){turler[ad]=tur;const b=document.createElement('button');b.className='giysi';b.setAttribute('aria-pressed','false');b.innerHTML=ciz(ad,tur);b.append(tr(ad));
  if(d.kuyruk.includes(ad)){b.style.opacity=.35;b.append(' 🧺')}
  b.onclick=()=>{$('ad').value=ad;document.querySelectorAll('.secili').forEach(e=>{e.classList.remove('secili');e.setAttribute('aria-pressed','false')});b.classList.add('secili');b.setAttribute('aria-pressed','true')};
  g.querySelector('.askilar').append(b)}
 return g}))}
async function gonder(komut,ek={}){
 const v={komut,ad:$('ad').value,mevsim:$('mevsim').value,tur:$('tur').value,ortam:$('ortam').value,grup:$('grup').value,...ek};
 const d=await(await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(v)})).json();
 if(komut==='durum'&&d.hava_bekliyor){yoklama=setTimeout(()=>gonder('durum'),500);return}
 if(d.soru){if(confirm(d.soru))return gonder(komut,{...ek,onay:true});return}
 $('hava').textContent=d.hava;$('ortam').value=d.ortam;
 $('grup').replaceChildren(...d.gruplar.map(g=>new Option(tr(g),g,false,g===d.grup)));
 gozler(d);
 document.querySelector('[data-k=oner]').disabled=d.hava_bekliyor;
 if(d.hava_bekliyor){clearTimeout(yoklama);yoklama=setTimeout(()=>gonder('durum'),500)}
 $('cam').classList.toggle('dolu',d.kuyruk.length>0);
 $('tambur').innerHTML=d.kuyruk.slice(0,5).map((a,i)=>ciz(a,turler[a],true).replace('<svg','<svg style="transform:rotate('+i*72+'deg) translateY(38px)"')).join('');
 $('kuyruk').replaceChildren(...d.kuyruk.map(a=>{const l=document.createElement('li'),b=document.createElement('button');b.textContent=tr(a);b.onclick=()=>$('ad').value=a;l.append(b);return l}));
 yaz(d.metin);
 const lo=$('lab-out');
 if(d.lab){const el=(t,y,c)=>{const e=document.createElement(t);if(y)e.textContent=y;if(c)e.className=c;return e};
  const frag=[el('p',d.lab.baslik,'not'),el('p',d.lab.not,'not kucuk')];
  for(const tb of d.lab.tablolar){const k=el('div','','kart');k.append(el('h2',tb.ad));
   const table=el('table','','lab-tablo');
   for(const row of tb.satirlar){const tr_=el('tr');for(const col of row)tr_.append(el('td',String(col)));table.append(tr_)}
   k.append(table);frag.push(k)}
  lo.replaceChildren(...frag);$('lab').open=true}
 else{lo.replaceChildren()}
 if(['ekle','cikar','yika','temizle','giydim'].includes(komut))$('ad').value=''}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>gonder(b.dataset.k));
$('hepsi').onclick=()=>{const a=!(acik[0]&&acik[1]);acik=[a,a];document.querySelectorAll('.goz').forEach(g=>{g.classList.toggle('acik',a);g.querySelector('.ic').inert=!a})};
$('ortam').onchange=$('grup').onchange=()=>gonder('sec');
gonder('sec');
</script></html>"""
