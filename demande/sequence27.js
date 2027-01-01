"use strict";
// À deux études, mélanger deux lois de fiabilité qui ont les mêmes marginales.
// Les erreurs de tirage et le calendrier sont indépendants de la fiabilité.
function sequences(r, etudes, budget, partage, calendrier=null) {
  // Deux durées par devis. Un tirage commun des livraisons conserve les marginales.
  if(calendrier && (!Number.isFinite(calendrier.jour)||calendrier.jour<0||
     !(calendrier.lien>=0 && calendrier.lien<=1)||!Number.isFinite(calendrier.lien)||
     etudes.some(e=>!Number.isFinite(e.delai)||!Number.isFinite(e.limite)||
        e.delai<0||e.limite<e.delai))) throw new RangeError("Calendrier invalide");
  const horizon=calendrier?.horizon??Infinity;
  const perte=calendrier?.perte??0;
  const abandon=calendrier?.abandon;
  if((calendrier?.horizon!=null && (!Number.isFinite(horizon)||horizon<0)) ||
     !Number.isFinite(perte)||perte<0 ||
     (abandon!=null && (!Number.isFinite(abandon)||abandon<0)))throw new RangeError("Contraintes invalides");
  const depart=abandon!=null && abandon<r.avant?3:r.totaux.indexOf(r.avant);
  const reference=depart===3?abandon:r.avant;
  const maximum=e=>e.p===1?e.delai:e.limite;
  const duree=(i,z)=>z===null?etudes[i].limite:etudes[i].delai;
  function ponctualite(i,z,j){
    const a=etudes[i].p,b=etudes[j].p;
    if(!calendrier||!calendrier.lien)return b;
    const commun=z===null?Math.max(0,b-a)/(1-a):Math.min(a,b)/a;
    return b+calendrier.lien*(commun-b);
  }
  if (!Number.isFinite(budget) || budget<0 || !Number.isFinite(partage) ||
      partage<0 || partage>1 || etudes.length!==5 || etudes.some(e=>
        [e.p,e.q,e.prix,e.attente].some(x=>!Number.isFinite(x)||x<0)||e.p>1||e.q>1))
    throw new RangeError("Paramètres invalides");
  const signaux=r.dimensions.map(d=>[...d.filter(x=>x[1]>0),[null,1]]);
  function canal(i,[z,m],vrai,p=etudes[i].p){
    const q=etudes[i].q;
    if(z===null)return [1-p,0];
    const variation=p*(Number(z===vrai)-m);
    return [p*m+q*variation,variation];
  }
  // Pour chaque signal, conserver les coûts joints aux deux extrêmes.
  // Une stratégie fixée a alors un coût affine dans le poids de mélange.
  function cellules(i,a,j,b){
    const debut=[0,0,0], fin=[0,0,0];
    const qi=etudes[i].q,qj=j<0?0:etudes[j].q;
    const cov=Math.min(qi,qj)-qi*qj;
    let masse=0;
    for(const s of r.scenarios){
      const [u,du]=canal(i,a,s.etats[i]);
      const [v,dv]=j<0?[1,0]:canal(j,b,s.etats[j],ponctualite(i,a[0],j));
      const p=u*v, q=p+cov*du*dv;
      if(q< -1e-12)throw Error("Probabilité négative");
      masse+=s.poids*p;
      for(let k=0;k<3;k++){
        const c=s.poids*s.montants[k];
        debut[k]+=c*p;fin[k]+=c*q;
      }
    }
    if(abandon!=null){debut.push(masse*abandon);fin.push(masse*abandon);}
    return {debut,fin,masse};
  }
  const interpolation=(x,y,t)=>x+(y-x)*t;
  function decision(c,t){
    const couts=c.debut.map((v,k)=>interpolation(v,c.fin[k],t));
    const k=couts.indexOf(Math.min(...couts));
    return {u:c.debut[k],v:c.fin[k],k};
  }
  const plans=[];
  for(let i=0;i<5;i++){
    const e=etudes[i];
    if(e.prix>budget || maximum(e)>horizon)continue;
    const branches=[];
    for(const a of signaux[i]){
      const seul=cellules(i,a,-1,null);
      if(!seul.masse)continue;
      const suites=[{j:-1,issues:[seul]}];
      for(let j=0;j<5;j++){
        if(maximum(etudes[j])>horizon || j===i || e.prix+etudes[j].prix>budget)continue;
        suites.push({j,issues:signaux[j].map(b=>cellules(i,a,j,b))});
      }
      branches.push({signal:a[0],masse:seul.masse,suites});
    }
    plans.push({i,branches});
  }
  function optimiser(t){
    const actions=[{i:-1,j:-1,mode:"aucune",net:0,bas:0,haut:0,prix:0,jours:0,regles:[]}];
    for(const {i,branches} of plans){
      const e=etudes[i];
      // -2 choisit le second devis après observation. -1 s'arrête au premier.
      for(const j of [-2,...branches[0].suites.map(s=>s.j).filter(k=>k===-1||k>i)]){
        let bas=reference-e.prix-perte-(calendrier?0:e.attente),haut=bas,prix=e.prix,jours=0;
        const regles=[];
        for(const branche of branches){
          let choix;
          for(const suite of branche.suites){
            if(j!==-2 && j!==suite.j)continue;
            const f=etudes[suite.j];
            let delai=0;
            if(calendrier){
              const d=duree(i,branche.signal);
              delai=d;
              if(f){
                const p=ponctualite(i,branche.signal,suite.j);
                if(j===-2 && d+(p===1?f.delai:f.limite)>horizon)continue;
                const fin=h=>j===-2?d+h:Math.max(d,h);
                delai=p*fin(f.delai)+(1-p)*fin(f.limite);
              }
            }
            const cout=calendrier?(f?f.prix+perte:0)+delai*calendrier.jour:f?f.prix+(j===-2?f.attente:Math.max(0,f.attente-e.attente)):0;
            let u=cout*branche.masse,v=u;
            const decisions=[];
            for(const issue of suite.issues){
              const d=decision(issue,t);
              u+=d.u;v+=d.v;decisions.push(d.k);
            }
            const total=interpolation(u,v,t);
            if(!choix || total<choix.total)
              choix={u,v,total,delai,suivante:suite.j,decisions};
          }
          jours+=branche.masse*choix.delai;
          bas-=choix.u;haut-=choix.v;
          prix+=branche.masse*(etudes[choix.suivante]?.prix||0);
          regles.push({signal:branche.signal,probabilite:branche.masse,
            suivante:choix.suivante,decisions:choix.decisions});
        }
        actions.push({i,j,mode:j===-2?"successif":j===-1?"isolé":"parallèle",
          bas,haut,net:interpolation(bas,haut,t),prix,jours,regles});
      }
    }
    return actions.sort((a,b)=>b.net-a.net||
      a.prix-b.prix||a.regles.length-b.regles.length||Number(a.j===-2)-Number(b.j===-2));
  }
  const classement=optimiser(partage);
  const a=optimiser(0)[0],b=optimiser(1)[0],p=classement[0];
  return {depart,reference,classement,independant:a,commun:b,plancher:Math.min(p.bas,p.haut),
    regret:Math.max(0,a.net-p.bas,b.net-p.haut),signaux};
}
if(typeof module!=="undefined")module.exports=sequences;
if(typeof document!=="undefined"){
  const f=document.getElementById("choix"),zone=document.getElementById("sequence");
  const noms=["Prix du contrat","Équipe et maintien","Transition","Prestation résiduelle","Retard et risque"];
  const euros=x=>x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  const titre=x=>x.i<0?"Aucune étude":noms[x.i]+(x.j===-2?" en premier":x.j<0?" seule":" et "+noms[x.j]+" en parallèle");
  const ligne=(tag,s)=>{const a=document.createElement(tag);a.textContent=s;zone.append(a)};
  const valeur=(z,i)=>z===null?"Non livrée":i===4?["Normal","Dégradé"][z]:["Bas","Central","Haut"][z+1];
  const options=["contrat","équipe interne","solution mixte","abandon du projet"];
  function afficher(){
    zone.replaceChildren();
    if(!f.checkValidity())return;
    const lire=id=>Object.fromEntries(Array.from(document.getElementById(id).elements,x=>[x.name,x.valueAsNumber]));
    const r=valeurInformation(lire("base"),[lire("interne"),lire("mixte")],{...lire("plage"),...lire("information")},calcul);
    const p=lire("budget26"),t=f.elements.partage.valueAsNumber/100;
    const e=noms.map((_,i)=>({prix:p["prix"+i],attente:p["attente"+i],p:p["livraison"+i]/100,q:p["qualite"+i]/100}));
    const champ=f.elements.coutJour;
    const c=champ?{jour:champ.valueAsNumber,lien:f.elements.retards.valueAsNumber/100}:null;
    if(c)for(const [i,x] of e.entries()){
      x.delai=f.elements["duree"+i].valueAsNumber;
      x.limite=f.elements["limite"+i].valueAsNumber;
      if(x.limite<x.delai){ligne("p","Le délai maximal doit couvrir le délai normal pour "+noms[i]+".");return;}
    }
    if(c && f.elements.horizon){
      c.horizon=f.elements.horizon.valueAsNumber;
      c.perte=f.elements.perte.valueAsNumber;
      if(f.elements.sortie.checked)c.abandon=f.elements.abandon.valueAsNumber;
    }
    const s=sequences(r,e,p.budget,t,c),a=s.classement[0];
    ligne("h2","Décider en deux étapes au maximum");
    if(c?.horizon!=null){
      ligne("p","Décision immédiate · "+options[s.depart]+" pour "+euros(s.reference)+". Échéance impérative à "+c.horizon+" jours.");
      ligne("p","Perte irréversible attendue · "+euros(a.i<0?0:c.perte*(1+a.regles.reduce((v,b)=>v+(b.suivante>=0?b.probabilite:0),0))));
    }
    ligne("strong",titre(a)+" · gain net attendu "+euros(a.net));
    if(c)ligne("p","Attente moyenne de "+a.jours.toLocaleString("fr-FR",{maximumFractionDigits:2})+" jours, soit "+euros(Math.round(a.jours*1e8)/1e8*c.jour)+".");
    ligne("p","Commandes moyennes "+euros(a.prix)+". Le budget de "+euros(p.budget)+" est respecté pour chaque suite possible.");
    ligne("p","En conservant toutes les décisions de ce plan, son gain attendu minimal vaut "+euros(s.plancher)+". Écart maximal au meilleur choix adapté au degré de dépendance "+euros(s.regret)+".");
    if(s.plancher<-.005)ligne("strong","Ce plan risque de coûter plus cher que la décision sans étude.");
    for(const [nom,x] of [["Fiabilités indépendantes",s.independant],["Fiabilité liée à un facteur commun",s.commun]])
      ligne("p",nom+" · "+titre(x)+" · "+euros(x.net));
    if(a.i<0)return;
    ligne("h3",a.j>=0?"Décision selon les deux résultats":"Après le premier résultat");
    for(const b of a.regles){
      const j=b.suivante;
      let condition=e[j]?.p;
      if(c && j>=0 && c.lien){
        const p=e[a.i].p;
        const lie=b.signal===null?Math.max(0,condition-p)/(1-p):Math.min(p,condition)/p;
        condition+=c.lien*(lie-condition);
      }
      const debut=valeur(b.signal,a.i)+" ("+(100*b.probabilite).toFixed(1)+" %) — ";
      ligne("p",debut+(j<0?"arrêter les études et retenir "+options[b.decisions[0]]:
        (a.j===-2?"commander ":"consulter ")+noms[j]+". "+s.signaux[j].flatMap(([z],k)=>
        (z===null?condition===1:condition===0)?[]:[valeur(z,j)+" → "+options[b.decisions[k]]]).join(" · ")));
    }
  }
  f.addEventListener("input",afficher);f.addEventListener("change",afficher);
  f.addEventListener("reset",()=>setTimeout(afficher,0));afficher();
}
