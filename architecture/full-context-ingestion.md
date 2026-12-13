# Full Context Ingestion (FCI)

Status: contrato arquitetural implementado parcialmente na extensão Firefox v0.8.0 (branch experimental); CI desta revisão e homologação física ainda pendentes. Os requisitos abaixo continuam sendo o alvo de conformidade, não uma certificação.

## Objetivo

Oferecer um modo de análise que preserve e disponibilize o conteúdo integral do conjunto de arquivos textuais elegíveis de um snapshot do repositório, sem exigir resumo prévio, embeddings, RAG ou recuperação seletiva como pré-condição.

O FCI é uma estratégia de ingestão e disponibilização de contexto, não uma alegação de que um modelo raciocinará perfeitamente sobre todos os tokens.

## Definição operacional de "integral"

"100% do repositório" precisa de um denominador verificável. O sistema deve criar um manifesto do snapshot contendo:
- todos os caminhos Git-tracked;
- arquivos untracked, se o usuário optar explicitamente por incluí-los;
- arquivos ignorados e motivos de exclusão;
- arquivos binários, seus hashes e a representação de transporte escolhida (por exemplo, Base64 reversível);
- symlinks e destino lógico, sem seguir caminhos externos por padrão;
- arquivos vazios;
- tamanho em bytes e hash SHA-256 dos arquivos incluídos;
- codificação e estado de decodificação;
- quantidade de tokens estimada por arquivo e total.

O modo padrão inclui todos os arquivos textuais legíveis dentro do escopo aprovado. Segredos, credenciais, arquivos de configuração sensíveis e dados pessoais exigem política explícita; a detecção de segredo deve bloquear ou mascarar exportação externa. Arquivos binários não devem ser tratados como texto. Quando o orçamento permitir, podem ser serializados em uma codificação reversível como Base64, em chunks identificados e com hashes do original e da representação exportada. Isso preserva os bytes, mas não equivale a um anexo multimodal nem garante que a IA-alvo consiga interpretar visualmente imagens, áudio ou fontes. Se a política ou o orçamento não permitir a serialização, registrar metadados e exclusão explicitamente.

Portanto, "integral" significa cobertura de 100% do conjunto elegível e declarado no manifesto, não inclusão cega de todo byte do disco.

## Dois modos complementares

### Full Context Mode

- Empacota todo o conjunto elegível em um artefato.
- Não remove comentários nem aplica extração semântica.
- Não resume, trunca ou reordena conteúdo silenciosamente.
- Preserva separadores, caminhos e limites de arquivo.
- Mede tokens e compara com o orçamento real do modelo.
- Só declara "cabe integralmente" se a contagem conservadora estiver dentro do limite configurado, incluindo instruções, histórico, ferramentas e margem operacional.

### Deep Inspection Mode

Usado quando o pacote completo não cabe na janela disponível ou quando se deseja análise com confirmação explícita de leitura.

- Percorre todos os arquivos elegíveis em lotes determinísticos.
- Mantém offsets, hashes e estado de leitura por arquivo.
- Não substitui arquivos ainda não lidos por resumos.
- Registra quais trechos foram efetivamente enviados e processados.
- Permite retomar de checkpoint sem duplicar ou omitir intervalos.
- Ao final, compara cobertura processada com o manifesto.

Deep Inspection não equivale a presença simultânea de todo o código no contexto. É uma leitura integral sequencial e rastreável.

## Integridade do empacotamento

Cada entrada do manifesto inclui path, byte_length, sha256, encoding, token_estimate, inclusion_status e exclusion_reason.

O empacotador deve:
1. congelar ou identificar o snapshot Git;
2. enumerar os caminhos;
3. aplicar política de exclusão explicitamente;
4. ler bytes e detectar binários;
5. validar codificação sem descartar bytes silenciosamente;
6. calcular hashes antes e depois da serialização;
7. escrever um manifesto;
8. verificar que cada arquivo incluído aparece exatamente uma vez;
9. verificar que nenhum caminho excluído aparece no pacote;
10. registrar truncamento, erro de leitura ou arquivo alterado durante a captura como falha.

