# EVA Foton Chat

**Versão:** 2.0.3. Core 2.0.3 preservado em uma distribuição separada.

**Status:** pré-release para testes (`chat-v2.0.3-rc.2`). A promoção para 2.0.4 depende de testes reais e aprovações explícitas. [Instruções de instalação](https://github.com/alexandredovale/eva-foton/blob/chat-v2.0.3-rc.2/chat/INSTALLATION.pt-BR.md).

Depois de instalar pelo mecanismo de skills/plugins disponível na plataforma, anexe as fotos originais à conversa e escreva:

```text
Use EVA Foton Chat nas fotos anexadas.
```

A skill organiza os anexos, as evidências e o histórico internamente. Você não precisa criar pastas, executar comandos, fornecer uma chave de API ou instalar Codex/Antigravity no computador. As imagens aprovadas são entregues no chat, com um arquivo de auditoria/retomada para download quando o ambiente permitir.

A edição Chat utiliza o gerador nativo disponível na conversa e não oferece cadastro ou armazenamento de chaves nem execução por API externa. A versão local EVA Foton 2.0.3 mantém a instalação opcional da chave por `INSTALL.cmd`, sem alterações. Os guias exclusivos da edição local, o instalador e os manuais de configuração de API não são distribuídos no pacote Chat. Os validadores compartilhados do core continuam sendo usados pelo transporte nativo, com contratos internos adaptados a anexos e entrega na conversa.

Exemplos de uso avançado:

```text
Use EVA Foton Chat nestas fotos e crie dois cenários UGC automáticos, sem pessoas.
Use EVA Foton Chat nas fotos e siga o arquivo JSON de cenário anexado.
Use EVA Foton Chat nestas fotos em estúdio, na proporção 1:1.
```

O padrão continua sendo estúdio neutro, uma saída planejada por original, inicialmente 4K e 3:2. Solicitações explícitas e configurações identificáveis do gerador são resolvidas antes do início. A skill não reduz a resolução automaticamente para contornar limites.

Foram mantidos os contratos e controles da 2.0.3: descrições individuais, verdade global, revisão de evidências, preservação exata de inscrições/logos, isolamento de marcas e geometria, prompts em seis blocos, duas auditorias visuais, v00-v03, hashes, travas, congelamento de parâmetros, proteção contra repetição de chamadas incertas e retomada por checkpoint.

É necessário que o chat disponibilize gerador nativo, visão, acesso aos bytes completos dos anexos/resultados, Python 3.11+, Pillow e arquivos internos. O pacote não instala dependências automaticamente nem concede ferramentas ausentes. Quando algum requisito faltar, a skill informa o bloqueio e não simula aprovação. A instalação e geração reais no Gemini/Codex online ainda precisam ser homologadas na conta de destino.

**Gemini:** importe o ZIP da skill, que contém `SKILL.md` na raiz, quando essa opção estiver disponível. Scripts da skill não podem realizar chamadas externas nessa modalidade; o fluxo padrão usa o gerador nativo do chat.

Na rc.2, o ZIP Gemini leva os textos de citação, licença e aviso autoral em arquivos `.txt` aceitos pelo upload, com links correspondentes ajustados. Os textos, scripts operacionais, evidências e imagens são preservados. O repositório e o pacote OpenAI mantêm os nomes canônicos. A correção ainda precisa ser testada em um novo upload na sua conta.

**OpenAI:** a distribuição para interfaces web compatíveis utiliza o pacote de plugin disponibilizado junto ao ZIP da skill e o fluxo de instalação suportado pela plataforma. O arquivo não publica automaticamente um plugin no catálogo.

Se a sessão perder os arquivos internos, anexe o último checkpoint e peça para continuar. O agente deve verificar integridade e operações pendentes antes de retomar. Sem histórico ou desfecho confirmado de uma chamada, a execução permanece bloqueada.

[Compatibilidade por plataforma](references/host-compatibility.md). [Fluxo interno](references/chat-workflow.md). [Controles internos do core adaptados ao Chat](CORE.md).
