const $ = id => document.getElementById(id);
let current = null;
async function refresh() {
  try {
    const status = await (await fetch('/api/status')).json();
    $('connection-status').textContent = ({processing:`Simulando caso ${status.case}`,ready:'Último caso concluído',error:'Falha no processamento — último resultado preservado',idle:'Aguardando processamento'})[status.state] || status.state;
    const r = await fetch('/api/medicoes');
    if (!r.ok) return;
    const d = await r.json();
    if (current === d.image_id) return;
    const url = '/api/images/'+d.image_id;
    const img = new Image(); img.src=url; await img.decode();
    $('simulation-image').src=url;
    for (const k of ['A','B','C']) {
      $('voltage-'+k.toLowerCase()).textContent=d.tensao[k].toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2});
      $('current-'+k.toLowerCase()).textContent=d.corrente[k].toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2});
    }
    $('last-update').textContent=new Date(d.timestamp).toLocaleString('pt-BR');
    $('case-info').textContent=`Caso ${d.case} | ${d.mode === 'replay' ? 'Demonstração' : 'Simulação histórica BT'} | ${d.source_date} / ${d.source_time}`;
    current=d.image_id;
  } catch(e) { $('connection-status').textContent='Falha de comunicação — último resultado preservado'; }
  finally { setTimeout(refresh,1000); }
}
refresh();
