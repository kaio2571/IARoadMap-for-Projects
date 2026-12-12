import test from "node:test";
import assert from "node:assert/strict";
import { extractUserTask, rankEntriesForPrompt } from "../lib/auto-select.js";
import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "../lib/task-markers.js";

function entry(id,title,description,tags,keywords,status="approved"){
 return {id,title,description,category:"core",type:"instruction",tags,keywords,
  purpose:["workflow","instruction"],status,language:"pt-BR",content_sha256:"a".repeat(64)};
}
const catalog=[
 entry("core.procedure","Procedimento técnico verificável",
  "Estrutura passos com pré-requisitos, validação, riscos e recuperação.",
  ["procedimento","validação","segurança"],["passos","pré-requisitos","rollback","verificação"],"draft"),
 entry("core.compare","Comparação estruturada de alternativas",
  "Compara opções por critérios, custos, riscos e condições.",
  ["comparação","decisão","trade-offs"],["alternativas","custos","riscos","recomendação"]),
 entry("core.summarize","Síntese fiel de uma fonte",
  "Resumos fiéis ao material consultado, preservando escopo e limitações.",
  ["síntese","fontes","fidelidade"],["resumo","documento","fonte","limitações"]),
 entry("core.evidence","Resposta fundamentada em evidências",
  "Separa fatos, inferências e hipóteses e não inventa fontes.",
  ["evidência","confiabilidade","respostas"],["fonte","citação","fato","inferência","hipótese"])
];

test("identifica procedimentos técnicos pela intenção sem selecionar draft automaticamente",()=>{
 const r=rankEntriesForPrompt(catalog,"Preciso implementar procedimentos técnicos com passos e validação.");
 assert.equal(r.matches.length,0);
 assert.equal(r.draftMatches[0].entry.id,"core.procedure");
});
test("inclui regra draft somente após opt-in explícito",()=>{
 const r=rankEntriesForPrompt(catalog,"Preciso implementar procedimentos técnicos com passos e validação.",{includeDrafts:true});
 assert.equal(r.matches[0].entry.id,"core.procedure");
 assert.equal(r.matches[0].entry.status,"draft");
});
test("seleciona comparação em pedidos com alternativas, custos e riscos",()=>{
 const r=rankEntriesForPrompt(catalog,"Compare as alternativas considerando custos, riscos e recomendação.");
 assert.ok(r.matches.some(x=>x.entry.id==="core.compare"));
});
test("seleciona síntese fiel em pedidos de resumo de documentos",()=>{
 const r=rankEntriesForPrompt(catalog,"Resuma este documento preservando a fidelidade e as limitações da fonte.");
 assert.ok(r.matches.some(x=>x.entry.id==="core.summarize"));
});
test("não força regra quando o pedido não corresponde ao catálogo",()=>{
 const r=rankEntriesForPrompt(catalog,"Desenhe uma floresta ao pôr do sol com montanhas.");
 assert.deepEqual(r.matches,[]);
 assert.deepEqual(r.draftMatches,[]);
});
test("extrai a tarefa original e preserva texto acrescentado após o pacote",()=>{
 const value="contexto anterior\n"+TASK_BEGIN_MARKER+"\nCorrija o backend de downloads.\n"+
  TASK_END_MARKER+"\n\nE também valide a recuperação.";
 assert.equal(extractUserTask(value),"Corrija o backend de downloads.\n\nE também valide a recuperação.");
});
test("mantém intacto um prompt que ainda não recebeu pacote",()=>{
 assert.equal(extractUserTask("  Ajuste o frontend sem alterar a API.  "),"Ajuste o frontend sem alterar a API.");
});

test("recognizes implementation and integration vocabulary", () => {
  const result = rankEntriesForPrompt(catalog, "Corrija e integre o backend com testes e verificação.");
  assert.ok(result.draftMatches.some((item) => item.entry.id === "core.procedure"));
});

test("recognizes evidence-oriented requests", () => {
  const result = rankEntriesForPrompt(catalog, "Responda com evidências, fontes e citações verificáveis.");
  assert.ok(result.matches.some((item) => item.entry.id === "core.evidence"));
});

const roadmapCatalog = [
  entry("core.answer-with-evidence", "Resposta fundamentada em evidências",
    "Orienta respostas que separam fatos, inferências e hipóteses e não inventam fontes.",
    ["evidência", "confiabilidade", "respostas"], ["fonte", "citação", "fato", "inferência", "hipótese"], "draft"),
  entry("core.compare-options", "Comparação estruturada de alternativas",
    "Padroniza comparações por critérios, custos, riscos e condições de recomendação.",
    ["comparação", "decisão", "trade-offs"], ["alternativas", "custos", "riscos", "recomendação"], "draft"),
  entry("core.procedure", "Procedimento técnico verificável",
    "Estrutura procedimentos com pré-requisitos, passos, validação, riscos e recuperação.",
    ["procedimento", "validação", "segurança"], ["passos", "pré-requisitos", "rollback", "verificação"], "draft"),
  entry("core.summarize-source", "Síntese fiel de uma fonte",
    "Orienta resumos fiéis ao material consultado, preservando escopo e limitações.",
    ["síntese", "fontes", "fidelidade"], ["resumo", "documento", "fonte", "limitações"], "draft"),
  entry("core.uncertainty", "Tratamento explícito de incerteza",
    "Padroniza como declarar incerteza, lacunas e necessidade de esclarecimento.",
    ["incerteza", "honestidade", "abstenção"], ["limitações", "confiança", "hipótese", "desconhecido"], "draft")
];

test("reconhece o pedido exato de treinamento de agente com regras do roadmap e análise de melhorias", () => {
  const prompt = "agora treine um agente interno com as regras do ia roadmap e veja as melhorias necessárias";
  const result = rankEntriesForPrompt(roadmapCatalog, prompt, { includeDrafts: true, maxEntries: 3 });
  const ids = result.matches.map((item) => item.entry.id);
  assert.ok(ids.includes("core.procedure"), "deve selecionar procedimento verificável");
  assert.ok(ids.includes("core.compare-options"), "deve selecionar comparação para avaliar melhorias");
  assert.ok(ids.includes("core.answer-with-evidence"), "deve selecionar análise fundamentada em evidências");
  assert.equal(ids.length, 3, "deve limitar a seleção automática a três regras");
  assert.ok(result.matches.every((item) => item.matchedTerms.length >= 2));
});

test("mantém as regras experimentais bloqueadas sem opt-in mesmo para intenção reconhecida", () => {
  const prompt = "agora treine um agente interno com as regras do ia roadmap e veja as melhorias necessárias";
  const result = rankEntriesForPrompt(roadmapCatalog, prompt, { includeDrafts: false, maxEntries: 3 });
  assert.deepEqual(result.matches, []);
  assert.ok(result.draftMatches.length >= 3);
});
