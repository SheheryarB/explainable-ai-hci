// The source model measures income in thousands of USD and debt as an ordinal rank.
function evaluate(c, debt) {
  if (!Number.isInteger(debt) || debt < 36 || debt > 49) throw RangeError("Choose an integer from 36 to 49");
  const x = c.features.slice();
  x[3] += debt - c.dti;
  const parts = x.map((v,i) => 100 * model.weights[i+1] * (v-model.mean[i]) / model.sd[i]);
  const base = 100 * model.weights[0];
  const points = parts.reduce((total,value) => total+value,base);
  return {parts,base,points,approved:points>=0};
}
function flip(c, debt) {
  const current = evaluate(c,debt);
  for (let i=1; i<=13; i++) {
    for (const next of [debt-i,debt+i]) {
      if (next < 36 || next > 49) continue;
      const result = evaluate(c,next);
      if (result.approved !== current.approved && Math.abs(result.points)>=2)
        return {...result, debt:next};
    }
  }
  return null;
}
