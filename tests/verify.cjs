// Run with node tests/verify.cjs from the repository root.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const ctx=vm.createContext({});
const {model,evaluate,flip}=vm.runInContext(['parameters','model'].map(s=>fs.readFileSync('docs/'+s+'.js','utf8')).join('\n')+'\n;({model,evaluate,flip})',ctx);
const expected={
  "C01": [
    4.855157444171024,
    [
      2.664850158897504,
      3.886476469346177,
      -4.0495371950506165,
      -19.344994252884444
    ],
    42,
    -6.308756325771178
  ],
  "C02": [
    -5.0368758942926775,
    [
      7.2963534326959945,
      -7.975709248523108,
      -6.710888089443523,
      -19.344994252884444
    ],
    40,
    6.127037875649526
  ],
  "C03": [
    15.897254684428642,
    [
      7.186079545224602,
      -9.293729883841918,
      -6.676290527816414,
      2.982833286999961
    ],
    41,
    -6.430572855455772
  ],
  "C04": [
    -16.041259916649068,
    [
      9.61210506959524,
      -22.473936237030014,
      -5.53279676019226,
      -19.344994252884444
    ],
    39,
    6.286567623235335
  ],
  "C05": [
    26.995815929030492,
    [
      5.531971233153712,
      -1.3856060719290606,
      -1.831744783056527,
      2.982833286999961
    ],
    42,
    -6.495925380796116
  ],
  "C06": [
    -26.844696605580943,
    [
      9.832652844538025,
      -21.155915601711204,
      -6.710888089443523,
      -30.508908022826645
    ],
    39,
    6.6470447042456655
  ]
};
assert.equal(model.cases.length,6);
function check(x,y){assert.ok(Math.abs(x-y)<1e-8,x+' differs from '+y)}
for(const c of model.cases){
  const [score,parts,alt,changed]=expected[c.id];
  const base=evaluate(c,c.dti);
  check(base.points,score);
  parts.forEach((v,i)=>check(v,base.parts[i]));
  const target=flip(c,c.dti);
  assert.equal(target.debt,alt);
  check(target.points,changed);
  for(let p=36;p<=49;p++){
    const result=evaluate(c,p), t=flip(c,p);
    assert.notEqual(t.approved,result.approved);
    assert.ok(Math.abs(t.points)>=2);
    for(let q=36;q<=49;q++){
      if(Math.abs(q-p)>=Math.abs(t.debt-p))continue;
      const other=evaluate(c,q);
      assert.ok(other.approved===result.approved||Math.abs(other.points)<2);
    }
  }
}
console.log("6 original scores, 24 contributions, 6 audited alternatives and 84 slider positions passed.");
