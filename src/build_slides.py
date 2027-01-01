"""Gera reports/apresentacao.html: apresentação para executivos (10 slides), arquivo único e offline.

Entrada:  reports/data/insights.json, graficos.json e hipoteses.json (gerados pelos notebooks 03 e 04)
Saída:    reports/apresentacao.html
Navegação: setas do teclado, botões na tela ou deslizar no celular.
"""
from __future__ import annotations

import json

from plotly.offline import get_plotlyjs

from src.utils import RAIZ, verificar_privacidade

MODELO = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Onde estão as oportunidades de vendas</title>
<style>
:root{--bg:#ffffff;--texto:#1d2330;--suave:#5d6677;--linha:#e3e6ec;--azul:#0072B2;--laranja:#E69F00;--fundo2:#f3f6fa;--acao:#e8f2fa}
@media (prefers-color-scheme: dark){:root{--bg:#12151c;--texto:#e8ebf1;--suave:#a2aab9;--linha:#2b3242;--fundo2:#1b202b;--acao:#17304a}}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--texto);font:18px/1.5 "Segoe UI",Arial,sans-serif;overflow:hidden}
.deck{height:100%;display:flex;transition:transform .35s ease}
.slide{flex:0 0 100%;height:100%;padding:3.2vh 6vw 9vh;overflow:auto;display:flex;flex-direction:column;justify-content:center}
.slide h1{font-size:clamp(1.9rem,4.4vw,3.2rem);line-height:1.15;margin:0 0 .5rem}
.slide h2{font-size:clamp(1.4rem,2.9vw,2.2rem);line-height:1.2;margin:0 0 .6rem}
.tag{display:inline-block;font-size:.8rem;padding:2px 12px;border-radius:999px;background:var(--azul);color:#fff;margin-bottom:.6rem;align-self:flex-start}
.lead{color:var(--suave);font-size:clamp(1rem,1.7vw,1.3rem);max-width:56ch}
.grade{display:grid;grid-template-columns:1fr 1.1fr;gap:3vw;align-items:center}
.numeros{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:18px;margin:1.2rem 0}
.numero-card{background:var(--fundo2);border-radius:14px;padding:18px 20px}
.numero-card strong{display:block;font-size:clamp(1.8rem,3.6vw,2.8rem);color:var(--azul);line-height:1.1}
.numero-card span{color:var(--suave);font-size:.95rem}
.grande{font-size:clamp(1.3rem,2.6vw,2rem);font-weight:700;color:var(--azul);margin:.2rem 0 .8rem;line-height:1.25}
.bloco{margin:.5rem 0}
.bloco b{display:block;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--suave)}
.acao{background:var(--acao);border-left:5px solid var(--azul);border-radius:10px;padding:10px 14px;font-size:.98rem}
.chart{width:100%;height:clamp(260px,50vh,440px)}
.detalhe{display:none;background:var(--fundo2);border-radius:10px;padding:10px 14px;font-size:.88rem;color:var(--suave);margin-top:.6rem}
.slide.abre .detalhe{display:block}
.mais{align-self:flex-start;margin-top:.6rem;font:inherit;font-size:.85rem;background:none;border:1px solid var(--linha);color:var(--suave);border-radius:999px;padding:4px 14px;cursor:pointer}
ul{padding-left:1.2rem}li{margin:.3rem 0}
.barra{position:fixed;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:space-between;padding:10px 4vw;background:var(--bg);border-top:1px solid var(--linha);font-size:.9rem;color:var(--suave)}
.barra button{font:inherit;border:1px solid var(--linha);background:var(--fundo2);color:var(--texto);border-radius:999px;padding:6px 16px;cursor:pointer}
.barra button:disabled{opacity:.4;cursor:default}
.prog{height:3px;background:var(--azul);position:fixed;left:0;top:0;transition:width .35s}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--linha)}
th{color:var(--suave);font-weight:600;font-size:.8rem}
@media (max-width:820px){.grade{grid-template-columns:1fr}.slide{padding:3vh 5vw 10vh;justify-content:flex-start}body{font-size:16px}}
</style>
</head>
<body>
<div class="prog" id="prog"></div>
<div class="deck" id="deck">

<section class="slide">
  <span class="tag">Análise de vendas no varejo</span>
  <h1>Onde estão as oportunidades de crescimento e de melhoria nas vendas</h1>
  <p class="lead">Leitura de __COMPRAS_TOTAL__ compras de __CLIENTES_TOTAL__ clientes, __PERIODO__. Cinco descobertas e o que fazer com cada uma.</p>
  <p class="lead" style="font-size:.95rem">Use as setas do teclado ou os botões abaixo para navegar.</p>
</section>

<section class="slide">
  <h2>A base em uma página</h2>
  <div class="numeros">
    <div class="numero-card"><strong>__COMPRAS_TOTAL__</strong><span>compras analisadas</span></div>
    <div class="numero-card"><strong>__CLIENTES_TOTAL__</strong><span>clientes distintos</span></div>
    <div class="numero-card"><strong>R$ __RECEITA_TOTAL__ mi</strong><span>de receita no período</span></div>
    <div class="numero-card"><strong>7 anos</strong><span>__PERIODO__</span></div>
  </div>
  <p class="lead">Os anos de 2018 a 2020 são de implantação (poucos clientes). Por isso, as comparações de desempenho usam <b>2021 a 2024</b>.
  Toda a análise usa dados agregados: nenhum cliente é identificado.</p>
</section>

<section class="slide">
  <h2>Saúde do negócio: a receita cresce porque há mais clientes</h2>
  <div class="grade">
    <div>
      <div class="numeros" style="grid-template-columns:1fr 1fr;margin-top:0">
        <div class="numero-card"><strong>+__VAR_REC__%</strong><span>receita, 2021 → 2024</span></div>
        <div class="numero-card"><strong>+__VAR_CLI__%</strong><span>clientes ativos</span></div>
        <div class="numero-card"><strong>__VAR_FREQ__%</strong><span>compras por cliente</span></div>
        <div class="numero-card"><strong>+__VAR_TK__%</strong><span>ticket médio</span></div>
      </div>
      <p class="lead">A receita sobe por ter mais clientes, enquanto cada um compra menos vezes. É o ponto de partida dos cinco insights.</p>
    </div>
    <div class="chart" id="g-visao"></div>
  </div>
</section>

__SLIDES_INSIGHTS__

<section class="slide">
  <h2>Por onde começar: impacto × facilidade</h2>
  <div class="grade">
    <div class="chart" id="g-prio"></div>
    <div>
      <table><thead><tr><th>Ordem</th><th>Insight</th><th>Impacto</th><th>Facilidade</th></tr></thead><tbody>__TABELA_PRIO__</tbody></table>
      <p class="lead" style="font-size:.95rem;margin-top:.8rem">Notas de 1 a 5 (5 = maior). Insights 1 e 2 devem começar já; o 3 é o mais rápido de executar.</p>
    </div>
  </div>
</section>

<section class="slide">
  <h2>Próximos passos e limitações</h2>
  <div class="grade" style="align-items:start">
    <div>
      <div class="bloco"><b>Próximos passos</b>
      <ol>
        <li><b>Confirmar os dados de 2024</b> com a empresa: os últimos meses estão completos?</li>
        <li><b>Retenção:</b> lista mensal de clientes sem compra há 90 dias e contato de retorno.</li>
        <li><b>Campanhas:</b> rodar com grupo de controle e registrar 100% das respostas.</li>
        <li><b>App:</b> ofertas exclusivas e recompra automática; melhorar o WhatsApp.</li>
        <li><b>Fidelidade e top 10%:</b> testar a ampliação do programa e criar relacionamento dedicado.</li>
      </ol></div>
    </div>
    <div>
      <div class="bloco"><b>O que os dados não garantem</b>
      <ul>
        <li>As relações são observacionais: dizemos "associado a", não "causa".</li>
        <li>A análise usa receita, não margem nem custo por canal.</li>
        <li>Assumimos que o valor da compra é o total (validado estatisticamente, a confirmar com a empresa).</li>
        <li>Parte das colunas tem lacunas (dispositivo 44%, resposta à campanha 22%, satisfação 15%).</li>
      </ul></div>
      <div class="bloco"><b>O que não precisa de ação</b>
      <ul>__COMPLEMENTARES__</ul></div>
    </div>
  </div>
</section>

</div>
<div class="barra">
  <button id="ant">← Anterior</button>
  <span id="cont"></span>
  <button id="prox">Próximo →</button>
</div>

<script type="application/json" id="dados">__DADOS__</script>
<script>__PLOTLY__</script>
<script>
(function(){
const D = JSON.parse(document.getElementById('dados').textContent);
const slides = document.querySelectorAll('.slide');
const deck = document.getElementById('deck');
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
let i = 0; const feitos = new Set();

function layoutBase(g){
  return Object.assign({}, g.layout || {}, {paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)', template:undefined, autosize:true, height:undefined,
    font:{family:'Segoe UI, Arial, sans-serif', size:14, color:css('--texto')},
    margin:{l:56, r:30, t:20, b:56}, legend:{orientation:'h', y:-0.25}});
}
function desenhar(id, g){
  const el = document.getElementById(id); if (!el) return;
  Plotly.react(el, g.data, layoutBase(g), {responsive:true, displaylogo:false, displayModeBar:false});
}
function prioridade(){
  const pts = D.insights.priorizacao;
  const nomes = Object.fromEntries(D.insights.insights.map(x => [x.id, x.tema]));
  const g = {data:[{x: pts.map(p => p.facilidade), y: pts.map(p => p.impacto), mode:'markers+text', text: pts.map(p => 'Insight ' + p.id + ' · ' + nomes[p.id]),
                    textposition:'top center', marker:{size: pts.map(p => p.prioridade * 2.4), color:'#0072B2', opacity:.85}, hoverinfo:'text'}],
    layout:{xaxis:{title:'Facilidade de execução (1–5)', range:[1.5,5.5], gridcolor:css('--linha')}, yaxis:{title:'Impacto no negócio (1–5)', range:[1.5,5.5], gridcolor:css('--linha')},
            shapes:[{type:'line', x0:3.5, x1:3.5, y0:1.5, y1:5.5, line:{dash:'dash', color:'#999'}}, {type:'line', x0:1.5, x1:5.5, y0:3.5, y1:3.5, line:{dash:'dash', color:'#999'}}]}};
  desenhar('g-prio', g);
}
function renderizar(n){
  if (feitos.has(n)) { window.dispatchEvent(new Event('resize')); return; }
  feitos.add(n);
  const s = slides[n];
  s.querySelectorAll('[data-grafico]').forEach(el => { if (D.graficos[el.dataset.grafico]) desenhar(el.id, D.graficos[el.dataset.grafico]); });
  if (s.querySelector('#g-visao')) desenhar('g-visao', D.graficos.visao_geral);
  if (s.querySelector('#g-prio')) prioridade();
}
function ir(n){
  i = Math.max(0, Math.min(slides.length - 1, n));
  deck.style.transform = 'translateX(' + (-100 * i) + '%)';
  document.getElementById('cont').textContent = (i + 1) + ' / ' + slides.length;
  document.getElementById('prog').style.width = ((i + 1) / slides.length * 100) + '%';
  document.getElementById('ant').disabled = i === 0;
  document.getElementById('prox').disabled = i === slides.length - 1;
  setTimeout(() => renderizar(i), 380);
}
document.getElementById('ant').onclick = () => ir(i - 1);
document.getElementById('prox').onclick = () => ir(i + 1);
document.addEventListener('keydown', e => {
  if (['ArrowRight','PageDown',' '].includes(e.key)) { e.preventDefault(); ir(i + 1); }
  if (['ArrowLeft','PageUp'].includes(e.key)) { e.preventDefault(); ir(i - 1); }
  if (e.key === 'Home') ir(0); if (e.key === 'End') ir(slides.length - 1);
});
let x0 = null;
document.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, {passive:true});
document.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 60) ir(i + (dx < 0 ? 1 : -1)); x0 = null; });
document.querySelectorAll('.mais').forEach(b => b.addEventListener('click', () => { const s = b.closest('.slide'); s.classList.toggle('abre'); b.textContent = s.classList.contains('abre') ? 'Ocultar detalhes' : 'Ver detalhes'; }));
ir(0); renderizar(0);
window.__apresentacao = {ir, total: slides.length};
})();
</script>
</body>
</html>
"""

SLIDE_INSIGHT = """<section class="slide">
  <span class="tag">Insight {id} · {tema}</span>
  <div class="grade">
    <div>
      <h2>{titulo}</h2>
      <div class="grande">{numero}</div>
      <div class="bloco"><b>Por que importa</b>{por_que}</div>
      <div class="bloco acao"><b>Ação recomendada</b>{acao}</div>
      <button class="mais">Ver detalhes</button>
      <div class="detalhe"><p><b>Achado.</b> {achado}</p><p><b>Limitação.</b> {limitacao}</p></div>
    </div>
    <div class="chart" id="g-ins-{id}" data-grafico="{grafico}"></div>
  </div>
