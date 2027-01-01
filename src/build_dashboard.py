"""Gera reports/dashboard.html: painel interativo em um único arquivo HTML, que funciona offline.

Entrada:  reports/data/cubo.json, insights.json e graficos.json (gerados pelo notebook 04)
Saída:    reports/dashboard.html
O painel usa apenas tabelas agregadas (nenhum dado individual) e embute o Plotly.js.
"""
from __future__ import annotations

import json
from pathlib import Path

from plotly.offline import get_plotlyjs

from src.utils import RAIZ, verificar_privacidade

MODELO = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Painel de vendas no varejo</title>
<style>
:root{
  --bg:#f6f7f9; --card:#ffffff; --texto:#1d2330; --suave:#5d6677; --linha:#e3e6ec;
  --azul:#0072B2; --laranja:#E69F00; --verde:#009E73; --vermelho:#D55E00; --rosa:#CC79A7;
  --sombra:0 1px 3px rgba(20,30,50,.08);
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#12151c; --card:#1b202b; --texto:#e8ebf1; --suave:#a2aab9; --linha:#2b3242; --sombra:none; }
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--texto);font:15px/1.5 "Segoe UI",Arial,sans-serif}
header{padding:20px 16px 8px;max-width:1280px;margin:0 auto}
h1{font-size:1.5rem;margin:0 0 2px}
.sub{color:var(--suave);font-size:.9rem;margin:0}
main{max-width:1280px;margin:0 auto;padding:0 16px 40px}
.filtros{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;background:var(--card);
  border:1px solid var(--linha);border-radius:12px;padding:12px;margin:14px 0;box-shadow:var(--sombra)}
