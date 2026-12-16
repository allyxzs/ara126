"""Página do ARA 126: editor de vidro preto, neon azul-céu.

Herói: o editor. Interação: colar/editar o texto e ver
legibilidade, frases longas e sugestões ao vivo (POST local com
debounce), alternando entre o comunicado original e o revisado.
"""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 126 · Escrita Clara</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;color:#e0f2fe;
font-family:ui-sans-system,system-ui,'Segoe UI',sans-serif;
background:radial-gradient(900px 520px at 90% -10%,#0c4a6e 0,transparent 58%),
radial-gradient(720px 520px at -12% 112%,#082f49 0,transparent 55%),
linear-gradient(165deg,#030712,#020617 75%)}
.topo{max-width:1200px;margin:0 auto;padding:26px 20px 6px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
h1{margin:0;font-size:34px;letter-spacing:.3px}h1 .n{color:#38bdf8;text-shadow:0 0 20px #38bdf899}
.sub{color:#7dd3fc;margin:4px 0 0}
.pilulas{display:flex;gap:8px;flex-wrap:wrap}
.pilulas button{color:#e0f2fe;font:inherit;font-size:13.5px;cursor:pointer;
padding:9px 18px;border-radius:999px;border:1px solid #38bdf855;background:#ffffff10;backdrop-filter:blur(8px)}
.pilulas button.ativo{background:linear-gradient(120deg,#38bdf8,#2563eb);color:#02131f;font-weight:700;border:none;box-shadow:0 0 18px #38bdf866}
main{max-width:1200px;margin:0 auto;padding:16px 20px 44px;display:grid;grid-template-columns:1.5fr .9fr;gap:18px}
@media(max-width:880px){main{grid-template-columns:1fr}}
.vidro{background:linear-gradient(150deg,#ffffff12,#ffffff05);border:1px solid #38bdf833;
border-radius:22px;padding:22px;backdrop-filter:blur(10px);box-shadow:0 18px 40px #00000077}
.vidro h2{margin:0 0 10px;font-size:14px;letter-spacing:2px;text-transform:uppercase;color:#7dd3fc;font-weight:600}
textarea{width:100%;min-height:330px;resize:vertical;background:#00000066;color:#f0f9ff;
border:1px solid #38bdf844;border-radius:16px;padding:18px;font-size:18.5px;line-height:1.75;
font-family:Georgia,'Times New Roman',serif}
textarea:focus{outline:2px solid #38bdf8;box-shadow:0 0 22px #38bdf855}
.contador{font-family:ui-monospace,monospace;font-size:13px;color:#7dd3fc;margin-top:10px}
.numeros{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.numero{background:#00000055;border:1px solid #38bdf82a;border-radius:18px;padding:16px;text-align:center}
.numero b{display:block;font-size:56px;line-height:1;color:#38bdf8;text-shadow:0 0 24px #38bdf866;font-family:ui-monospace,monospace}
.numero span{font-size:11.5px;letter-spacing:1.6px;text-transform:uppercase;color:#7dd3fc}
.numero.alerta b{color:#fbbf24;text-shadow:0 0 24px #fbbf2466}
.faixa{font-size:17px;line-height:1.5;margin:16px 0 0}
ul{margin:8px 0;padding-left:20px;line-height:1.65}
.longa{border-left:3px solid #fbbf24;padding:6px 0 6px 12px;margin:10px 0;color:#fef3c7;line-height:1.55}
.longa b{color:#fbbf24;font-family:ui-monospace,monospace;font-size:13px}
.chip{display:inline-block;border:1px solid #38bdf855;border-radius:999px;padding:5px 13px;
margin:0 6px 8px 0;font-size:13.5px;background:#38bdf814}
.chip b{color:#7dd3fc}
.nota{color:#7dd3fc;font-size:14px;line-height:1.55}
.coluna{display:flex;flex-direction:column;gap:18px}
</style></head><body>
<header class="topo">
<div><h1><span class="n">126</span> · Escrita Clara</h1>
<p class="sub">Frase curta, verbo forte, ideia por vez. — 127.0.0.1:1260, nada sai da máquina</p></div>
<nav class="pilulas">
<button id="btn-original" class="ativo">Comunicado original</button>
<button id="btn-revisado">Versão revisada</button>
<button id="btn-limpar">Texto meu</button>
</nav>
</header>
<main>
<section class="vidro">
<h2>Editor · edite e veja ao vivo</h2>
<textarea id="editor" aria-label="Texto para revisar" spellcheck="false"></textarea>
<p class="contador" id="contador">carregando a demonstração…</p>
<div id="longas"></div>
</section>
<div class="coluna">
<section class="vidro">
<h2>Legibilidade ao vivo</h2>
<div class="numeros">
<div class="numero"><b id="legibilidade">–</b><span>legibilidade /100</span></div>
<div class="numero"><b id="clareza">–</b><span>índice de clareza</span></div>
<div class="numero"><b id="ppf">–</b><span>palavras / frase</span></div>
<div class="numero alerta"><b id="n-longas">–</b><span>frases longas</span></div>
</div>
<p class="faixa" id="faixa"></p>
</section>
<section class="vidro"><h2>Sugestões de revisão</h2><ul id="sugestoes"></ul>
<div id="muletas"></div></section>
<section class="vidro"><h2>Como ler os números</h2>
<p class="nota">Legibilidade é o Flesch adaptado ao português (frases e
sílabas por palavra). O índice de clareza combina legibilidade (50),
frases curtas (20), voz ativa (15) e ausência de muletas (15).
Heurística local de estilo — não é corretor gramatical, e o texto
digitado nunca sai deste computador.</p></section>
</div>
</main>
<script>
let demo=null, temporizador=null;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const editor=document.getElementById('editor');
function mostrar(a){
 document.getElementById('legibilidade').textContent=Math.round(a.legibilidade);
 document.getElementById('clareza').textContent=a.indice_clareza;
 document.getElementById('ppf').textContent=String(a.palavras_por_frase).replace('.',',');
 document.getElementById('n-longas').textContent=a.frases_longas.length;
 document.getElementById('faixa').textContent='Faixa: '+a.faixa_legibilidade+'.';
 document.getElementById('contador').textContent=a.palavras+' palavras · '+a.frases+
  ' frases · '+a.paragrafos+' parágrafo(s) · leitura de '+
  String(a.tempo_leitura_min).replace('.',',')+' min · passivas '+a.passivas.length+
  ' · advérbios -mente '+a.adverbios_mente.length+' · muletas '+a.total_muletas;
 document.getElementById('sugestoes').innerHTML=a.sugestoes.map(s=>'<li>'+esc(s)+'</li>').join('');
 document.getElementById('muletas').innerHTML=a.muletas.map(m=>
  '<span class="chip">“'+esc(m.muleta)+'” ×'+m.ocorrencias+' → <b>'+esc(m.sugestao)+'</b></span>').join('');
 document.getElementById('longas').innerHTML=a.frases_longas.length?
  '<h2 style="margin-top:18px">Frases para quebrar (&gt;25 palavras)</h2>'+
  a.frases_longas.map(f=>'<div class="longa"><b>frase '+f.indice+' · '+f.palavras+
   ' palavras</b><br>'+esc(f.texto)+'</div>').join(''):'';
}
async function analisar(){
 const texto=editor.value;
 if(texto.trim().length<20){
  document.getElementById('contador').textContent='Cole ao menos duas frases para analisar.';
  return;}
 const r=await fetch('/api/analisar',{method:'POST',headers:{'content-type':'application/json'},
  body:JSON.stringify({titulo:'Texto no editor',texto})});
 const d=await r.json();
 if(d.ok) mostrar(d.analise);
 else document.getElementById('contador').textContent='⚠ '+d.erro;
}
editor.addEventListener('input',()=>{clearTimeout(temporizador);
 temporizador=setTimeout(analisar,350);});
function ativar(id){document.querySelectorAll('.pilulas button').forEach(b=>
 b.classList.toggle('ativo',b.id===id));}
document.getElementById('btn-original').onclick=()=>{ativar('btn-original');
 editor.value=demo.original_texto;mostrar(demo.original);};
document.getElementById('btn-revisado').onclick=()=>{ativar('btn-revisado');
 editor.value=demo.revisado_texto;mostrar(demo.revisado);};
document.getElementById('btn-limpar').onclick=()=>{ativar('btn-limpar');
 editor.value='';editor.focus();
 document.getElementById('contador').textContent='Cole o seu texto: a análise é ao vivo e local.';};
fetch('/api/demo').then(r=>r.json()).then(d=>{demo=d;
 editor.value=d.original_texto;mostrar(d.original);});
</script></body></html>
"""
