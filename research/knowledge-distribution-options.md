# Pesquisa — distribuição do Knowledge Repository

- Data de acesso: 2026-11-29.
- Status: análise documental inicial; nenhum fetch foi executado a partir de uma extensão real.
- Escopo: escolher como a extensão obtém catálogo e conteúdo público do GitHub.

## 1. Requisitos

- Repositório público como fonte canônica.
- Revisão imutável por commit SHA.
- Sem token pessoal GitHub embutido na extensão.
- Permissões de host mínimas e explicadas ao usuário.
- Cache local e atualização controlada.
- Nenhum conteúdo remoto executável.
- Recuperação da última versão íntegra.
- Baixo número de requisições por atualização.

## 2. Restrições confirmadas na documentação

### Fetch em extensões

O Chrome documenta que chamadas `fetch()`/XHR de uma extensão para domínios externos exigem host permissions. A documentação do MDN também distingue o contexto privilegiado da extensão do content script: permissões de host não transformam o content script em contexto de rede privilegiado.

Consequência arquitetural: requisições ao repositório devem ocorrer no service worker/background ou em página da extensão. O content script deve cuidar apenas da interação com o DOM da plataforma.

Fontes:
- https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure
- https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions
- https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json/host_permissions

### GitHub REST API

A documentação informa limite primário geral de 60 requisições por hora para chamadas REST não autenticadas, por IP de origem. Limites secundários também podem resultar em 403/429 e exigem espera/backoff. A documentação de requisições condicionais descreve a isenção do limite primário para respostas 304 quando a solicitação está devidamente autenticada; não presumir essa isenção para clientes anônimos.

Consequência: não baixar cada entrada por uma requisição REST independente em cada abertura. Não embutir PAT de usuário em extensão distribuída publicamente.

Fontes:
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api

### GitHub Pages

GitHub Pages permite publicar conteúdo estático a partir de uma branch/pasta ou workflow. O conteúdo publicado fica publicamente acessível; não é armazenamento privado. A configuração do Pages e seu workflow podem exigir uma ação administrativa no repositório.

Consequência: Pages é candidato a hospedar um bundle estático, mas não deve ser assumido como já habilitado.

Fonte:
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 3. Alternativas

| Opção | Vantagens | Custos/limites | Avaliação |
|---|---|---|---|
| Raw content fixado por commit | Simples, público, sem token; URL pode apontar para revisão imutável | Requer host permission; uma requisição por arquivo se não houver bundle; limites de CDN não foram medidos | Melhor primeiro spike |
| GitHub REST Contents API | API oficial e metadados estruturados | 60 req/h anônimas por IP; não embutir token; tratamento de 403/429 | Fallback ou ferramenta de manutenção, não caminho de polling por entrada |
| GitHub Pages com bundle | Distribuição estática e um download consolidado; separa conteúdo de API de gerenciamento | Requer ativação/configuração; site é público; publicação precisa de workflow e validação | Candidato forte quando o catálogo crescer |
| Bundle incluído na extensão | Sem fetch remoto no uso; atualização junto com release | Atualização do conhecimento depende de publicar nova extensão | Fallback offline e distribuição inicial possível |

## 4. Recomendação provisória

1. Primeiro spike: extensão faz fetch de um catálogo pequeno e um arquivo Markdown em URL raw fixada por commit, no service worker/background.
2. Declarar host permission estrita para o domínio usado e avaliar optional host permissions para solicitação no momento em que o usuário habilitar sincronização.
3. Guardar revisão, ETag quando disponível, hashes e data de atualização no cache.
4. Testar comportamento real de cache e limites; não inferir política de rate limit do raw CDN sem medição/documentação.
5. Se o número de entradas causar múltiplas requisições, gerar um bundle estático consolidado e comparar GitHub Pages com raw content.
6. Não solicitar token GitHub nem publicar segredo na extensão.

## 5. Experimentos pendentes

- [ ] Fetch cross-origin em Firefox e Chromium a partir do service worker/background.
- [ ] Confirmar permissões mínimas e UX de optional host permissions.
- [ ] Medir latência e tamanho para catálogo + 10 entradas.
- [ ] Testar cache offline e atualização para novo commit.
- [ ] Testar hash divergente e resposta 403/429.
- [ ] Comparar 10 requests raw com um bundle único.
- [ ] Verificar se Pages pode ser habilitado sem mudar a política de privacidade/publicação.

## 6. Limitações

Esta pesquisa é baseada em documentação oficial, não em experimento de extensão. Não valida CORS, disponibilidade do CDN, limites do raw host, comportamento de cache entre navegadores nem desempenho em rede real. Essas afirmações dependem do spike.