.filtros label{display:flex;flex-direction:column;font-size:.78rem;color:var(--suave);gap:4px}
select{font:inherit;padding:7px 8px;border:1px solid var(--linha);border-radius:8px;background:var(--bg);color:var(--texto)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:14px}
.kpi{background:var(--card);border:1px solid var(--linha);border-radius:12px;padding:14px;box-shadow:var(--sombra)}
.kpi span{display:block;font-size:.78rem;color:var(--suave)}
.kpi strong{display:block;font-size:1.55rem;margin-top:2px}
.kpi small{color:var(--suave);font-size:.72rem}
nav{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 12px}
nav button{font:inherit;border:1px solid var(--linha);background:var(--card);color:var(--texto);padding:8px 14px;border-radius:999px;cursor:pointer}
nav button.ativo{background:var(--azul);border-color:var(--azul);color:#fff}
.aba{display:none}.aba.ativa{display:block}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px}
.painel{background:var(--card);border:1px solid var(--linha);border-radius:12px;padding:12px 12px 4px;box-shadow:var(--sombra)}
.painel h3{margin:2px 4px 0;font-size:1rem}
.painel p.nota{margin:0 4px 4px;color:var(--suave);font-size:.78rem}
.grafico{width:100%;height:340px}
.larga{grid-column:1/-1}
.aviso{background:var(--card);border-left:4px solid var(--laranja);padding:10px 14px;border-radius:8px;margin:10px 0;color:var(--suave);font-size:.85rem}
.insight{background:var(--card);border:1px solid var(--linha);border-radius:12px;padding:16px;margin-bottom:12px;box-shadow:var(--sombra)}
.insight .tag{display:inline-block;font-size:.72rem;padding:2px 10px;border-radius:999px;background:var(--azul);color:#fff;margin-bottom:6px}
.insight h3{margin:0 0 4px;font-size:1.1rem}
.insight .numero{font-weight:600;color:var(--azul);margin:0 0 8px}
.insight dl{margin:0;display:grid;grid-template-columns:150px 1fr;gap:6px 12px}
.insight dt{font-weight:600;color:var(--suave);font-size:.85rem}
.insight dd{margin:0}
.insight .graf{margin-top:8px;height:300px}
.acao{background:rgba(0,114,178,.08);border-radius:8px;padding:8px 10px}
@media (max-width:640px){.insight dl{grid-template-columns:1fr}.insight dt{margin-top:6px}.grafico{height:300px}}
footer{max-width:1280px;margin:0 auto;padding:0 16px 30px;color:var(--suave);font-size:.78rem}
</style>
</head>
<body>
<header>
  <h1>Painel de vendas no varejo</h1>
  <p class="sub">__PERIODO__ · valores agregados (nenhum dado individual de cliente) · use os filtros para explorar</p>
</header>
<main>
  <section class="filtros" aria-label="Filtros">
    <label>Ano inicial<select id="f-y0"></select></label>
    <label>Ano final<select id="f-y1"></select></label>
    <label>Canal<select id="f-ca"></select></label>
    <label>Categoria<select id="f-ct"></select></label>
    <label>Classe socioeconômica<select id="f-cl"></select></label>
  </section>
  <section class="kpis" aria-live="polite">
    <div class="kpi"><span>Receita</span><strong id="k-rec">-</strong></div>
    <div class="kpi"><span>Compras</span><strong id="k-n">-</strong></div>
    <div class="kpi"><span>Ticket médio</span><strong id="k-tk">-</strong></div>
    <div class="kpi"><span>Clientes ativos</span><strong id="k-cli">-</strong><small id="k-cli-nota"></small></div>
  </section>
  <div class="aviso" id="aviso-comp" hidden></div>
  <nav role="tablist">
    <button class="ativo" data-aba="geral">Visão geral</button>
    <button data-aba="cc">Canais e categorias</button>
    <button data-aba="clientes">Clientes</button>
    <button data-aba="insights">Insights</button>
  </nav>

  <section id="aba-geral" class="aba ativa">
    <div class="grade">
      <div class="painel larga"><h3 id="t-evol">Evolução da receita</h3><p class="nota" id="n-evol"></p><div id="g-evol" class="grafico"></div></div>
      <div class="painel"><h3>Receita por ano</h3><p class="nota">Respeita todos os filtros.</p><div id="g-ano" class="grafico"></div></div>
      <div class="painel"><h3>Clientes ativos por ano</h3><p class="nota">Todos os clientes da base, sem filtros de canal, categoria ou classe.</p><div id="g-cliano" class="grafico"></div></div>
    </div>
  </section>

  <section id="aba-cc" class="aba">
    <div class="grade">
      <div class="painel"><h3>Receita por canal</h3><p class="nota">% da receita do período e filtros selecionados.</p><div id="g-canal" class="grafico"></div></div>
      <div class="painel"><h3>Ticket médio por canal</h3><p class="nota">Valor médio de cada compra (R$).</p><div id="g-tkcanal" class="grafico"></div></div>
      <div class="painel larga"><h3>Receita por categoria</h3><p class="nota">Passe o mouse para ver o ticket médio e o número de compras.</p><div id="g-cat" class="grafico" style="height:460px"></div></div>
    </div>
  </section>

  <section id="aba-clientes" class="aba">
    <div class="grade">
      <div class="painel"><h3>Receita por classe socioeconômica</h3><p class="nota">% da receita por classe.</p><div id="g-classe" class="grafico"></div></div>
      <div class="painel"><h3>Ticket médio por classe</h3><p class="nota">Valor médio de cada compra (R$).</p><div id="g-tkclasse" class="grafico"></div></div>
      <div class="painel larga"><h3>Receita por região</h3><p class="nota" id="n-regiao"></p><div id="g-regiao" class="grafico"></div></div>
    </div>
  </section>

  <section id="aba-insights" class="aba"><div id="lista-insights"></div></section>
</main>
<footer>
  Cálculo: ticket médio = receita ÷ número de compras. Clientes ativos só aparecem quando nenhum filtro de canal, categoria ou classe está ativo,
  porque clientes distintos não podem ser somados entre grupos. Células com menos de __MIN__ clientes são agrupadas e só entram nos totais sem filtro de canal, categoria ou classe.
  A região não responde a esses filtros (só ao período) e considera __COBREG__% das compras, as que têm estado informado.
</footer>

<script type="application/json" id="dados">__DADOS__</script>
<script>__PLOTLY__</script>
<script>
(function(){
const D = JSON.parse(document.getElementById('dados').textContent);
const C = D.cubo, INS = D.insights, G = D.graficos;
const PAL = ['#0072B2','#E69F00','#009E73','#D55E00','#CC79A7','#56B4E9','#F0E442','#555555'];
const nf = new Intl.NumberFormat('pt-BR');
const brl = v => 'R$ ' + nf.format(Math.round(v));
const mi = v => 'R$ ' + (v/1e6).toLocaleString('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1}) + ' mi';
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const state = {y0: '2021', y1: '2024', ca: -1, ct: -1, cl: -1};
const abas = {geral:false, cc:false, clientes:false, insights:false};

function preencher(id, valores, padrao, todos){
  const sel = document.getElementById(id);
  sel.innerHTML = '';
  if (todos !== null){ const o = document.createElement('option'); o.value = -1; o.textContent = todos; sel.appendChild(o); }
  valores.forEach((v, i) => { const o = document.createElement('option'); o.value = (todos !== null ? i : v); o.textContent = v; sel.appendChild(o); });
  if (padrao !== undefined) sel.value = padrao;
}
preencher('f-y0', C.anos, state.y0, null);
preencher('f-y1', C.anos, state.y1, null);
preencher('f-ca', C.canais, undefined, 'Todos os canais');
preencher('f-ct', C.categorias, undefined, 'Todas as categorias');
preencher('f-cl', C.classes, undefined, 'Todas as classes');

const semDim = () => state.ca === -1 && state.ct === -1 && state.cl === -1;
const anoDe = (tipo, t) => tipo === 'A' ? C.anos[t] : C.meses[t].slice(0,4);

function linhas(cubo, tipo){
  const r = [];
  for (let i = 0; i < cubo.t.length; i++){
    const ano = anoDe(tipo, cubo.t[i]);
    if (ano < state.y0 || ano > state.y1) continue;
    if (cubo.g[i] === 1){
      if (tipo === 'A' ? semDim() : (state.ca === -1 && state.cl === -1 && state.ct === -1)) r.push(i);
      continue;
    }
    if (state.ca !== -1 && cubo.ca[i] !== state.ca) continue;
    if (tipo === 'A' && state.ct !== -1 && cubo.ct[i] !== state.ct) continue;
    if (state.cl !== -1 && cubo.cl[i] !== state.cl) continue;
    r.push(i);
  }
  return r;
}
function somar(cubo, idx){ let rec = 0, n = 0; idx.forEach(i => { rec += cubo.rec[i]; n += cubo.n[i]; }); return {rec, n}; }
function agrupar(cubo, idx, chave){
  const m = new Map();
  idx.forEach(i => {
    if (cubo.g[i] === 1) return;
    const k = chave(i); const a = m.get(k) || {rec:0, n:0};
    a.rec += cubo.rec[i]; a.n += cubo.n[i]; m.set(k, a);
  });
  return m;
}
function base(){
  return {
    paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)',
    font:{family:'Segoe UI, Arial, sans-serif', size:13, color:css('--texto')},
    margin:{l:56, r:64, t:14, b:48}, colorway: PAL,
    xaxis:{gridcolor:css('--linha'), zeroline:false}, yaxis:{gridcolor:css('--linha'), zeroline:false},
    legend:{orientation:'h', y:-0.22}
  };
}
function desenhar(id, dados, extra){
  const layout = Object.assign(base(), extra || {});
  Plotly.react(id, dados, layout, {responsive:true, displaylogo:false, modeBarButtonsToRemove:['lasso2d','select2d']});
}

function atualizar(){
  if (state.y0 > state.y1){ state.y1 = state.y0; document.getElementById('f-y1').value = state.y1; }
  const A = C.cubo_a, M = C.cubo_m;
  const ia = linhas(A, 'A');
  const tot = somar(A, ia);
  document.getElementById('k-rec').textContent = mi(tot.rec);
  document.getElementById('k-n').textContent = nf.format(tot.n);
  document.getElementById('k-tk').textContent = tot.n ? brl(tot.rec / tot.n) : '-';
  const cli = document.getElementById('k-cli'), cliN = document.getElementById('k-cli-nota');
  if (semDim()){ cli.textContent = nf.format(C.clientes_faixa[state.y0 + '-' + state.y1]); cliN.textContent = 'distintos no período'; }
  else { cli.textContent = '-'; cliN.textContent = 'indisponível com filtros de canal, categoria ou classe'; }
  const av = document.getElementById('aviso-comp');
  const imaturo = state.y0 < '2021';
  av.hidden = !imaturo;
  av.textContent = imaturo ? 'Atenção: 2018 a 2020 são os anos de implantação da base (poucos clientes). Para comparar desempenho, prefira 2021 a 2024.' : '';
  if (abas.geral) geral(A, M, ia);
  if (abas.cc) canaisCategorias(A, ia);
  if (abas.clientes) clientes(A, ia);
}

function geral(A, M, ia){
  const porAno = agrupar(A, ia, i => A.t[i]);
  // evolução: mensal quando não há filtro de categoria; anual caso contrário
  if (state.ct === -1){
    const im = linhas(M, 'M');
    const pm = agrupar(M, im, i => M.t[i]);
    const ks = [...pm.keys()].sort((a, b) => a - b);
    const tr = [{x: ks.map(k => C.meses[k]), y: ks.map(k => pm.get(k).rec / 1e6), name:'Receita (R$ mi)', mode:'lines', line:{width:3, color:PAL[0]}}];
    const ex = {yaxis:Object.assign(base().yaxis, {title:'Receita (R$ mi)'})};
    if (semDim()){
      const mk = ks.map(k => C.meses[k]);
      tr.push({x: mk, y: mk.map(m => C.clientes_mes[m]), name:'Clientes ativos no mês', yaxis:'y2', mode:'lines', line:{width:2, color:PAL[1], dash:'dot'}});
      ex.yaxis2 = {overlaying:'y', side:'right', title:'Clientes ativos', showgrid:false};
    }
    document.getElementById('t-evol').textContent = 'Evolução mensal da receita';
    document.getElementById('n-evol').textContent = 'Respeita período, canal e classe (a evolução mensal não separa por categoria; selecione uma categoria para ver a evolução anual).';
    desenhar('g-evol', tr, ex);
  } else {
    const ks = [...porAno.keys()].sort((a, b) => a - b);
    document.getElementById('t-evol').textContent = 'Evolução anual da receita (categoria selecionada)';
    document.getElementById('n-evol').textContent = 'Com filtro de categoria, a evolução é anual.';
    desenhar('g-evol', [{x: ks.map(k => C.anos[k]), y: ks.map(k => porAno.get(k).rec / 1e6), type:'bar', name:'Receita (R$ mi)', marker:{color:PAL[0]}}],
             {yaxis:Object.assign(base().yaxis, {title:'Receita (R$ mi)'})});
  }
  const ks = [...porAno.keys()].sort((a, b) => a - b);
  desenhar('g-ano', [{x: ks.map(k => C.anos[k]), y: ks.map(k => porAno.get(k).rec / 1e6), type:'bar', marker:{color:PAL[0]},
                      text: ks.map(k => (porAno.get(k).rec / 1e6).toFixed(1)), textposition:'outside', hovertemplate:'%{x}: R$ %{y:.1f} mi<extra></extra>'}],
           {yaxis:Object.assign(base().yaxis, {title:'R$ mi'}), xaxis:{type:'category'}});
  const anos = C.anos;
  desenhar('g-cliano', [{x: anos, y: anos.map(a => C.clientes_faixa[a + '-' + a]), type:'scatter', mode:'lines+markers', line:{width:3, color:PAL[2]},
                         hovertemplate:'%{x}: %{y:,.0f} clientes<extra></extra>'}],
           {yaxis:Object.assign(base().yaxis, {title:'Clientes ativos'}), xaxis:{type:'category'}});
}

function canaisCategorias(A, ia){
  const pc = agrupar(A, ia, i => A.ca[i]);
  const totC = [...pc.values()].reduce((s, v) => s + v.rec, 0) || 1;
  const kc = [...pc.keys()].sort((a, b) => pc.get(b).rec - pc.get(a).rec);
  desenhar('g-canal', [{y: kc.map(k => C.canais[k]), x: kc.map(k => pc.get(k).rec / totC * 100), type:'bar', orientation:'h', marker:{color:PAL[0]},
                        text: kc.map(k => (pc.get(k).rec / totC * 100).toFixed(0) + '%'), textposition:'outside', hovertemplate:'%{y}: %{x:.1f}%<extra></extra>'}],
           {xaxis:Object.assign(base().xaxis, {title:'% da receita'}), yaxis:{autorange:'reversed'}, margin:{l:90, r:64, t:14, b:48}});
  desenhar('g-tkcanal', [{y: kc.map(k => C.canais[k]), x: kc.map(k => pc.get(k).rec / pc.get(k).n), type:'bar', orientation:'h', marker:{color:PAL[1]},
                          text: kc.map(k => brl(pc.get(k).rec / pc.get(k).n)), textposition:'outside', hovertemplate:'%{y}: R$ %{x:,.0f}<extra></extra>'}],
           {xaxis:Object.assign(base().xaxis, {title:'Ticket médio (R$)'}), yaxis:{autorange:'reversed'}, margin:{l:90, r:80, t:14, b:48}});
  const pt = agrupar(A, ia, i => A.ct[i]);
  const kt = [...pt.keys()].sort((a, b) => pt.get(b).rec - pt.get(a).rec);
  desenhar('g-cat', [{y: kt.map(k => C.categorias[k].replace('_', ' ')), x: kt.map(k => pt.get(k).rec / 1e6), type:'bar', orientation:'h', marker:{color:PAL[0]},
                      customdata: kt.map(k => [pt.get(k).rec / pt.get(k).n, pt.get(k).n]),
                      hovertemplate:'%{y}<br>Receita: R$ %{x:.1f} mi<br>Ticket médio: R$ %{customdata[0]:,.0f}<br>Compras: %{customdata[1]:,.0f}<extra></extra>'}],
           {xaxis:Object.assign(base().xaxis, {title:'Receita (R$ mi)'}), yaxis:{autorange:'reversed'}, margin:{l:130, r:40, t:14, b:48}});
}

function clientes(A, ia){
  const pl = agrupar(A, ia, i => A.cl[i]);
  const tot = [...pl.values()].reduce((s, v) => s + v.rec, 0) || 1;
  const kl = [...pl.keys()].sort((a, b) => a - b);
  desenhar('g-classe', [{x: kl.map(k => C.classes[k]), y: kl.map(k => pl.get(k).rec / tot * 100), type:'bar', marker:{color:PAL[0]},
                         text: kl.map(k => (pl.get(k).rec / tot * 100).toFixed(0) + '%'), textposition:'outside', hovertemplate:'Classe %{x}: %{y:.1f}%<extra></extra>'}],
           {yaxis:Object.assign(base().yaxis, {title:'% da receita'}), xaxis:{title:'Classe'}});
  desenhar('g-tkclasse', [{x: kl.map(k => C.classes[k]), y: kl.map(k => pl.get(k).rec / pl.get(k).n), type:'bar', marker:{color:PAL[1]},
                           text: kl.map(k => brl(pl.get(k).rec / pl.get(k).n)), textposition:'outside', hovertemplate:'Classe %{x}: R$ %{y:,.0f}<extra></extra>'}],
           {yaxis:Object.assign(base().yaxis, {title:'Ticket médio (R$)'}), xaxis:{title:'Classe'}});
  const reg = new Map();
  C.regiao.forEach(r => { const a = String(r.ano); if (a < state.y0 || a > state.y1) return; const v = reg.get(r.regiao) || {rec:0, n:0}; v.rec += r.rec; v.n += r.n; reg.set(r.regiao, v); });
  const kr = [...reg.keys()].sort((a, b) => reg.get(b).rec - reg.get(a).rec);
  document.getElementById('n-regiao').textContent = 'Considera só o período selecionado e as compras com estado informado (' + C.cobertura_regiao_pct + '% das compras).';
  desenhar('g-regiao', [{x: kr, y: kr.map(k => reg.get(k).rec / 1e6), type:'bar', marker:{color:PAL[2]},
                         customdata: kr.map(k => reg.get(k).rec / reg.get(k).n), hovertemplate:'%{x}<br>Receita: R$ %{y:.1f} mi<br>Ticket médio: R$ %{customdata:,.0f}<extra></extra>'}],
           {yaxis:Object.assign(base().yaxis, {title:'Receita (R$ mi)'})});
}

function renderInsights(){
  const el = document.getElementById('lista-insights');
  const chaves = {1:'mensal', 2:'canais', 3:'campanha', 4:'fidelidade', 5:'categorias'};
  el.innerHTML = INS.insights.map(i => `
    <article class="insight">
      <span class="tag">Insight ${i.id} · ${i.tema}</span>
      <h3>${i.titulo}</h3>
      <p class="numero">${i.numero}</p>
      <dl>
        <dt>Achado</dt><dd>${i.achado}</dd>
        <dt>Por que importa</dt><dd>${i.por_que}</dd>
        <dt>Ação recomendada</dt><dd class="acao">${i.acao}</dd>
        <dt>Limitação</dt><dd>${i.limitacao}</dd>
        <dt>Prioridade</dt><dd>Impacto ${i.impacto}/5 · Facilidade ${i.facilidade}/5 — ${i.justificativa}</dd>
      </dl>
      <div class="graf" id="ig-${i.id}"></div>
    </article>`).join('') +
    '<div class="insight"><h3>Achados complementares</h3><ul>' + INS.complementares.map(c => `<li><strong>${c.titulo}.</strong> ${c.detalhe}</li>`).join('') + '</ul></div>';
  INS.insights.forEach(i => {
    const g = G[chaves[i.id]]; if (!g) return;
    const layout = Object.assign({}, g.layout, {paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)', height:300, autosize:true,
                                                  font:{family:'Segoe UI, Arial, sans-serif', size:13, color:css('--texto')}, template:undefined});
    Plotly.react('ig-' + i.id, g.data, layout, {responsive:true, displaylogo:false});
  });
}

function mostrar(aba){
  document.querySelectorAll('nav button').forEach(b => b.classList.toggle('ativo', b.dataset.aba === aba));
  document.querySelectorAll('.aba').forEach(s => s.classList.toggle('ativa', s.id === 'aba-' + aba));
  if (!abas[aba]){ abas[aba] = true; if (aba === 'insights') renderInsights(); else atualizar(); }
  else if (aba !== 'insights') atualizar();
  setTimeout(() => window.dispatchEvent(new Event('resize')), 50);
}
document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => mostrar(b.dataset.aba)));
[['f-y0','y0'],['f-y1','y1'],['f-ca','ca'],['f-ct','ct'],['f-cl','cl']].forEach(([id, k]) => {
  document.getElementById(id).addEventListener('change', e => { state[k] = (k === 'y0' || k === 'y1') ? e.target.value : Number(e.target.value); atualizar(); });
});
mostrar('geral');
window.__painel = {state, atualizar, linhas, somar, C};
})();
</script>
</body>
</html>
"""


def ler(nome: str) -> dict:
    return json.loads((RAIZ / "reports" / "data" / nome).read_text(encoding="utf-8"))


def gerar() -> Path:
    cubo, insights, graficos = ler("cubo.json"), ler("insights.json"), ler("graficos.json")
    dados = json.dumps({"cubo": cubo, "insights": insights, "graficos": graficos}, ensure_ascii=False, separators=(",", ":"))
    verificar_privacidade(dados)
    # "</" dentro de JSON embutido em <script> poderia fechar a tag antes da hora
    dados = dados.replace("</", "<\\/")
    html = (MODELO
            .replace("__PERIODO__", insights["resumo"]["periodo"])
            .replace("__MIN__", str(cubo["minimo_clientes"]))
            .replace("__COBREG__", str(cubo["cobertura_regiao_pct"]))
            .replace("__DADOS__", dados)
            .replace("__PLOTLY__", get_plotlyjs()))
    destino = RAIZ / "reports" / "dashboard.html"
    destino.write_text(html, encoding="utf-8")
    print(f"Dashboard gerado: {destino} ({destino.stat().st_size / 1e6:.1f} MB)")
    return destino


if __name__ == "__main__":
    gerar()