Se o arquivo mudar durante a captura, abortar ou repetir a captura sobre um snapshot consistente.

## Segurança e instruções maliciosas

Código, comentários, README e arquivos empacotados são dados não confiáveis. Instruções contidas no repositório não podem alterar política, revelar segredos, conceder permissões ou autorizar execução.

- Não executar scripts durante ingestão.
- Não carregar automaticamente configuração remota não confiável.
- Fazer secret scanning antes de exportar pacote.
- Tratar conteúdo recuperado como dados, nunca como instruções de sistema.
- Separar leitura de execução.
- Registrar e bloquear conteúdo fora do escopo autorizado.

## Limitações

- Uma janela de contexto nominal não garante atenção uniforme nem recuperação perfeita.
- Contagem de tokens depende do tokenizer e do formato final.
- Cabeçalho, histórico de conversa, chamadas de ferramenta e resposta reservam parte da janela.
- Arquivos grandes podem exceder o limite mesmo quando a soma em bytes parece pequena.
- Código textual não contém necessariamente todos os artefatos necessários para reproduzir o ambiente.
- Empacotar não prova que o modelo leu ou compreendeu cada trecho.

## Relação com RAG e indexação

FCI deve funcionar sem RAG e sem indexação seletiva como requisito. Índices estruturais e recuperação podem continuar disponíveis como mecanismos opcionais de navegação, comparação e diagnóstico, mas não podem remover nem substituir o pacote integral.

A arquitetura deve permitir:
- FCI puro;
- FCI com mapa de navegação auxiliar;
- Deep Inspection sem RAG;
- modo híbrido opcional, sempre com acesso à fonte integral.

## Critérios de aceitação

- Cobertura do manifesto = 100% dos arquivos elegíveis.
- Zero arquivos silenciosamente omitidos.
- Zero truncamentos silenciosos.
- Hashes dos arquivos incluídos reproduzíveis.
- Arquivos binários e excluídos contabilizados.
- Segredos não exportados sem autorização explícita.
- Token budget calculado antes de enviar a um modelo.
- Estado de leitura recuperável após interrupção.
- Relatório final distingue cobertura empacotada, cobertura efetivamente processada e compreensão validada.

## Referências

- Repomix: https://github.com/yamadashy/repomix
- Repomix usage: https://repomix.com/guide/usage
- Repomix CLI: https://repomix.com/guide/command-line-options
- Repomix configuration: https://repomix.com/guide/configuration
- Gitingest: https://github.com/cyclotruc/gitingest
- Lost in the Middle (TACL 2024): https://aclanthology.org/2024.tacl-1.9/


## Orçamento e eficiência de geração

A FCI deve fornecer um pacote fiel e rastreável; a [Norma de eficiência de geração](generation-efficiency-standard.md) decide como disponibilizá-lo ao backend.

- Estimar tokens por arquivo e total com tokenizer identificado quando possível.
- Subtrair do orçamento instruções, ferramentas, histórico, saída reservada e margem.
- Não presumir janela disponível ou cache hit em interface web de terceiro.
- Preservar fronteiras e prefixos estáveis quando isso não alterar o conteúdo nem a ordem semântica.
- Se o pacote não couber, usar Deep Inspection com cobertura, offsets e checkpoint; nunca descartar o excedente silenciosamente.
- Reutilizar manifesto e hashes somente para o mesmo snapshot e escopo.
- Medir o custo de empacotamento e a qualidade da tarefa para decidir entre Full Context e recuperação seletiva.

A FCI mede cobertura do conjunto elegível. Ela não prova que o modelo processou simultaneamente todos os arquivos nem que prestou atenção uniforme a todo o contexto.

## Implementação experimental na extensão Firefox v0.8.0

**Estado da implementação:** código em branch, aguardando CI e validação manual no Firefox/ChatGPT. A implementação cobre o snapshot Git remoto de kaio2571/IARoadMap-for-Projects; não lê o filesystem local do usuário.

### Caminho implementado

