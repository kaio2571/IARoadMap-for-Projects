# Full Context Ingestion (FCI)

Status: proposta arquitetural para avaliação. Ainda não implementada no runtime.

## Objetivo

Oferecer um modo de análise que preserve e disponibilize o conteúdo integral do conjunto de arquivos textuais elegíveis de um snapshot do repositório, sem exigir resumo prévio, embeddings, RAG ou recuperação seletiva como pré-condição.

O FCI é uma estratégia de ingestão e disponibilização de contexto, não uma alegação de que um modelo raciocinará perfeitamente sobre todos os tokens.

## Definição operacional de "integral"

"100% do repositório" precisa de um denominador verificável. O sistema deve criar um manifesto do snapshot contendo:
- todos os caminhos Git-tracked;
- arquivos untracked, se o usuário optar explicitamente por incluí-los;
- arquivos ignorados e motivos de exclusão;
- arquivos binários e seus hashes/metadados;
- symlinks e destino lógico, sem seguir caminhos externos por padrão;
- arquivos vazios;
- tamanho em bytes e hash SHA-256 dos arquivos incluídos;
- codificação e estado de decodificação;
- quantidade de tokens estimada por arquivo e total.

O modo padrão inclui todos os arquivos textuais legíveis dentro do escopo aprovado. Segredos, credenciais, arquivos de configuração sensíveis e dados pessoais exigem política explícita; a detecção de segredo deve bloquear ou mascarar exportação externa. Arquivos binários não podem ser representados fielmente por concatenação textual: registrar sua existência e hash, e oferecer análise especializada separada quando necessária.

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
