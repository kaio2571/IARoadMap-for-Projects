---
name: image-generation-workflows
description: "Planeja geração, edição e regeneração com controle de composição e consistência. Ative para diffusion, inpainting, outpainting, máscaras e preservação de cenas."
---

# Fluxos de geração e edição de imagens

## When to use
Planeja geração, edição e regeneração com controle de composição e consistência. Ative para diffusion, inpainting, outpainting, máscaras e preservação de cenas.

## Inputs to establish
- Brief visual, uso final, proporção e restrições.
- Modelo, checkpoint, sampler, seed e parâmetros disponíveis.
- Imagem de referência, máscara e regiões invariáveis.

## Workflow
1. Converta o pedido em elementos preservados, modificáveis e proibidos de alterar.
2. Escolha geração, edição localizada, inpainting ou outpainting conforme a mudança.
3. Registre seed, modelo, prompts, máscara e parâmetros observáveis.
4. Compare composição, identidade de objetos, luz, perspectiva e detalhes preservados.
5. Itere em regiões delimitadas; mantenha versões e anote diferenças intencionais.

## Deliverables
Receita reproduzível, parâmetros, imagem final e avaliação de fidelidade.

## Quality checks
- Atributos invariáveis foram verificados visualmente.
- Máscara limita alterações quando suportado.
- Limites de preservação do modelo são declarados.

## Boundaries
Não prometer reprodução pixel-perfect nem apresentar imagem sintética como registro fotográfico autêntico.

A skill provides procedural guidance only. It does not modify model weights, create an autonomous agent, grant tool permissions, approve actions, or override platform/project/user/runtime policy.