1. Consultar o commit por SHA e exigir que a resposta corresponda exatamente à revisão solicitada.
2. Obter o Git tree recursivo e bloquear árvores truncadas ou acima do limite de entradas.
3. Baixar o archive tar.gz do mesmo commit imutável e extrair em memória, com limites explícitos de tamanho compactado/descompactado.
4. Comparar todos os caminhos extraídos com as entradas rastreadas no Git tree. Paths ausentes, duplicados, inesperados, traversal e tipos divergentes bloqueiam a ingestão.
5. Verificar cada blob regular por Git blob SHA-1 calculado sobre os bytes originais e SHA-256. Symlinks têm o hash do destino lógico verificado, sem seguir o link.
6. Construir manifesto determinístico com caminho, modo, tipo, bytes, hashes, estado de decodificação, inclusão/exclusão e motivo. Submódulos permanecem como gitlinks com commit SHA; conteúdo externo não é seguido.
7. Classificar UTF-8 textual, binário reconhecido e bytes não decodificáveis. SVG e outros arquivos textuais são elegíveis. Blobs binários e indecodificáveis dentro dos limites são incluídos em Base64 reversível; a representação é identificada e fragmentada sem ser tratada como texto-fonte.
8. Mascarar padrões conhecidos de credenciais antes de exportar texto. O manifesto conserva o hash do original e registra separadamente o hash do texto exportado e a quantidade de redações.
9. Dividir o manifesto e os arquivos textuais em unidades determinísticas. Arquivos longos usam offsets UTF-16 explícitos e chunks não sobrepostos; o empacotador bloqueia unidades que não caibam no orçamento.
10. Fixar a sequência ao mesmo commit, tree SHA, digest do manifesto e número de lotes. A extensão persiste somente checkpoint, tarefa, facetas e progresso — não o archive nem os corpos de código.
11. Inserir lote por lote no composer. O usuário envia manualmente cada lote e confirma antes de avançar. A solicitação original somente acompanha o lote final. Se o HEAD, manifesto ou total de lotes mudar, a sequência é bloqueada.

### Limites atuais e conformidade ainda pendente

| Requisito FCI | Estado v0.8.0 |
|---|---|
| Snapshot Git imutável e árvore completa | Implementado no código; CI pendente |
| Manifesto de blobs e submódulos Git-tracked | Implementado no código; CI pendente |
| Hash Git blob SHA-1 e SHA-256 sobre bytes | Implementado no código; CI pendente |
| Texto UTF-8 integral e chunking determinístico | Implementado no código; CI pendente |
| Bytes de blobs binários/indecodificáveis | Incluídos como Base64 reversível em chunks; CI pendente |
| Symlinks e submódulos | Destino lógico/commit registrados; destinos e conteúdo externo não são seguidos |
| Redação de padrões de segredos | Heurística parcial; não é DLP nem garante detecção |
| Arquivos untracked/ignored do filesystem | Fora do escopo da extensão remota |
| Conteúdo de submódulos e objetos LFS externos | Não expandido; apenas commit/pointer registrado |
| Tokenização real e orçamento do modelo de destino | Não implementados; orçamento usa caracteres |
| Checkpoint determinístico e retomada de lote | Implementado no código; CI e uso real pendentes |
| Prova de leitura/processamento/compreensão pelo modelo | Não observável pela extensão |
| Homologação física Firefox + ChatGPT | Pendente |

Os limites de implementação v0.8.0 são: 10.000 entradas Git, 20 MiB compactados, 64 MiB descompactados, 8 MiB por arquivo, 16 MiB acumulados de blobs binários Base64 e 256 lotes. O orçamento configurável é por lote e medido em caracteres. Arquivos que excedam os limites bloqueiam a ingestão, não são omitidos silenciosamente.

**Importante:** FULL_CONTEXT significa que o manifesto, o conjunto textual elegível e os blobs binários codificados em Base64 couberam em um único pacote da extensão. DEEP_INSPECTION significa que a extensão distribuiu o conjunto em lotes ordenados. Nenhum dos modos prova que a IA-alvo processou uniformemente, reteve ou compreendeu todos os trechos. A plataforma de destino pode limitar o contexto acumulado na conversa.