</section>"""

GRAFICO_POR_INSIGHT = {1: "mensal", 2: "canais", 3: "campanha", 4: "fidelidade", 5: "categorias"}


def _ler(nome: str) -> dict:
    return json.loads((RAIZ / "reports" / "data" / nome).read_text(encoding="utf-8"))


def _pt(n: float, casas: int = 0) -> str:
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar() -> "Path":  # noqa: F821
    insights, graficos, hip = _ler("insights.json"), _ler("graficos.json"), _ler("hipoteses.json")
    i1, res = hip["I1"], insights["resumo"]
    lista = insights["insights"]

    slides = "\n".join(
        SLIDE_INSIGHT.format(**{**i, "grafico": GRAFICO_POR_INSIGHT[i["id"]]}) for i in lista
    )
    ordem = sorted(insights["priorizacao"], key=lambda p: -p["prioridade"])
    por_id = {i["id"]: i for i in lista}
    tabela = "".join(
        f"<tr><td>{n + 1}º</td><td>{por_id[p['id']]['titulo']}</td><td>{p['impacto']}</td><td>{p['facilidade']}</td></tr>"
        for n, p in enumerate(ordem)
    )
    complementares = "".join(f"<li><b>{c['titulo']}.</b></li>" for c in insights["complementares"])

    dados = json.dumps({"insights": insights, "graficos": graficos}, ensure_ascii=False, separators=(",", ":"))
    verificar_privacidade(dados)
    dados = dados.replace("</", "<\\/")

    html = (
        MODELO.replace("__SLIDES_INSIGHTS__", slides)
        .replace("__TABELA_PRIO__", tabela)
        .replace("__COMPLEMENTARES__", complementares)
        .replace("__COMPRAS_TOTAL__", _pt(res["compras_total"]))
        .replace("__CLIENTES_TOTAL__", _pt(res["clientes_total"]))
        .replace("__RECEITA_TOTAL__", _pt(res["receita_total"] / 1e6, 0))
        .replace("__PERIODO__", res["periodo"])
        .replace("__VAR_REC__", _pt(i1["variacao_receita_pct"]))
        .replace("__VAR_CLI__", _pt(i1["var_clientes_pct"]))
        .replace("__VAR_FREQ__", _pt(i1["var_frequencia_pct"]))
        .replace("__VAR_TK__", _pt(i1["var_ticket_pct"]))
        .replace("__DADOS__", dados)
        .replace("__PLOTLY__", get_plotlyjs())
    )
    destino = RAIZ / "reports" / "apresentacao.html"
    destino.write_text(html, encoding="utf-8")
    print(f"Apresentação gerada: {destino} ({destino.stat().st_size / 1e6:.1f} MB)")
    return destino


if __name__ == "__main__":
    gerar()
