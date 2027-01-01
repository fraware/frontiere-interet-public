"use strict";
// Une tentative au début d'un exercice et, après succès, un retour facultatif.
// Les plafonds portent sur les paiements non actualisés de chaque branche possible.
function trajectoires(base, modes, plafonds, contrats, retour) {
  const {ans, taux}=base;
  const valide=x=>Number.isFinite(x)&&x>=0&&x<=1e12;
  if (!Number.isInteger(ans)||ans<1||ans>30||!valide(taux)||taux>100||
      !valide(retour)||plafonds.length!==ans||contrats.length!==ans||
      ![...plafonds,...contrats].every(valide)||modes.length!==2) throw RangeError("Exercices invalides");
  const poids=[0];
  for(let m=1;m<=12*ans;m++) poids.push(poids[m-1]+(1+taux/100)**(-m/12)/12);
  const plans=[];
  function ajouter(mode,debut,fin,x) {
    const p=x.risque/100, cout=x.equipe+x.maintien+(x.reste??0);
    const actif=12*debut+x.delai;
    let actualise=0;
    const annees=[];
    for(let i=0;i<ans;i++){
      const a=i*12,b=a+12,prix=contrats[i];
      const lancement=i===debut?x.depart:0;
      const sortie=i===fin?retour:0;
      const interne=i>=debut&&i<fin;
      const bas=interne?Math.min(b,Math.max(a,actif)):b;
      const haut=interne?Math.min(b,Math.max(a,actif+x.double)):b;
      const succes=lancement+sortie+((haut-a)*prix+(b-bas)*cout)/12;
      const echec=lancement+prix;
      const requis=p===0?succes:p===1?echec:Math.max(succes,echec);
      // Vérifier au centime supérieur les douzièmes d'euro non entiers.
      if(Math.ceil(requis*100-1e-6)>Math.round(plafonds[i]*100))return;
      actualise+=(lancement+(1-p)*sortie)*(1+taux/100)**(-i)+
        (1-p)*(prix*(poids[haut]-poids[a])+cout*(poids[b]-poids[bas]))+
        p*prix*(poids[b]-poids[a]);
      annees.push({succes:p===1?null:succes,echec:p===0?null:echec,requis,marge:plafonds[i]-requis});
    }
    plans.push({mode,debut,fin,actualise,annees});
  }
  ajouter("Contrat",ans,ans,{risque:0,depart:0,equipe:0,maintien:0,delai:0,double:0});
  modes.forEach((x,k)=>{
    if(![x.equipe,x.maintien,x.reste??0,x.depart,x.risque,x.delai,x.double].every(valide)||
      x.risque>100||![x.delai,x.double].every(Number.isInteger))throw RangeError("Mode invalide");
    if(x.risque===100)return;
    for(let a=0;a<ans;a++)for(let b=a+1;b<=ans;b++)
      if(12*(b-a)>x.delai+x.double)ajouter(k?"Mixte":"Interne",a,b,x);
  });
  return plans.sort((a,b)=>a.actualise-b.actualise);
}
if(typeof module!=="undefined")module.exports=trajectoires;
if(typeof document!=="undefined"){
  const f=document.getElementById("choix"),zone=document.getElementById("projection30");
  const saisie=document.getElementById("exercices30"),val=k=>f.elements[k].valueAsNumber;
  const euros=x=>x==null?"—":x.toLocaleString("fr-FR",{style:"currency",currency:"EUR"});
  const lire=id=>Object.fromEntries(Array.from(document.getElementById(id).elements,x=>[x.name,x.valueAsNumber]));
  const ligne=(tag,s)=>{const a=document.createElement(tag);a.textContent=s;zone.append(a)};
  function afficher(){
    zone.replaceChildren();
    const base=lire("base");
    if(!Number.isInteger(base.ans)||base.ans<1||base.ans>30)return;
    const n=base.ans;
    if(saisie.children.length!==n){
      const precedents=Array.from(saisie.querySelectorAll("input"),x=>x.value);
      saisie.replaceChildren();
      for(let i=0;i<n;i++){
        const d=document.createElement("div");d.className="devis";
        for(const [j,nom] of ["Crédits disponibles","Prix du contrat"].entries()){
          const label=document.createElement("label"),a=document.createElement("input");
          label.textContent="An "+(i+1)+" · "+nom+" (€)";
          Object.assign(a,{type:"number",name:(j?"tarif":"credit")+i,min:0,max:1e10,step:1,defaultValue:"",placeholder:j?"Prix de référence":"350 000"});
          a.value=precedents[2*i+j]??"";label.append(a);d.append(label);
        }
        saisie.append(d);
      }
    }
    if(!f.checkValidity())return;
    const serie=(k,v)=>Array.from({length:n},(_,i)=>f.elements[k+i].value===""?v:val(k+i));
    const budgets=serie("credit",350000),prix=serie("tarif",base.prix);
    const plans=trajectoires(base,[lire("interne"),lire("mixte")],budgets,prix,val("retour30"));
    const titre=p=>p.mode==="Contrat"?"Contrat maintenu":p.mode+" dès l’an "+(p.debut+1)+(p.fin<n?", retour au contrat en année "+(p.fin+1):", sans retour");
    if(!plans.length){ligne("strong","Aucune trajectoire ne couvre tous les exercices. Revoir les crédits ou les engagements.");return}
    const p=plans[0];
    ligne("strong",titre(p)+" · coût actualisé attendu "+euros(p.actualise));
    ligne("p",plans.length+" trajectoires admissibles. La marge correspond au scénario le plus coûteux de chaque année.");
    const table=document.createElement("table");
    function row(tag,cols){const tr=table.insertRow();for(const x of cols){const c=document.createElement(tag);c.textContent=x;tr.append(c)}}
    row("th",["An","Crédits","Succès ou maintien","Échec","Marge"]);
    p.annees.forEach((x,i)=>row("td",[i+1,euros(budgets[i]),euros(x.succes),euros(x.echec),euros(x.marge)]));
    zone.append(table);
    for(const nom of ["Contrat","Interne","Mixte"]){
      const q=plans.find(x=>x.mode===nom);
      if(!q)ligne("p",nom+" · aucune trajectoire admissible.");
      else if(q!==p)ligne("p",titre(q)+" · surcoût attendu "+euros(q.actualise-p.actualise));
    }
  }
  f.addEventListener("input",afficher);f.addEventListener("reset",()=>setTimeout(afficher,0));afficher();
}
