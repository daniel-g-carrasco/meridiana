<a id="manuale-di-meridiana"></a>
# Manual do Meridiana

**Comece pelos documentos enviados pelo cliente.** Com uma planta cotada e um corte já pode iniciar a modelação. Se tiver uma fatura e a potência pretendida, estime o consumo e mantenha provisória a disposição dos módulos. Para um IFC, verifique primeiro o sistema de referência. Ao retomar um projeto, identifique os cálculos já efetuados antes de alterar parâmetros.

Pratique na [oficina de projeto](laboratorio.md). Procure uma ação específica no [índice de comandos](comandi.md). Para interpretar um aviso no desenho, consulte as [verificações](verifiche.md). Antes de delegar uma tarefa, leia a secção [servidor MCP](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Um primeiro trabalho, de pesquisa para pesquisa

**Comece um registro de trabalho.** Para cada entrada nota fonte, data, unidade e confiança. Distinguir a duração da faixa da projeção horizontal, a altura acima de um teto da elevação acima do solo e a potência de nome da energia por um intervalo. Solicitar níveis faltantes do supervisor. Se o trabalho tem que continuar, registar qual variante ou revisão contém a suposição.

**Escolha o arquivo > Novo.** Nomear o projeto, localizar o site, verificar o perfil regulamentar e decidir quais serviços podem receber informações. Ligue o trabalho local, se for apropriado. Salve o primeiro `.mer` Antes de desenhar. Para um documento de entrada, confira o nome, local, variante e fonte do tempo. Use Save para trabalhar em uma cópia.

**Faça as opiniões.** Em Modelação, mantenha o plano e 3D lado a lado. Escolha um edifício na árvore, veja sua linha de saída destacada e leia Propriedades. Esconde temporariamente um painel se o espaço for estreito. Isole uma área com a caixa de seção para ler uma diferença de altura. Se um item desaparecer, reinstale a caixa e ajuste o desenho antes de recriá-lo.

**Mover entre fases.** Use as tabas ou a roda sobre elas. Em fábrica, comparar módulos colocados, módulos conectados e entradas. Em Produção, verifique o ano do tempo e as causas da perda. Verifique a fonte de carga. Em Balance e Economics, comparar as trocas, armazenamento e suposições financeiras. No Relatório, revise as alertas e abra o PDF exportado. Um resultado visível pode pertencer a um curso anterior. Aguarde até a atualização terminar.

<a id="copie"></a>
### Variante, cópia e revisão

**Uma variante** Compare alternativas no mesmo site. Na configuração atual, escolha Nova variante desta, nomea-a após a mudança e varia uma família de entrada ao mesmo tempo. A layout, os produtos, os circuitos e as economias podem diferir. Construções, exclusões, consumo e configurações de relatório são compartilhadas. Mudar o obstáculo que derrama dois campos muda a base de ambas as alternativas.

**Uma revisão** registar uma nova base comum ou congelar um problema. Use Save como uma nova revisão e verifique o título. Mantenha dois arquivos para testar diferentes perfis de carga. Recordar datas de entrada e versão do programa na comparação. Quando você recupera uma sessão fechada sem a poupança esperada, verifique qual versão está aberta antes de aceitar a recuperação. Salve a cópia recuperada separadamente e compare as últimas alterações.

<a id="disposizione"></a>
### Layout e teclado

O painel de projeto ajuda a identificar e selecionar objetos. As propriedades alteram o objeto ativo. O fechamento da árvore persiste através de mudanças de fase dentro da janela. Quando reabre, o Projeto e as Propriedades retornam em seus respectivos lados ou juntos à direita numa janela estreita. A largura da coluna e as opções de verificação manual por fase podem ser restauradas do perfil local. Os filtros de verificação e a linha atual pertencem à janela. Não confie em duas janelas que sincronizam as preferências em tempo real.

Para o trabalho repetível, digite o nome de comando e o curto. Em um campo de texto, o Undo pode afetar o projeto que está sendo editado. Confirmar ou deixar o campo antes de desligar a geometria. Se um corte for inativo, leia a combinação salgada e verifique primeiro foco, fase e seleção.

<a id="i-capitoli"></a>
## Os capítulos

1. [Modelação](1-modello.md): o site, edifícios, sub-campos, exclusões, layout de módulos.
2. [Instalação](2-impianto.md)Inversor e cordas.
3. [Produção](3-producibilita.md)A hora do ano, os resultados, as perdas.
4. [Consumo](4-consumi.md)onde o consumo vem e sua forma.
5. [Balanço e economia](5-bilancio.md)Consumo, contabilidade e fluxos de dinheiro.
6. [Relatório](6-relazione.md)e os livrados.
7. [Verificações](verifiche.md)Níveis, fontes e fixos.
8. [Workshop de Design](laboratorio.md) com onze ficheiros de exercícios.
9. [Comando de referência](comandi.md) com cortes de defecto.
10. [Manual de operação para agentes](agente.md) para clientes de Meridio e MCP.

<a id="come-chiedere-aiuto"></a>
## Como pedir ajuda

- **Auxílio contextual.** Clique na marcação da pergunta ao lado de um grupo de propriedades ou um resultado. A caixa de ajuda explica o item e mostra a fonte quando disponível. Se o Meridio estiver ativado, **Perguntar ao Meridio** A conversa se abre com um projeto de pergunta. Você pode editar antes de enviar.
- Para mais detalhes, escolha um capítulo do conteúdo deste manual. Para fazer um cálculo, abra **Como é calculado** na página dos resultados. A caixa de ajuda não tem ligações diretas para qualquer destino.
- **F1** Explica o campo com foco de teclado, em toda a janela.
- **Shift+F1** (O que é isso?) transforma o indicador em uma marca de pergunta: o próximo clique explica o que toca.
- **Ctrl+?** Abra a lista de cortes de teclado.

Os três comandos também estão no menu de Ajuda. Uma chave F nunca é a única rota (na laptop, as chaves F são muitas vezes chaves de mídia).

**Ver > Ecrã completa** (F11) enche a tela sem o quadro da janela e barra de tarefas. F11 novamente restaura a janela como era, maximizada ou em sua posição. Esc não deixa a tela completa, porque as ferramentas o usam. A janela nunca começa em tela completa.

<a id="menu-del-testo"></a>
## Menus de texto

Em um campo, abra o menu com o botão direito do mouse, a chave do menu ou Shift+F10.
Uma longa imprensa está disponível quando a plataforma reconhece. O menu oferece um pouco,
Redio, Cut, Copie, Paste, Delete e Selecione todos; comandos não disponíveis estão desativados.
O Remove aplica-se à seleção. Ao redigir, os curtos agem no texto;
A abertura do menu mantém o projeto. As senhas não podem ser copiadas.

No texto de leitura, você pode selecionar um extraído. Copia utiliza a seleção ou o conjunto
texto quando não há seleção. Com uma seleção parcial, Copie todas ou Copie a mensagem
Também está disponível. Os valores cortados são copiados em pleno. Em Meridio Bubbles Copia
produzir texto leível; Copia como Markdown aparece apenas quando a mensagem tem um
formatação e cópia da mensagem inteira já mostrada. O texto está fixado
Quando o menu se abre, mesmo enquanto uma resposta ainda está chegando.

Para números, o Passo e o Ctrl+V aceitam um comma decimal ou ponto e a unidade do campo.
O sufiço. Conversões de unidades, como centímetros a metros, e expressões são
disponíveis em campos de quantidade que já os suportam. Um valor tão ambíguo
Como 1.500, uma unidade incompatível, várias linhas ou um número fora de linha é rejeitada.
sem mudar o campo. Uma pasta válida pode ser desmontada com um Undo.

Tabelas copiar uma célula com a sua unidade ou as linhas selecionadas como TSV, na ordem exibida.
Os gráficos copiam o ponto ativo com a sua série e unidades; fórmulas oferecem fórmula de cópia
e o LaTeX. Os cheques retêm a pergunta de Meridio; copiar uma linha inclui seus detalhes e fonte,
Sem duplicidades.

<a id="impostazioni"></a>
## Definições

Abrir **Arquivo > Settings** com `Ctrl+,`. Edit um valor em uma só vez. Preferências são aplicadas imediatamente. Use a última mudança para voltar. Os defeitos de restauração afetam a seção atual e requerem confirmação. As configurações de perfil locais podem diferir em outro computador.

<a id="scrivania"></a>
### Aparição, navegação e teclado

em **Aparência** Escolha tema, acento, fundo, letra, tamanho de texto e densidade de lista. Aumente o tamanho do tipo ao ver uma tabela com unidades longas, e depois verifique a leitura. Ajuste a icona de coloração, cor e segunda cor. Em um laptop, considere a posição da barra de ferramentas de fase, a barra de menu e a sala para Ajuda. Reduzir as transições de movimento ou fase conforme necessário. Distinguir a exposição de fios de atribuições elétricas.

em **Navegação** Experimente o estilo do mouse, órbita e centro de órbita em um canto. Com o pivot mostrado no hover, zoom e verifique a referência fica abaixo do indicador. O mapa de terra usa o serviço de mapa. em **Teclado** Encontre uma ação por nome, atribua sua abreviatura, resolve conflitos e teste-a depois de sair do campo de busca.

<a id="consensi"></a>
### Privacidade, permissões e fontes externas

**Decida antes da abertura.** Para trabalho local, consulte o site global de pesquisa, tempo, teclas e atualizações de interrupções em Privacidade. Use um projeto reservado. Desabilite as conexões externas e trabalhe com entradas locais verificadas. Reserva é uma política de acesso de aplicação. Para proteger cópias exportadas e folhas compartilhadas, você também precisa controlar destinos e permissões.

**Endereço .** A busca envia o texto inserido para Nominatim. Em um projeto reservado, entram as coordenadas localmente. Verifique a previsão do site antes de começar. O nome dado a um projeto não determina a sua posição.

**Mapa do país.** Os pedidos de serviço de mapa revelam a área na tela. Se os mapas são globalmente deficientes, uma subvenção de projeto só é insuficiente. Um projeto reservado também precisa de sua própria permissão. Uma tela cachada pode permanecer visível após a revogação. Em Mapas, selecione a fonte inicial, veja as fontes do mapa e ajuste o véu do mapa para contraste de linha. Evite compartilhar URLs personalizados que contenham credenciais.

**O tempo .** O PVGIS recebe coordenadas. Para permitir apenas este serviço em um projeto reservado, manter mapas fora e permitir tanto o acesso do tempo e a concessão do projeto. O OneBuilding Fallback também tem sua própria permissão. A seleção de estações acontece localmente e o provedor vê a solicitação de arquivo. Verifique a origem do resultado. Com um EPW existente, comparar o período e a distância antes de substituí-lo.

**Assistentes .** Distinguir o modelo local, o perfil em nuvem e o cliente MCP. A permissão de mapa não permite nenhum deles. Verifique leituras, anexos e receptor mesmo quando um cliente está executando no mesmo PC. Um cliente pode enviar conteúdo para um fornecedor remoto. A revogação do consentimento limita a futura comunicação sem retração dos dados já enviados.

<a id="operativo"></a>
### Conversação, relatório e desempenho

em **Assistente** Decida se preparar Meridio para a startup e dar o toque à conversa com os painéis. Para uma bolha de flutuante ajustar largura e altura antes de revisar duas vistas. Verifique o modelo local e o tipo de servidor, os perfis na nuvem e os consentimento. Se as respostas faladas forem ativadas, escolha o motor de voz, o altador, o pico e a velocidade. Para o local Kokoro, consulte o modelo e o intérprete Python. Testes com uma frase sem dados de projeto.

em **Relatório** Configura o perfil do designer para ser usado para projetos sem sua própria seleção. Verifique a direção do projeto aberto. Detalhes do designer, perfil regulatório e seleção de capítulos são três configurações separadas.

em **Desempenho** Comece com a gestão automática da memória. Para um campus grande, tente economizar memória e verificar a qualidade 3D em separado. Para os cálculos de ano de fundo, definir o tempo idle antes do início e o número de processos. Em um laptop, verifique a espera na bateria também. Para medir o efeito, repita a mesma ação sem mudar geometria ou tempo entre tentativas.

<a id="clienti-e-commesse"></a>
## Clientes e trabalhos

**Arquivo > Clientes e empregos** Mostra três colunas: clientes, empregos e detalhes com projetos e folhas ligados. **Novo cliente** e **Nova tarefa** Adicione-os sem janelas separadas. O código de trabalho tem cinco dígitos e permanece texto, preservando os principais zero. O registro é uma base de dados SQLite no PC, com transações e `.bak` Copia atualizada após cada escrita. Se a base de dados não for aberta, a Meridiana avisa sem exagerá-la e usa um registo temporário, para que os projetos permaneçam usáveis.

em **Arquivo > Novo**Em termos de dados opcionais, escolha um cliente e emprego. O nome do cliente entra no relatório. Um emprego reservado parou a pesquisa online e se apaga assim que você o selecionar. Para economizar, a Meridiana liga o arquivo ao trabalho e escreve os IDs de série no projeto, do formato 18. A R02 e a R01 reabertura mantêm o mesmo link.

**Arquivo > Abre** Abrir um projeto Meridiana (.mer) ou um projeto PVsyst (.PRJ, também com Ctrl+I). O projeto PVsyst e suas variantes se tornam um novo projeto; Meridiana diz primeiro o que aproxima ou não poderia encontrar. Outros arquivos são importados onde necessário: o modelo IFC em Modelação (Construção de botão de descida, De IFC), módulos PVsyst (.PAN) e inversor (.OND) dos seus catálogos em Plant (Importação de PVsyst...), o ano típico PVGIS e horizonte em Produção, a curva de carga em Consumo, uma imagem sob a desenha do menu de fundo na barra de plano.

<a id="registro"></a>
### Registros e folhetos compartilhados

Na página do registo, **Ligar pasta…** Adiciona uma pasta existente ao trabalho sem mover arquivos. Cada pasta tem sua caixa de verificação. Só quando ativado, a Meridiana escreve e atualiza `.meridiana-commessa.json`. Desativando-o, remove o manifesto e sua cópia. Um trabalho reservado nunca tem um manifesto. Se uma pasta for inacessível, o erro é exibido e a operação é retirada na próxima escrita sem parar outras pasta.

**Exportar registo…** Cria um JSON de clientes, empregos, projetos e folhetos. Se ele contém empregos reservados, a Meridiana avisa que o arquivo não é criptografado antes de escrever. Os consentivos de folha não viajam no arquivo: eles permanecem locais e um folha importado sempre começa sem um manifesto. Mudar o caminho ou o emprego requer novo consentimento. **Importar registo…** Primeiro, mostra novos, atualizados, inalterados e registros conflitantes. **Aplicar importação** Mergulha por ID e mantém registros ausentes do arquivo. Códigos, caminhos ou campos invalidos bloqueam tudo, sem duplicados silenciosos ou escritos parciais.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, canópias e modelo BIM

O que **Modelação** A fase é apenas para o modelo: Edit, Draw (construção, de um modelo, canopy, pitch, ridge, exclusão) e Precisão. Os módulos estão incluídos na **Instalação** fase, no módulo de ordem, inversor, armazenamento. O grupo de módulos tem um botão, **Colocar** (S), que atraem o sub-campo com seus módulos. O menu também tem **Fila de módulos** e a L, **Superfície com implantação automática** (uma área cheia de layout automático com margens, regras de brigada de fogo e força de destino, a mesma entrada que clicando direito um telhado), **Preencher** e **Esvaziar** (para o sub-campo selecionado, como no seu menu).

Para pares Oriental-Oeste, escolha os pares Oriental-Oeste montando na Propriedades do sub-campo, e, em seguida, **Preencher** ou **Fila de módulos**. A proposta elétrica separa as duas orientações.

**Cobertura** A estrutura é tirada: espaços por linha, uma ou duas linhas, largura e profundidade do espaço, altura clara, faixa, rotação e colunas (cantileverados em uma linha ou em duas linhas). As colunas e as folhas aparecem na visualização 3D, sombras, relatório e IFC. Em seguida, coloque os módulos em Plantas clicando direito no canop (no plano ou na vista 3D): **Módulos sobre uma marquesina…**. Não são incluídos os controlos estruturais.

O que **Plano de suporte auxiliar** Também pode ser ativado em um sub-campo existente: a elevação central, a inclinação e o azimuth são independentes dos lados do modelo recebido. Quando desabilitado, eles permanecem armazenados e a referência original de edifício/pitch é aplicada novamente. Movendo e rotando o sub-campo também move o avião. Durante a importação do IFC, superfícies que não podem ser representadas exatamente pela fronteira do pico geram áreas auxiliares explícitas no resumo, inicialmente sem módulos.

O IFC4 exportado mantém os identificadores de módulos, tipos e propriedades de catálogo/layout/planta. Os aviões auxiliares são referências virtuais, separadas dos elementos construídos. As propriedades do IFC não se calcularão automaticamente para famílias paramétricas nativas da Revit. O que `.mer` O projeto integra dados e recursos; o esquema 20 conserva identidades BIM, aeronaves de suporte e grupos físicos de módulos em optimizadores.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Limitações de medição e cálculo

**Tamanho** Busca de inversores e cordas em uma tarefa cancelável. Se você mudar o projeto no meio, a proposta anterior não é aplicada. O critério prefere menos inversores, depois menos modelos, depois a relação DC/AC mais próxima. A pesquisa verifica a atribuição global dentro dos limites fornecidos e catálogo, com um orçamento declarado. Se não terminar, não aplica uma escolha como ideal nem declara uma solução impossível. **Propor** e **Completar** Também executa tarefas canceláveis e mantém conexões até que a nova pesquisa termine e seja verificada. Se as entradas forem insuficientes, eles podem conectar alguns módulos e relatar quantos permanecem desconectados; **Tamanho** Em vez disso, requer uma solução para todos os módulos. O número de MPPT, os pares físicos de conectores e os limites correntes compartilhados são informações distintivas. As entradas no mesmo MPPT compartilham a tensão operacional. Limites condicionais sobre o número de string são aplicados quando presentes na folha de dados do modelo.

Um módulo não conectado não contribui para a produção. A sombra afeta a corrente comum da corrente: não desligue todos os módulos após a sombra. O cálculo combina curvas de corrente-voltagem amostadas de grupos de células, bypasses, cordas e MPPTs. Quando o gráfico interno do fabricante está faltando, as posições das células e as conexões são assunções declaradas. Os pontos quentes, a avalanche reversa e o firmware proprietário não são simulados; comparações numéricas não substituem as medições experimentais.

Dois módulos em um optimizador compartilham seu MPPT. No menu de linha, **Módulos em cada optimizador** Distinguem pares e módulos. Os grupos são preservados após removações e reversão de cordas. Os modelos da SolarEdge suportados aplicam limites de entrada e saída horários documentados. Dados falhados e arquiteturas não suportadas são relatados. Cada inversor tem sua própria conversão e limitação: a capacidade de reserva em outra unidade não compensa o seu clipe. O relatório e o CSV dão resultados por inversor; as suposições permanecem em **Como é calculado > O que o modelo não inclui**.

<a id="prodotti"></a>
### Catálogo de dados e armazenamento

As janelas de catálogo permitem que você adicione produtos pessoais, copie um para corrigir e compare duas a quatro linhas. Cada registro pessoal requer dados essenciais e uma fonte. A revisão humana não herda uma prova anterior de que os valores foram verificados. Os campos técnicos adicionais estão atualmente editáveis em JSON com unidades explícitas. Não se pode selecionar um registro inconsistente.

Configure o armazenamento na planta, além dos inversores. A ligação de AC requer seu próprio converter; a ligação de DC requer um inversor híbrido, uma paragem documentada e tensão, corrente, energia e limites de quantidade. A marca não mostra compatibilidade. As quantidades paralelas exigem um limite declarado. Aplique registros de uma mudança inadequada. Os resultados permanecem no equilíbrio energético e econômico. O modelo atual usa um equivalente de AC-bus e uma eficiência geral introduzida pelo designer: não recupera a energia PV perdida para clipar no lado DC.

<a id="esportazione-della-variante-fv"></a>
## Exportação da variante PV

**Ficheiro > Exportação da variante PV (JSON) ...** Salva uma cópia independente da variante ativa em núcleo aberto PV 0.1.0. Para exportar outra variante, selecione e execute novamente o comando, selecionando um novo arquivo. O JSON contém os módulos colocados, grupos de layout, inversores configurados e conexões representáveis, na ordem de trilha da Meridiana. Esta ordem não certifica a polaridade terminal.

A extensão de documento lista cobertura e omissões, incluindo outros dados variantes, estruturas, optimizadores, resultados e anexos. As racas fixas são representadas pelas suas linhas de módulo. Em outros sub-campos, cada tabela de câmbio corresponde a uma linha e sua face. O que `.mer` O projeto conserva os dados de trabalho.

As exportações posteriores utilizam o `pv-export-identities` Registros no perfil da Meridiana. Mantenha o registo para continuar exportando com os mesmos IDs. Os módulos automaticamente colocados são identificados por suas slots de rede. Os inversores idênticos e não-vertidos só podem ser distinguidos como unidades numeradas. Identidades que o formato nativo não pode distinguir, como uma substituição com a mesma chave entre as exportações, devem ser verificadas contra o projeto fonte.

Com a variante fonte aberta em um salvo `.mer` Projeto, Utilização **Ficheiro > Importação de conexões PV (JSON) ...** comparar uma proposta com a revisão exportada do mesmo perfil. A previsão mostra cobertura, mudanças em destinos MPPT e ordem de série para as cadeias existentes, e conflitos. Cada linha mantém seus módulos. Quando a proposta não tem conflitos, **Guardar a cópia do projeto…** Aplique as alterações em conjunto em um novo arquivo.

Re-exportando a cópia preserva extensões opcionais compatíveis e leva os resultados recebidos como registros históricos com seus digestos de entrada. Uma dependência incompatível, uma extensão crítica desconhecida ou uma alteração de arquivo após a previsão bloquear o saldo.

<a id="profili-della-relazione"></a>
## Relatório Profiles

Compreendente e compacto, escolha **Apresentação ao cliente**, **Revisão do projeto elétrico** ou **Energia e pressupostos**Depois, ajuste os capítulos. Os três novos perfis mantêm verificações. As tabelas repitam seu título em páginas e os links contêm fórmulas, entradas, unidades, fontes e resultados.

<a id="come-leggere-i-numeri"></a>
## Como ler os números

Cada número diz de onde vem, com um dos seis tipos de fonte: um valor que você introduziu; um padrão Meridiana, identificado como tal; dados (PVGIS, uma folha de dados, um catálogo); um padrão com edição, artigo e página; um modelo publicado (Perez 1990, o modelo térmico PVsyst); o resultado de um passo anterior. Como é calculado, em cada página de resultados, mostra passos com fórmulas. O relatório PDF inclui-os e lista valores ainda em seus padrões no final.

<a id="meridio-lassistente"></a>
## Meridio, o assistente

Para tentar Meridio, selecione um objeto e pergunte “Qual entrada neste check é ainda uma estimativa?” Abra a fonte citada e compará-la com o campo na janela. Para uma mudança proposta, peça o objeto, o valor atual e o novo valor. Verifique a diferença antes de aplicá-la.

- **Meridio** Na barra de status, o personagem é marcado. Esta opção é compartilhada com as configurações e lembrada no reiniciar.
- **Ctrl+L**, ou um clique no personagem, abre a conversa. Meridio lê o projeto (checs, resultados, regras, manual) e respostas com fontes. Se uma figura vem de um padrão ou estimado, diz assim. Ele não muda nada por si só: ele propõe, e você aplica a proposta com um clique e descartá-la com Ctrl+Z.
- **Onde se encontram os padrões e os limites**: apenas de fontes vinculadas ao programa, nomeadamente regras e cheques com suas fontes, as 80 atividades no Allegato I da DPR 151/2011, este manual e documentos que você adiciona. Ele responde a pergunta primeiro, depois diz sobre o que ele se baseia e quais dados de projeto ele lê. Se a resposta depende de dados faltantes, explica cada caso e solicita esses dados. Se nenhuma fonte tem a resposta, ela diz isso e nomea o documento que lhe forneceria. Não escreve uma figura da memória.
- **Escolher um modelo.** O Meridio usa o modelo local no seu PC por padrão. em **Settings > Assistente** Você pode configurar um perfil de nuvem para GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral ou DeepSeek. Verifique o modelo e o endereço da API, entre a sua chave e conceda consentimento ao provedor selecionado. Para um projeto reservado, o Meridio usa apenas o modelo local.

<a id="allegati"></a>
### Documentos e imagens em uma conversa

O Meridio aceita PDFs de texto e arquivos UTF-8 TXT/MD/CSV, também através da retirada e descida: no máximo quatro arquivos, 10 MB por arquivo, páginas 40 por PDF e 60,000 caracteres em geral. A extração é local; os scans precisam de OCR primeiro. O texto é enviado apenas com a mensagem. O uso em nuvem requer consentimento específico mesmo quando uma mensagem posterior transmite documentos já na conversa. Os projetos reservados permanecem locais. Quando uma conversa contém documentos, as ferramentas que atuam no projeto são desativadas: iniciar uma nova conversa para usá-las novamente. Um cartão proposto permanece um projeto para ser revisado.

Meridio também vê imagens (PNG, JPEG, WebP, GIF): use Attach..., traga-as para o chat ou paste com Ctrl+V no campo. O botão de imagem ao lado do Attach... mostra a vista da fase como você vê, sem a burbuja e janelas. Antes de enviar, a imagem é reduzida no PC (a parte mais longa 1568 px, nenhum metadados, em máximo 5 MB). A nuvem pede consentimento a cada vez: uma captura de tela pode mostrar endereços e nomes que aliases não cobrem. O uso local precisa de modelos com visão (Gemma 4, Qwen VL, LLaVA); se o modelo não pode ver, Meridio diz assim.

<a id="progetti-e-attività-locali"></a>
### Projetos e tarefas locais

- Meridio busca `.mer` arquivos em folhas vinculadas a empregos. O índice permanece no PC e atualizações no fundo. Pesquisa por texto, trabalho, cliente, tipo, potência, data ou distância. "O último lançamento semelhante" mostra apenas uma revisão válida por série e explica o tipo, potência, montante, inclinação, distância e revisão. Ele ajuda você a pesquisar; não é uma avaliação técnica.
- Antes de abrir, Meridio mostra um cartão com o caminho e revisão. Só **Abrir** ganhos, com o tempo habitual para salvar ou descartar trabalho não salvo. **Cancelar** Nesse momento, o projeto e o cartão são mantidos.
- **Lista de tarefas** Leia texto, data e estado do registo local. A criação e a conclusão sempre passam por um cartão de confirmação. O Meridio não realiza tarefas por si mesmo.
- O índice permanece no seu PC. Para pesquisas usando um modelo de nuvem, Meridio exclui projetos reservados dos resultados e substitui nomes, caminhos e códigos de trabalho reconhecidos por aliases. Perguntas sobre projetos reservados permanecem no seu PC. Quando você mudar de um modelo local para a nuvem ou mudar provedores de nuvem ou endereços API, sua primeira mensagem começa uma nova conversa sem enviar o histórico anterior.

<a id="un-modello-locale-in-pochi-passi"></a>
### Um modelo local em poucos passos

Ficheiro > Settings > Assistente > **Modelos locais neste computador** Encontre automaticamente programas de serviço de modelo (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, qualquer servidor compatível com OpenAI). Ele diz que estão em andamento e que são apenas instalados, lista modelos e recomenda um modelo leve que pode usar ferramentas: entre os modelos adequados ele prefere um que se encaixa na memória gráfica ou deixa mais RAM livre.
- **Utilizar** colocando o servidor, modelo e tipo de servidor nos campos. A escolha é aplicada e é salvo imediatamente.
- **Testar** Pergunta uma pergunta curta: ele deve devolver uma chamada de ferramentas, como aqueles que Meridio usa. A primeira vez que o modelo carrega do disco; isso pode levar um minuto.
- **Se nada for instalado**, a página dá passos com comandos para copiar: instalar Ovian (de ollama.com/download, ou `winget install Ollama.Ollama`e baixar o modelo adequado ao PC, por exemplo `ollama pull qwen3.5:9b` Em um PC com 32 GB de RAM e uma placa gráfica de 8 GB. Ollama não precisa de outra configuração: Meridiana exige o contexto e disabilita a raciocínio.
- Se você preferir llama.cpp: `winget install llama.cpp`Então, `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (Port 9931 é o padrão de Meridio).
- Se o modelo local não responde enquanto você faz uma pergunta, Meridio encontra outro modelo no PC e oferece-o com um clique.

- A recomendação de defecto é **Título: Qwen3.5-9B**, um download de cerca de 6.6 GB, estimado para se adequar a um cartão gráfico 8 GB; com pouca memória sugere o 4B. Uma escolha explicita salvida é preservada. Os modelos mais grandes ainda estão disponíveis para selecionar.
- Abrir o Meridio ou focar o campo de pergunta prepara o modelo local no fundo se não estiver já carregado. **a preparar o modelo…** aparece no campo: você pode digitar e enviar; a pergunta espera para a preparação. Se a memória livre for insuficiente ou não pode ser lida, a preparação é abandonada e o campo explica por que; você ainda pode enviar uma pergunta.
- **Preparar o Meridio ao iniciar o programa**Em Settings > Assistant, está desligado por padrão. Quando ativado, o trabalho começa três segundos após a janela se abrir, com baixa prioridade na faixa de trabalho, com o mesmo check de memória livre.
- Windows compartilha o modelo no mesmo servidor. Ollama mantém-o carregado por 30 minutos; fechar Meridiana não o descarrega porque outra janela pode ser usada.

<a id="installare-e-aggiornare"></a>
## Instalação e atualização

- **Windows**• O `meridiana-setup-vX.Y.Z-windows-x64.exe` instalador de releases no GitHub instala o programa apenas para você, sem direitos de administrador, e abre `.mer` Ficha com a Meridiana. O zip portátil é o mesmo programa em uma pasta. Settings permanece em `%APPDATA%\Meridiana`Recuperação de cópias e caches em `%LOCALAPPDATA%\Meridiana`Desinstalar não os toca.
- **Linux** · Para Flatpak, verifique a origem do repositório e a rama estável. Para uma nova instalação a partir do repositório partilhado, usa o remoto `neitela` com o descritor `https://flatpak.neitela.com/neitela.flatpakrepo`. Se o remoto `neistar` já estiver configurado, continua a usá-lo sem adicionar `neitela`. O identificador de ramo é `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Ele usa o modelo local para projetos reservados. Se você escolher um modelo de nuvem, fornecer a chave e consentimento da API, Meridio envia a conversa e os dados que lê para responder, como resumos, verificações e resultados, para o endereço API configurado para projetos não reservados. Ele substitui identificadores reconhecidos por aliases e pede antes de enviar texto de documento extraído e imagens anexadas, incluindo quando ele os resenda na mesma conversa. As imagens podem mostrar nomes ou endereços. Meridio envia este conteúdo sem carregar o arquivo do projeto.
- **Clientes do MCP.** O que [Leia apenas o servidor](#server-mcp-in-sola-lettura) Permite aos clientes lerem os projetos listados por manuseio, sujeito a permissões de acesso para projetos reservados. O resumo pode incluir o nome do projeto, o endereço do site e os nomes de edifícios. O cliente pode transferir dados para serviços externos, incluindo serviços em nuvem. As mudanças exigem um [Fonte de Meridiana](#sessione-aperta-di-meridiana) com a edição permitida para a sessão. Por padrão, a Meridiana solicita que confirme cada ação. Você pode conceder confiança para a sessão dentro dos limites descritos lá.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Atualizações, documentos e suporte

Em Settings > Privacy, você pode permitir verificações de atualizações e, no Windows instalado, instalar automaticamente as atualizações assinadas. Um projeto com alterações não salvas bloqueia a instalação; você pode cancelar o download ou retirar o consentimento. As versões portáteis e de origem são atualizadas manualmente. O Flatpak segue o repositorio configurado e o centro de software do sistema: um novo número de versão no GitHub não prova que existe um Flatpak instalável.

A partir de Ajuda ou Arquivo > Ajuda você pode iniciar a turnê guiada e preparar um relatório de problemas. Meridio também reconhece "Início da turnê guiada" e "Raporte um bug" sem se conectar a um modelo. A viagem pode ser interrompida, interrompida e reaberta; não muda o projeto. Para tentar sem o menu: `meridiana --tour 5` Apenas no quinto passo (o número ou o nome do passo) `meridiana --tour nuovo` Simulação de primeira startup. Eles usam configurações temporárias e não tocam as suas. O relatório do projeto mostra um projeto editável, com dados de sistema opcionais, contexto e linhas de diagnóstico selecionadas. As máscaras de visualização reconheceram caminhos e credenciais: sempre verificar. O projeto Open GitHub abre um formulário público sem enviar o relatório. Você pode copiar ou salvar o projeto em um novo arquivo.

<a id="server-mcp-in-sola-lettura"></a>
## Serviço MCP

Distinguir a leitura de um arquivo autorizado da conexão à janela aberta. Antes de escrever um breve operacional, leia o [Manual de Agente](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Leia um projeto salvo

De um checkout de fonte, instale as dependências opcionais com `python -m pip install ".[mcp]"`. Configure o cliente para começar `python -B -m meridiana.app.mcp` como um processo estdio separado. Passar os caminhos absolutos para `--profile` e `--allowlist`. Use um perfil existente fora dos diretórios de projetos autorizados. O servidor lê as preferências de `quick-profile/config/config.json` Neste perfil.

Prepare uma lista JSON privada que possa ser lida por seus administradores de conta e sistema. Lista de arquivos individuais para autorizar. Cada manuseio com `python -c "import secrets; print(secrets.token_hex(16))"` e substituir o valor no exemplo do Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux restringe permissões com `chmod 600`. No Windows, remova a herança ACL da lista sozinho, concede acesso à sua conta e mantém-a como proprietário. O servidor rejeita listas compartilhadas e listas com permissões inadequadas.

Dê ao cliente a mão. `get_active_project` Abrir a imagem no disco e devolver sua revisão, `headless_read_only` A disponibilidade, a disponibilidade e `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` e `read_pedigree` requerem a gestão e revisão. `search_manual` Leia o manual público usando o perfil especificado na solicitação, `it` Para a Itália, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` Para o padrão ou `pl` para a Polônia. O perfil determina quais seções você pode encontrar, independentemente da linguagem manual. `read_more` Utilize o ID de resposta, número de página e contexto original. As páginas permanecem dentro de 16 KiB, expiram após cinco minutos e podem ser lidas pelo processo de emissão.

Resultados anuais perdidos e retorno de índice de cálculo `not_computed`. Os cheques de volta não foram `pending`. A seleção está vazia com razão `headless_no_selection`. Os números disponíveis mantêm suas unidades e os seus ratio.

em **Configurações > Privacidade > MCP acesso a projetos reservados**, **Pedir** É o default. O cliente deve apoiar a confirmação. O consentimento aplica-se ao processo, manuseio e revisão. Se o cliente não tiver suporte, o servidor retorna `consent_required`. **Bloquear sempre** Não há leitura reservada. **Permitir sempre** Acesso aos projetos reservados na lista. O aviso explica que o cliente pode transferir dados para serviços externos ou para a nuvem.

O servidor registra cada projeto lido em `mcp-audit.log` antes de retornar dados. Os registros de auditoria não revelam IDs, ferramentas, protocolos e resultados. Se o logging falhar, o servidor nega a leitura. Mudar o arquivo, lista ou política revoga subvenções e páginas. A `stale_context` A resposta requer reabertura. Encerrar o cliente ou stdin termina o processo.

<a id="sessione-aperta-di-meridiana"></a>
### A janela aberta da Meridiana

Abra o projeto em Meridiana e escolha **Ajuda > Conecte um assistente ...**. Escolha o que o assistente pode fazer: **Só leitura**ou **Leitura, navegação e alterações**. Meridiana copia uma linha com o código de sessão para o clipboard. A primeira vez que usamos **Copiar para o Claude Code** ou **Copiar para o Codex**, coloque a linha em um terminal e reiniciar o cliente. Em conexões posteriores **Copiar o código** E um reinicial do servidor no cliente é suficiente. O código serve um cliente e parou de funcionar quando a janela se desligar. A Meridiana nunca escreve nos arquivos do cliente.

De um checkout de fonte, instale as dependências opcionais com `python -m pip install ".[mcp]"`. O cliente inicia o lanceiro Meridiana mantém em sua pasta de dados: ele funciona `python -m meridiana --mcp --window clipboard` com a mesma instalação que a janela. Com o **Flatpão** O lançador corre `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` O canal está em `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

O cliente lê o projeto aberto, incluindo alterações não salvas. Por padrão, antes de aplicar uma proposta, desistir ou fazer um passo, a Meridiana mostra as operações e os valores antes e depois na sua janela. Escolher **Sim** para continuar. **Não** É selecionado por default. Pressione Enter ou Esc ou deixe passar 60 segundos sem responder também conta como Não.

Para autorizar a edição subsequente, tick **Permitir nesta sessão** na janela da Meridiana antes de escolher **Sim**. O próprio formulário do cliente aceita apenas sim ou não. Um padlock aberto aparece na barra de status enquanto a confiança é ativa. Clique em isso para revogar a confiança. A Meridiana ainda pede confirmação para undo ou redo um passo manual. Também pede novamente após 30 pedidos automaticamente aprovados em 60 segundos ou 500 na sessão.

Para um projeto reservado, as escolhas em **Configuração > Privacidade** aplicado em . **Bloquear sempre** Evite uma conexão. com **Pedir**Leia o alerta antes de decidir. **Ajuda > Conecte um assistente ...** Também oferecemos **Retirar a confiança** e **Desligar**. A abertura de outro projeto desligará o assistente.

| Ferramentas | Operação de janela aberta |
| --- | --- |
| `open_document` | A análise, revisão e resumo do projeto aberto. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Leia o projeto, seleção, verificações, resultados e sua origem na memória. |
| `search_manual`, `read_more` | Procure o manual e receba as páginas de uma longa resposta. |
| `edit`, `fix` | Previsão de uma edição permitida (construções, sub-campos, exclusões, energia, consumo, economia) ou uma fixação direta de um cheque. |
| `propose_group` | Previsão de um grupo de `edit` e `fix`. |
| `apply_change` | Aplique a proposta como um passo após a confirmação ou sob a confiança concedida para a sessão. |
| `change_status` | Leia o resultado de uma proposta. |
| `undo`, `redo` | Não ou não, faça um passo de acordo com as regras de confirmação da sessão. |

Se o projeto muda entre a previsão e a confirmação, a resposta é: `stale_context`Leia novamente e prepare uma nova previsão. MCP alterações entrar na história da janela. Usar **Guardar**, **Salve como** ou **Guardar como nova revisão** (Ctrl+Shift+R), que escreve um novo arquivo ao lado dele com o sufixo `_R01`, `_R02`... e deixa o anterior como era. O log técnico `mcp-audit.log`Na pasta de estado do perfil, registam alterações e respostas sem títulos de projeto, caminhos ou valores. Requisitos até 32 KiB, respostas até 16 KiB. As fixações que envolvem comandos, cálculos ou pedidos de rede permanecem operações de janela.
