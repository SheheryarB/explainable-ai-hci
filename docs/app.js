const el = id => document.getElementById(id);
const features = ['Annual income','Loan amount','Loan-to-value ratio','Debt-to-income ratio'];
const usd = n => '$'+n.toLocaleString('en-US');
const signed = n => (n<0?'−':'+')+Math.abs(n).toFixed(1);
let c=model.cases[0], mode=0;
const slider=el('debt');
function select(item){
  c=item;
  for(const b of el('cases').children) b.setAttribute('aria-pressed',b.textContent===item.id);
  slider.value=c.dti;
  el('caseid').textContent=c.id;
  el('income').textContent=usd(c.features[0]*1000);
  el('loan').textContent=usd(c.features[1]);
  el('ltv').textContent=+c.features[2].toFixed(2)+'%';
  el('original').textContent='Original '+c.dti+'%';
  render();
}
function render(){
  const debt=Number(slider.value);
  const r=evaluate(c,debt);
  el('pct').textContent=debt+'%';
  slider.setAttribute('aria-valuetext',debt+' percent');
  slider.style.setProperty('--progress',100*(debt-36)/13+'%');
  el('label').textContent=r.approved?'✓ Approved':'× Not approved';
  el('label').className=r.approved?'plus':'minus';
  el('score').textContent=signed(r.points)+' pts';
  let html='';
  if(mode===0){
    const max=Math.max(20,...r.parts.map(Math.abs));
    html='<div class="chart">'+r.parts.map((v,i)=>`<div class="row"><span>${features[i]}</span><div class="axis" aria-hidden="true"><i class="${v<0?'left':'right'}" style="width:${49*Math.abs(v)/max}%"></i></div><b>${signed(v)}</b></div>`).join('')+'</div><div class="legend">Reference '+signed(r.base)+' pts &nbsp; · &nbsp; Bars show points added or taken away.</div>';
  }else if(mode===1){
    html='<div class="copy">The model started at <b>'+signed(r.base)+' points</b>. '+r.parts.map((v,i)=>features[i]+(v<0?' subtracted ':' added ')+'<b>'+Math.abs(v).toFixed(1)+'</b> points.').join(' ')+'<p>The final score of '+signed(r.points)+' is '+(r.approved?'at or above':'below')+' the approval threshold. Displayed values are rounded.</p></div>';
  }else{
    const alt=flip(c,debt);
    html=alt?`<div class="copy">If debt payments ${alt.debt>debt?'rose':'fell'} from <b>${debt}% to ${alt.debt}%</b> of income, with all other inputs fixed, the model would ${alt.approved?'approve':'turn down'} the loan.<p class="delta">${signed(r.points)} &nbsp; → &nbsp; ${signed(alt.points)} points</p><button id="try">Try ${alt.debt}% debt-to-income →</button></div>`:'No alternative within the slider range crosses the threshold by two points.';
  }
  el('view').innerHTML=html;
  if(el('try')) el('try').onclick=()=>{slider.value=flip(c,debt).debt;render();slider.focus()};
}
for(const item of model.cases){
  const b=document.createElement('button');
  b.textContent=item.id;b.onclick=()=>select(item);el('cases').append(b);
}
Array.from(el('tabs').children).forEach((b,i)=>b.onclick=()=>{
  mode=i;
  for(const tab of el('tabs').children)tab.setAttribute('aria-pressed',tab===b);
  render();
});
slider.oninput=render;
el('reset').onclick=()=>select(c);
select(c);
