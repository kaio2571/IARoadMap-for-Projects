import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "./task-markers.js";

const STOP_WORDS = new Set((
  "a o as os um uma uns umas de da do das dos em no na nos nas para por pelo pela " +
  "com sem sobre entre ate apos antes e ou mas que se eu voce meu minha meus minhas " +
  "me lhe nos suas seu sua favor preciso quero queria gostaria pode poderia deve devemos " +
  "fazer faca faz ser estar ter haver isso isto aquilo aqui ali esse essa este esta estes " +
  "estas como qual quais quando onde porque muito mais menos melhor mesmo apenas agora veja " +
  "interno interna internos internas necessario necessaria necessarios necessarias " +
  "the and or a an of to for with without please i me my we you your it this that is are " +
  "can could should would need want make do be have has"
).split(/\s+/));

const ALIASES = {
  implementar:["procedimento","passos","workflow","verificacao","instruction","rollback"],
  implementacao:["procedimento","passos","workflow","verificacao","instruction","rollback"],
  implemente:["procedimento","passos","workflow","verificacao","instruction"],
  desenvolver:["procedimento","passos","workflow","verificacao","instruction"],
  construir:["procedimento","passos","workflow","verificacao","instruction"],
  criar:["procedimento","passos","workflow","verificacao","instruction"],
  treine:["procedimento","passos","pre-requisitos","validacao","verificacao","workflow","instruction"],
  treinar:["procedimento","passos","pre-requisitos","validacao","verificacao","workflow","instruction"],
  treinamento:["procedimento","passos","pre-requisitos","validacao","verificacao","workflow","instruction"],
  treino:["procedimento","passos","validacao","verificacao","workflow","instruction"],
  agente:["workflow","instruction","analysis"],
  agentes:["workflow","instruction","analysis"],
  regra:["workflow","instruction"],
  regras:["workflow","instruction"],
  roadmap:["workflow","instruction","analysis"],
  melhoria:["comparacao","alternativas","riscos","recomendacao","validacao","evidencia","fato"],
  melhorias:["comparacao","alternativas","riscos","recomendacao","validacao","evidencia","fato"],
  analisar:["analysis","evidencia","fato","hipotese"],
  analise:["analysis","evidencia","fato","hipotese"],
  avaliar:["comparacao","alternativas","riscos","recomendacao","evidencia"],
  avaliacao:["comparacao","alternativas","riscos","recomendacao","evidencia"],
  alteracao:["procedimento","passos","verificacao","validacao"],
  alterar:["procedimento","passos","verificacao","validacao"],
  modificar:["procedimento","passos","verificacao","validacao"],
  refatorar:["procedimento","passos","verificacao","validacao","rollback"],
  integrar:["procedimento","passos","workflow","verificacao"],
  integracao:["procedimento","passos","workflow","verificacao"],
  programar:["procedimento","passos","verificacao","instruction"],
  codificar:["procedimento","passos","verificacao","instruction"],
  codigo:["procedimento","passos","verificacao","instruction"],
  software:["procedimento","passos","verificacao","instruction"],
  backend:["procedimento","passos","verificacao","instruction"],
  frontend:["procedimento","passos","verificacao","instruction"],
  api:["procedimento","passos","verificacao","instruction"],
  auditar:["evidencia","fonte","citacao","verificacao","validacao"],
  auditoria:["evidencia","fonte","citacao","verificacao","validacao"],
  corrigir:["procedimento","passos","verificacao","validacao","rollback"],
  configurar:["procedimento","passos","pre-requisitos","verificacao"],
  instalar:["procedimento","passos","pre-requisitos","verificacao"],
  executar:["procedimento","passos","workflow","verificacao"],
  validar:["verificacao","validacao","evidencia","confiabilidade"],
  testar:["verificacao","validacao","evidencia"],
  teste:["verificacao","validacao","evidencia"],
  comparar:["comparacao","alternativas","custos","riscos","recomendacao"],
  compare:["comparacao","alternativas","custos","riscos","recomendacao"],
  alternativa:["comparacao","alternativas","custos","riscos"],
  alternativas:["comparacao","custos","riscos","recomendacao"],
  melhor:["comparacao","alternativas","custos","riscos","recomendacao"],
  decidir:["comparacao","decisao","alternativas","riscos"],
  decisao:["comparacao","alternativas","custos","riscos"],
  resumir:["sintese","resumo","documento","fonte","fidelidade"],
  resuma:["sintese","resumo","documento","fonte","fidelidade"],
  resumo:["sintese","documento","fonte","fidelidade"],
  sintetizar:["sintese","resumo","documento","fonte","fidelidade"],
  sintese:["resumo","documento","fonte","fidelidade"],
  citar:["fonte","citacao","evidencia","referencia"],
  citacao:["fonte","evidencia","referencia","confiabilidade"],
  fontes:["fonte","evidencia","referencia","fidelidade"],
  evidencias:["evidencia","fonte","citacao","fato"],
  confiavel:["confiabilidade","evidencia","fonte","fato"],
  incerteza:["incerteza","desconhecido","confianca","lacuna","hipotese"],
  incerto:["incerteza","desconhecido","confianca","lacuna"],
  duvida:["incerteza","desconhecido","confianca","hipotese"],
  desconhecido:["incerteza","confianca","lacuna","hipotese"],
  certeza:["incerteza","confianca","hipotese"],
  lacuna:["incerteza","desconhecido","hipotese"]
};

