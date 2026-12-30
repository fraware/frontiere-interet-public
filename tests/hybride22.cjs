const assert = require("node:assert/strict");
const calcul = require("../demande/hybride22.js");
let n = 0;
for (const taux of [0, 0.01, 3, 100])
  for (const risque of [0, 10, 99, 100])
    for (const delai of [0, 1, 55, 60, 61])
      for (const double of [0, 4, 5, 60])
        for (const reste of [0, 64000]) {
          const base = { prix: 210000, ans: 5, taux };
          const x = {
            risque,
            delai,
            double,
            reste,
            equipe: 81000,
            maintien: 8000,
            depart: 23000,
          };
          const r = calcul(base, x);
          let cout = x.depart,
            ref = 0;
          for (let i = 1; i <= 60; i++) {
            const w = (1 + taux / 100) ** (-i / 12) / 12;
            ref += base.prix * w;
            const succes =
              (i <= delai + double ? base.prix : 0) +
              (i > delai ? reste + x.equipe + x.maintien : 0);
            cout += (w * (risque * base.prix + (100 - risque) * succes)) / 100;
          }
          assert(
            Math.abs(cout - r.cout) < 1e-6 && Math.abs(ref - r.ref) < 1e-6,
          );
          if (risque === 100 || delai + double >= 60)
            assert.equal(r.seuil, null);
          else {
            const a = calcul({ ...base, prix: r.seuil }, x);
            assert(Math.abs(a.cout - a.ref) < 0.001);
          }
          n++;
        }
console.log(n, "scénarios vérifiés");