const FIELD_WEIGHTS = [
  ["title",10],["tags",8],["keywords",7],["description",5],["purpose",3]
];

function normalize(value){
  return String(value||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLocaleLowerCase("pt-BR").trim();
}
function tokenize(value){return normalize(value).match(/[a-z0-9]+/g)||[];}
function variants(token){
  const out=new Set([token]);
  if(token.length>4&&token.endsWith("s"))out.add(token.slice(0,-1));
  if(token.length>5&&token.endsWith("es"))out.add(token.slice(0,-2));
  return [...out];
}
function expand(token){
  const out=new Set(variants(token));
  for(const alias of ALIASES[token]||[])for(const item of variants(alias))out.add(item);
  return [...out];
}
function entryFields(entry){
  return {
    title:tokenize(entry.title),
    tags:tokenize((entry.tags||[]).join(" ")),
    keywords:tokenize((entry.keywords||[]).join(" ")),
    description:tokenize(entry.description),
    purpose:tokenize((entry.purpose||[]).join(" "))
  };
}
function rankEntry(entry,queryTokens,queryVariants){
  const fields=entryFields(entry);
  const matched=[];
  const matchedFields=new Set();
  let score=0,bestWeight=0;
  for(let i=0;i<queryTokens.length;i+=1){
    let weight=0,fieldName="";
    for(const [field,fieldWeight] of FIELD_WEIGHTS){
      if(queryVariants[i].some(v=>fields[field].includes(v))&&fieldWeight>weight){
        weight=fieldWeight;fieldName=field;
      }
    }
    if(weight){matched.push(queryTokens[i]);matchedFields.add(fieldName);score+=weight;bestWeight=Math.max(bestWeight,weight);}
  }
  const expanded=new Set(queryVariants.flat());
  const titleTokens=fields.title;
  const titleCoverage=titleTokens.length
    ? titleTokens.filter(token=>variants(token).some(v=>expanded.has(v))).length/titleTokens.length
    : 0;
  const titlePhraseMatch=titleTokens.length>0&&titleCoverage>=(titleTokens.length===1?1:0.6);
  if(titlePhraseMatch)score+=10;
  const matchedTerms=[...new Set(matched)];
  const coverage=queryTokens.length?matchedTerms.length/queryTokens.length:0;
  const strong=titlePhraseMatch||
    (matchedTerms.length>=2&&score>=9)||
    (matchedTerms.length===1&&queryTokens.length<=2&&bestWeight>=7);
  if(!strong)return null;
  return {
    entry,score,
    confidence:Math.min(1,coverage*0.65+Math.min(score,30)/30*0.35),
    matchedTerms,matchedFields,titleCoverage
  };
}

export function extractUserTask(value){
  const source=String(value||"").trim();
  const begin=source.lastIndexOf(TASK_BEGIN_MARKER);
  if(begin<0)return source;
  const contentStart=begin+TASK_BEGIN_MARKER.length;
  const end=source.indexOf(TASK_END_MARKER,contentStart);
  if(end<0)return source;
  const task=source.slice(contentStart,end).trim();
  const appended=source.slice(end+TASK_END_MARKER.length).trim();
  return [task,appended].filter(Boolean).join("\n\n").trim();
}

export function rankEntriesForPrompt(entries,prompt,options={}){
  const queryTokens=[...new Set(tokenize(prompt).filter(t=>t.length>=3&&!STOP_WORDS.has(t)))].slice(0,80);
  if(!queryTokens.length)return {matches:[],draftMatches:[],queryTerms:[],eligibleCount:0};
  const queryVariants=queryTokens.map(expand);
  const eligible=(Array.isArray(entries)?entries:[]).filter(e=>e&&(e.status==="approved"||e.status==="draft"));
  const ranked=eligible.map(e=>rankEntry(e,queryTokens,queryVariants)).filter(Boolean)
    .sort((a,b)=>b.score-a.score||b.confidence-a.confidence||a.entry.id.localeCompare(b.entry.id,"en"));
  const approved=ranked.filter(x=>x.entry.status==="approved");
  const draftMatches=ranked.filter(x=>x.entry.status==="draft");
  const permitted=options.includeDrafts===true?ranked:approved;
  const maxEntries=Number.isInteger(options.maxEntries)?Math.max(1,Math.min(options.maxEntries,5)):3;
  const top=permitted.length?permitted[0].score:0;
  const matches=permitted.filter(x=>x.score>=Math.max(7,top*0.45)).slice(0,maxEntries);
  return {matches,draftMatches,queryTerms:queryTokens,eligibleCount:eligible.length};
}
