<a id="1-modellazione"></a>
# 1. Modelação

Antes de preencher um telhado, identifique o avião que vai apoiar os módulos. em **Modelação**Construa a estrutura, verifica os níveis e distingue as superfícies usáveis das obstáculos. Switch para **Instalação** para desligar os sub-campos e colocar as linhas. Se uma linha parece atravessar um reboque, volte para o modelo e veja a pista do teto antes de reduzir o número de módulos.

Para uma nova pesquisa, comece com o site e uma dimensão de verificação. Se você receber um modelo, comece com a previsão de importação e veja a posição do teto contra a pesquisa. Use um arquivo separado para tentar mudanças no edifício. Variantes dentro de um projeto compartilham edifícios e obstáculos.

<a id="verifiche-e-disposizione-dei-pannelli"></a>
## Verificação e layout do painel

Usar **Ver > lado a lado** para desenhar no plano enquanto verifica a localização da seleção em 3D. Ctrl+Shift+2 expande o plano, Ctrl+Shift+3 a visualização 3D. Repita o comando para restaurar ambas as vistas. Se você perder o modelo enquanto zoar, mova o indicador para a vista afetada e pressione F para encaminhar a seleção. Limpe a seleção e repita para se adequar a tudo. Se a barra de menu estiver escondida, pressione Alt para revelá-lo. **Botões pequenos em duas linhas** Reduz a largura dos grupos de barra de ferramentas. Encontre grupos que ainda não se encaixam **Mais**.

Escolher **Selecionar** (V), clique no objeto e leia o **Propriedades** Título: Ctrl+P). Quando você muda entre objetos com os mesmos campos, a página mantém sua posição de rolamento. Verifique o nome antes de escrever. O painel de ajuda explica o campo ativo. F1 abre **Ajuda sobre este campo**. As chaves de ferramentas mostradas aqui são as padrões. Mude-os em **Ficheiro > Settings > Keyboard**. Ao editar um campo, terminar ou cancelar a edição antes de pressionar uma chave de ferramentas.

**Verificações** (Ctrl+J) inicialmente abre em **Instalação**. Clique em uma barra de status para chegar ao primeiro item nesse nível. Para um objeto específico, use seu erro ou símbolo de alerta no plano, em 3D ou no painel de planta. Isso mantém a fase atual e abre o painel até a próxima fase de mudança. Use o comando da tab ou seu botão de fechamento para uma escolha duradoura. Ctrl+Shift+M leva você para os cheques. Leia o item antes de usar **Corrigir a verificação atual** (Ctrl+.) para aplicar a fixação disponível.

Meridiana lembra preferências por fase e layouts por forma de janela. **Projeto** e **Propriedades** Apresentação novamente no Startup. Windows já está aberto mantendo suas próprias configurações. Se apenas o desenho é visível, tente Ctrl+0. Ctrl+Shift+0 restaura a configuração padrão.

<a id="il-sito"></a>
## O site

O local fixa a origem do desenho e a localização usada para a posição solar e o tempo. em **Arquivo > Novo**, introduza uma cidade, endereço, coordenadas ou link de mapa. Sugestões como você escreve vêm das cidades ISTAT incluídas e projetos recentes neste computador. **Pesquisar** Envia a consulta de endereço para o Nominatim do OpenStreetMap quando permitido. Para um edifício industrial, verifique o marcador contra o próprio edifício. O centro da cidade e até a entrada do veículo pode ser uma certa distância do telhado.

Os formatos reconhecidos incluem graus decimais, graus e minutos decimais, graus com minutos e segundos, Google Maps, OpenStreetMap e links da Apple, WGS84 ou ED50 UTM e Gauss-Boaga Roma40. Compare o formato e data detectados abaixo do campo com o bloco de título da pesquisa. Se a entrada é ambíguo, corrigir o detalhe flagrado. Se a posição parece plausível, mas desembolsada, verifique o sistema de coordenadas também. Você pode selecionar o ponto no mapa. Pressão **Criar e desenhar** Depois deste check. Acabem de mover o site antes de desenhar, enquanto você ainda pode mudar a origem.

Abrir **Dados opcionais do projeto** para registrar o que você já sabe. Cada linha tem um truque que explica como o seu valor é usado. Limpe um campo de tensão ou de energia ou entre zero para marcar como não especificado. No perfil italiano, a tensão guia a regra de conexão proposta. Esses campos não afetam a posição solar ou o tempo.

No site, leia o país e o aplicado **Perfil regulamentar**. **Automático** A utilização de coordenadas e fronteiras offline. No mar ou em um país sem perfil, o programa usa **Padrão**. Cuidado com as fronteiras e costeiros. Uma escolha explícita permanece fixa se o site se mover. Ao reabrir um projeto mais antigo, verifique o seu perfil salvo. **Perfil do projetista…** Em que o **Ficheiro** O menu identifica o assinante do relatório separadamente. Para a Itália, verifique a região resultante do endereço, especialmente para a versão Lombardia dos cheques.

Para a Polônia, entrar no regime de construção aplicável. Se você selecionar a regulamentação 2026 , entre as dimensões do setor de telhado declaradas e o método de fechamento de DC. em **Verificações**Distinguir comparações numéricas com referências de parágrafos de exceções documentárias. Retire qualquer dimensão perdida dos desenhos de design.

Selecione o regime aplicável nas propriedades do local. Cada perfil abrange os casos estudados. As regras de construção referem-se a Viena na Áustria e à Baviera na Alemanha. Para a Bélgica, França, Países Baixos, Portugal, Reino Unido, Espanha e Suíça, leia o âmbito antes de escolher. A morada por si só não determina a aplicabilidade.

Numa cobertura industrial em Espanha, indique o tipo de intervenção e confirme as isenções. Retire da planta as dimensões solicitadas para os grupos de módulos e introduza-as nas propriedades. Deixe por declarar os valores desconhecidos. Abra a linha de verificação, consulte a referência e distinga os limites obrigatórios das recomendações. O resultado refere-se apenas aos dados declarados. Documente em separado a ligação, as condições de venda e os incentivos.

<a id="cartografia-e-riservatezza"></a>
### Mapa e privacidade

Para uma pesquisa local, é possível **Projeto reservado**. A busca de endereços e os anexos usados por Meridio permanecem no computador. em **Novo** e nas propriedades do site você pode permitir mapas e PVGIS separadamente, retirar a permissão e salvar. O provedor de mapas recebe a área em vista e o nível de zoom. O PVGIS recebe as coordenadas. A desativar a privacidade do projeto restaura as preferências gerais, incluindo o exame de endereço externo.

Verificar **Arquivo > Configurações > Privacidade** para serviços com deficiência em todos os projetos. A autorização de projeto não pode reverter-as. Verifique o acesso MCP separadamente, uma vez que um assistente autorizado pode transmitir dados que lê do projeto. Se as folhas estão faltando, leia a razão no plano antes de mudar a fonte abaixo **Fundo**. Reutilizar os dados disponíveis, selecionar outro mapa ou selecionar **Nenhum** para esclarecer o fundo e suas alertas. **Mapa no terreno** Use imagens de mapa cache em 3D. Verifique os níveis contra uma pesquisa independente.

<a id="mettere-in-scala-una-planimetria"></a>
### Escalando um plano de site

Para este exemplo, comece com um PDF dimensionado. Você precisa de uma comprimento conhecida, uma referência do norte e um ponto que você também pode identificar no plano. Escolha uma linha longa com pontos finais claros. Reserve uma segunda dimensão, preferencialmente em cima da primeira, como um cheque. Uma eave em plano e a comprimento de um telhado representa diferentes medições.

1. Frame a área e escolha **Importação de uma imagem ou PDF...**. Você pode usar PNG ou JPEG. A primeira página PDF é lida como uma imagem. Se o desenho estiver em outra página ou o leitor PDF não estiver disponível, prepare uma imagem da folha. A folha inicialmente aparece centrada na vista em uma largura provisória.
2. No menu da imagem, escolha **À escala com dois pontos…**. Clique em ambos os pontos finais na folha, mesmo se a linha é diagonal, então entre a distância verdadeira em metros. O primeiro ponto permanece fixado como a folha inteira muda a escala. Os pontos coincidentes e as distâncias não positivas são rejeitadas.
3. Usar **Rotacionar…** para a orientação correta. Um ângulo positivo transforma a folha em contrário ao seu centro. com **Mover com dois pontos…**, selecione a referência na imagem primeiro, depois o seu destino. Tradução última porque a rotação pode mover a referência.
4. Adaptação **Transparência**Togo em **Mostrar** e medir a segunda dimensão com D. Se o primeiro ponto coincide, mas o erro cresce com a distância, verifique as unidades e o ângulo. Se apenas uma direção concorda, procure distorção na escaneamento. A escala uniforme não pode corrigir a perspectiva. Obtenha uma base consistente antes de rastrear.

A imagem permanece no projeto. Esconde-o para verificar a linha por si só. Para desistir, use **Remover** na imagem correta. Se você calibrou a folha errada, desligue a transformação antes de continuar. As imagens já rastreadas são objetos independentes.

<a id="passo-delle-file-dal-sole"></a>
### Espaçamento entre filas segundo o sol

Para comparar dois layouts no mesmo telhado plano, mantenha o edifício, obstáculos, módulos e inclinações inalterados. em **Instalação**, selecione o subcampo com linhas encostas, abriu **Passo entre filas** E escolher **A partir do sol**. Mude a janela de design em apenas uma variante. Leia o pico calculado e conte as linhas completas que se encaixam. Mesmo um pico mais curto pode deixar pouco espaço para uma linha extra.

<a id="giorno-e-ore-del-sottocampo"></a>
#### Dia e horas do subcampo

O Inicial **Padrão do projeto** É 21 de dezembro de 10 a 14 em tempo aparente solar, amostrado a cada 10 minutos. A edição do dia ou das horas estabelece uma janela local. **Usar para todos os subcampos** substitui o padrão e limpa as janelas individuais em um passo inadequado. Se você quis mudar apenas o teto sul, desligue imediatamente e edite apenas esse sub-campo.

Em um local no norte da Itália, mover a data para o equinox pode reduzir o pico. Recalculando **Produção** e comparar a linha de sombra abaixo **Perdas**. A janela controla o espaço geométrico e o filtro de sombra de obstáculo. A queda pode ocorrer em outras horas do ano.

<a id="connessione-e-obblighi"></a>
### Ligação e obrigações

No perfil italiano, aberto **Ligação e obrigações**. Com a seleção automática por energia, comparar o nível de tensão proposto com a oferta de conexão. Se eles diferem, entre o nível documentado. Por **Capacidade renovável mínima**Verifique a categoria de trabalho, o estado do edifício público, as pegadas incluídas e os dados regionais. Um edifício duplicado durante a importação pode distorcer a área mesmo antes de os módulos serem contados.

Entrar **Potência contratada**, **Área útil dos locais**, **Locais** e condições de risco especiais dos registos relevantes. em [Verificações](verifiche.md)Identificar os dados por trás do resultado sobre qualificações de designer e quaisquer suposições feitas para entradas faltantes. Verifique uma nota de precaução com base em dados perdidos antes de usá-lo no relatório.

<a id="gli-edifici"></a>
## Os edifícios

Para rastrear um workshop em um ângulo para o norte, escolha **Edifício** e a B. Clique nos cantos externos em sequência, incluindo os cantos re-entrantes. Veja a distância, a direção e a área quando você vai. Pronto no primeiro ponto ou clique direito e escolha **Fechar o contorno** pelo menos três vertices. O Backspace remove o último ponto e o Esc cancelará o desenho. Se um lado cortar através do jardim, voltem para o último canto confiável antes de fechar. Verifique a impressão de pé selecionada e o volume em 3D.

Para uma base rectangular, é possível **Retângulo por três pontos** R) Na ferramenta de desenho. Clique em um canto, depois no final do lado de referência, e, em seguida, coloque a profundidade no lado necessário da linha. Se você sabe a duração, ponha na direção requerida, digite a distância e pressione Enter. Para ajustar a direção da primeira página, vá para trás e corrigir essa página antes do terceiro clique.

<a id="guide-e-misure-di-controllo"></a>
### Guia e verificação de medições

em **Precisão**Use F3 para esfregar e F8 para desenhar ortogonal. Os eixos iniciais são leste e norte. Uma vez que o primeiro lado é tirado, as direções ortogonais seguem. Siga guias polares, extensões, paralelos, perpendiculares e intersecções. O Shift mantém a direção e o Ctrl libera o indicador. Quando as referências se juntam durante uma medição, Shift+right-click e escolha um snap como **Ponto médio** para o próximo ponto. Verifique o marcador antes de clicar. Para trabalhar ao longo de uma fachada escovada, pressione A para **Alinhar a vista com um lado…** Clique no lado destacado. A restauração do norte. O edifício mantém sua orientação. Para verificar um marcador de pesquisa, clique direito no ponto, abra **Coordenadas deste ponto** e copiar as coordenadas GIS locais, UTM, geográficas ou decimais. Compare valores no mesmo sistema.

em **Medir** D) Escolha **Distância**Clique em um canto e dobre-clique no outro para terminar. Para uma rota em torno de uma sala de plantas, clique em cada barra e pressione Enter. Leia os espaços individuais e o total no final. No plano, voltem ao primeiro ponto para fechar o poligono e ler sua área. Para uma diferença de nível, escolha **Altura** Em 3D, pegue o pé e mova-se para cima a vertical restrita. Compare os pontos finais. Um ponto livre em um campo pode dar uma medição aproximada.

Você pode começar no plano e terminar em 3D. Distinguir a projeção da longitude ao longo da faixa. Um halo fino mantém a linha visível contra o fundo. O texto segue a linha e, em 3D, coloca-se na parte visível se houver espaço. Mude a visão se uma sólida escondê-la. Voltar para **Selecionar** Para clicar em uma dimensão, clique em Shift para adicionar medições, copie com Ctrl+C ou remova com Remover. Um clique com o controlador ainda ativo adiciona um ponto. **Remover todas as medições** Limpe o desenho. Recordar medidas úteis antes de fechar, pois o projeto não as armazenará.

<a id="tetto"></a>
### Cobertura

Escolha o edifício, selecione **Altura do beiral** e aberta **Cabeça > Tipo**. Em A **Plana** O telhado, entra em uma altura de parapete apenas se ele correr em torno de todo o perímetro a essa altura. A paradeira custa sombra nas linhas internas. Para uma seção elevada ao longo de apenas um lado, modelar um obstáculo da extensão real. Verifique na seção que o nível corresponde à superfície finita.

Para a **Mono-inclinação** Escudo, uso **Selecionar no plano** Clique no lado baixo. sob **Revestimento**, verifique o material e a barra sugerida para as placas, pantilas, folhas de metal ou painéis. Entre no inquérito **Inclinação** no campo de percentagem ou grau apropriado. Verifique o alto limite resultante na seção. Verifique a opção de manter a altura do ridge quando muda o traço. Com uma fila fixa, a fila se move, enquanto uma fila fixa permite que a fila se mova. Se a queda for reversa, verifique o lado baixo.

Para um edifício em forma de L, escolha **A dois águas** e passear pelo prédio para ver os ramos no plano. Verifique os endos da barra proposta nas dicas das asas. **Cobertura de quatro águas** Começa sem fim de gabel. Cada um **Beiral** gerando um pico com a coluna comum. A **Frente de cobertura** Estende a parede até o telhado. Combine o lado numerado ou use **Selecionar no plano**. Se você conhece o ponto alto, entre **Altura da cumeeira** Leia o livro derivado. Veja onde as colinas e os vales se encontram. Em uma recessão, um lado que não pode formar um fim de gabel permanece um evo e o painel explica por que. Se a linha de saída atravessar-se, corrigir antes de avaliar um telhado que permaneceu plana.

Para projetos que apresentam formato 9 com impressões irregulares, consulte o aviso de abertura. O telhado agora segue a linha de saída e cada sub-campo é inicialmente atribuído ao campo abaixo do seu centro. Verifique os dois extremos de longas linhas.

<a id="colmi-decentrati-e-falde-libere"></a>
### Receitas offset e pistas livres

Para duas passagens com diferentes corridas, use **Cumeeira** (C) em que o **Vertente** e o menu). Clique no início dentro do edifício, coloque um nível acima da agulha e rastreie a linha onde a seção o mostra. O triângulo do ponto médio e a ajuda perpendicular encaixada com uma rega central. Para uma rejeição de despesas, faça o referência da pesquisa em vez disso. Em um L, inclua a barra e pressione Enter para terminar. Se os segmentos não podem definir os campos, corrigir o último ponto com Backspace ou construir cada avião separadamente.

Para um telhado de parede, escolha **Vertentes desenhadas à mão**. Usar **Vertente** (P) para fechar cada saída dentro do edifício. Configura o lado, nível e tração ou ridge para cada um. Compare a profundidade indicada com a distância transversal analisada. **Trocar beiral e cumeeira** Corre um avião que se encontra no caminho errado. Se dois campos forem reunidos, é possível **Unir as vertentes num único telhado** Verifique os níveis resultantes ao longo do limiar compartilhado. Para uma mudança genuína no nível, mantenha os aviões separados onde não devem se encontrar.

com **Selecionar**, escolha o edifício e traga um ponto de alinhamento no plano. Para alterar o nível, clique no vertex em 3D ou arrume verticalmente. A dimensão segue o drag e uma preview encaixada aparece no plano. Use Ctrl ou Shift para selecionar várias vertices. Um nível absoluto leva-os à mesma altura. Um valor assinado aplica o mesmo despeso e conserva as diferenças. Se uma riga de deslizamento se torna horizontal quando você a levantar, desligue e use um desgaste.

A primeira edição direta de um ridge automático pode converter o telhado em placas manuais aderidas. Se as vertices não são coplanares, verifique quantas partes o painel relata e que um carrega o subcampo. Movendo um canto em um telhado plano pode inclinar todo o avião. **Nivelá-lo** Retorna os cantos para o alto. Usar **Tornar inclinado** no menu de contexto para formar placas separadas. Se as vertices estão faltando, desligue a caixa de secção.

Onde dois lados devem compartilhar um ponto final, abra o menu no vertex para manter, escolha **Soldar com…** Escolha o segundo. O segundo passa para o primeiro em plano e elevação. **Parte** Conserva a posição e permite edições separadas. Se uma mudança de nível for acompanhada por um campo e a pesquisa confirma um único avião, **Voltar a um único plano** Elimina os níveis individuais na parte embalada. Verifique o resultado e a espinha. Para uma combinação de despesas verticais uniforme **Selecionar todos os cantos** e **Elevar ou abaixar em…**.

<a id="schiene-dasino-e-locali-tecnici"></a>
### Bandas e salas de plantas com apoio a Saddle

Para um workshop com repetidas batidas, escolha **Faixas a dois cumieiras**. Set **Cumeeira das faixas** e **Direção das faixas** relativamente ao norte. Para tirar a direção da pesquisa, use **Traçar na planta** Clique em dois pontos ao longo do mesmo baio. Entre a largura e a faixa de banda, a largura e a profundidade do canal abaixo dos lados adjacentes. Usar **Desfasamento do padrão** para alinhar o primeiro canal com a pesquisa. Se o primeiro jogo, mas o último deslizamento, corrigir as largas ou suportar. Cada banda cria dois campos e cada canal um. Verifique a quantidade e os cortes de borda antes de criar várias áreas.

Para serviços de teto, use B para desenhar um segundo edifício completamente dentro do primeiro. A Meridiana cria uma sala de plantas. Verificar **Apoia-se em**, **Altura de base** e a fenda, especialmente em um pedaço. Movendo o edifício principal leva a sala com ele e sua pegada exclui módulos abaixo. **Parte de** grupos de corpos sob um nome comum e dados de incêndio. Se a sala parece subir do chão, corrigir o seu suporte e verificar para uma linha de projecção.

<a id="edificio-da-modello"></a>
### A construir a partir de um modelo

em **A construção de um template...**Também disponível de **Modelo**Escolha um rectangulo, L, T, U ou trapezoide. Para um armazém de forma U, definir as dimensões externas e recessão enquanto assiste à previsão. Ajuste a rotação até que o jardim se abra na direção certa. Pressão **Coloque-o no plano** Clique no canto sul-oeste pretendido. Verifique a largura do jardim e as longitudes das asas abaixo **Lados**. Para uma abertura asimétrica, ajuste o lado individual antes de definir o teto.

<a id="dal-modello-dellarchitetto-ifc"></a>
### O modelo do arquiteto (IFC)

Abrir **Ficheiro > Importação de um modelo IFC ...** ou **De IFC** Em que o **Edifício** O menu Para um complexo com um workshop, passeios e serviços, tenha o IFC2X3 ou IFC4 `.ifc` ou `.ifczip` arquivo, um plano de referência, direção norte e pelo menos um nível conhecido pronto. Siga o progresso na barra de trabalho. Você pode cancelar a leitura. Se o processo alcançar seu limite de tempo ou memória, solicite uma exportação menor com os telhados, estruturas e obstáculos relevantes. Um arquivo de serviço só pode fornecer nenhum edifício. Para a `.rvt` O diálogo pode identificar a versão Revit e explicar como obter um IFC. Não pode ler a Geometria Revit diretamente.

1. Revise os corpos, planos de telhado, obstáculos, aproximações e omissões. Quando os telhados estão faltando, o leitor pode reconstruí-los de placas ou paredes. Compare a altura resultante com a seção. Misturar uma placa interna para uma terraço afetaria cada nível subsequente.
2. Se as referências de geometria STEP faltam, identifique quais partes foram excluídas. Se a geometria não for exibida, a previsão explica o problema e bloqueia a importação. Mesmo quando você pode continuar, desmarque o layout na superfície afetada até que você tenha verificado as lacunas.
3. Para uma avaliação inicial, escolha apenas telhados e o que está sobre eles. Para seguir uma máquina complexa, escolha um corpo por grupo ou um por elemento para distinguir obstáculos adjacentes. Filtros por edifício, serviços ou ambos. Se disponível, limite as lojas e traça um rectangulo na preview para isolar a área de interesse. Verifique os elementos sem atribuição de armazenamento também.
4. Para sombra, escolha as linhas com alturas, geometria acima dos módulos dentro das distâncias oferecidas ou o modelo inteiro. Uma canopa de projecção ou máquina suspenso pode admitir luz debaixo. Avalie se uma linha de saída sólida representa a situação. O modelo completo leva mais tempo para contar. Verifique o terreno exibido separadamente, especialmente quando em grande medida o edifício parece pequeno no quadro.

<a id="posizionare-e-controllare-un-ifc"></a>
### - Colocar e verificar um modelo IFC

sob **Onde ficam os edifícios**, para um arquivo georeferenciado, comparar a localização proposta com o site. Mantenha o site e use coordenadas de modelo ou, quando oferecido, mova o site para o modelo. Se a conversão de mapa e **O verdadeiro** Não concorda, comparar o eixo Y do arquivo com o surgimento norte antes de escolher. Um endereço de amostra ou coordenadas de amostra no modelo são não confiáveis. Sem referências confiáveis, use a origem do site ou a colocação manual.

Pressão **Adicionar o modelo**. Para a colocação manual, siga a linha de saída previa no plano. Levá-lo a um canto conhecido, mantenha Ctrl para evitar escamas indesejadas e use R ou Shift com a roda para orientá-lo. Para a colocação numérica, pressione C e veja o sistema selecionado, seja UTM, latitude e longitude ou coordenadas locais. Se a distância indicada for excessiva, veja o sistema, unidades e origem. Clique em Localização ou pressione Esc para cancelar. Um antecedente de superfície vermelha exige uma decisão sobre se substituir uma pesquisa preliminar, colocar um corpo ao lado dela ou manter ambos. Se não for certo, voltem para a localização.

Após a colocação, verifique dois cantos amplamente separados, ondas, parapetes, níveis de base e o chão ao pé do edifício. Compare as altitudes absolutas e os bastidores com o zero reconstruído. Permite que a geometria 3D detalhada seja carregada. Os aviões de suporte derivados e obstáculos podem ser escondidos debaixo da geometria original para evitar desenhar-los duas vezes. Ainda verifica as exclusões no plano e as áreas auxiliares inicialmente vazas. Ctrl+Z evita a importação em um passo.

Renomear o modelo importado com F2 na árvore. Se um corpo está faltando da lista principal, expandir **Outros corpos** antes de repetir a importação. Se um complexo chegou a tantos corpos, **Os corpos do modelo são um único edifício** Eles são divididos sob a seleção. Antes de corrigir apenas um corpo, verifique **Move-se com o modelo importado**. Limpe-o para mover esse corpo de forma independente e verificar a alinhamento depois. Quando o trabalho é devolvido através **Arquivo > Exportar o modelo como IFC4...**, distinguir o modelo inteiro, a planta sozinho e adicionar ao arquivo fonte quando disponível. Preserve o original. Verifique o sistema de coordenadas, identificadores de módulos e linhas. Os aviões auxiliares são referências virtuais. As propriedades exportadas não criam automaticamente famílias nativas no software BIM.

Para identificar uma máquina suspensa que parece tocar o telhado, permite **Propriedades IFC** na barra de ferramentas 3D uma vez que a geometria do modelo está disponível. Clique na máquina e compare o título e as propriedades com o elemento esperado. Se você selecionar o cladding em frente, mova o corte ou altera o ponto de vista. A SC clare a seleção. Desligue a inspeção para reiniciar os objetos de edição do projeto. Se o painel solicitar outra importação, retire o arquivo fonte antes de atribuir propriedades ao elemento.

<a id="riprendere-un-progetto-pvsyst"></a>
### Começando com um projeto PVsyst

Mantenha o `.PRJ` O projeto e os seus arquivos variantes, por exemplo `.VC0` e `.VC1`no mesmo folheto. Escolher **Ficheiro > Importação de um projeto PVsyst ...** (Ctrl+I), selecione o projeto e verifique as variantes selecionadas. Se a lista estiver vazia, verifique os nomes e as folhas. Pressão **Ler as variantes**. Repita após qualquer alteração de seleção. Compare o site, orientações, arredores e componentes na preview com a variante que pretende usar. Os dados de revisão marcados como lidos, aproximados, não importados ou perdidos antes da escolha **Criar o projeto**. Verifique qualquer cena importada no plano, depois contam módulos, inversores e perdas. Para inserir apenas um ficheiro de dados, use o [Catálogo](2-impianto.md#il-catalogo-dei-prodotti).

<a id="lati"></a>
### Lados

Para estender um corpo rectangular, selecione a linha de saída e mude a comprimento em **Lados** Ou duplo clique na dimensão no plano. O ponto final e a parte seguinte se movem juntos. Para definir a fachada inteira para trás, traça o lado paralelo a si mesmo, digite o offset e pressione Enter. Verifique os cantos adjacentes. Se a linha de saída desaparecer ou cruzar-se, reduza o offset ou primeiro ajuste o vertex que limita a mudança.

Para adicionar uma recessão, clique direito no lado e escolha **Adicionar vértices neste lado**. Insira um no ponto indicado ou divida o lado em duas, três ou quatro partes iguais. Drag vertices para referências de pesquisa, mantendo Ctrl para livre movimento. Após a rastreamento, use **Esquadriar os cantos** (Q) em ângulos de direita. Verifique o diagonal e qualquer camufla intencional. Se o quadrante os alterou, não e corrigir pontos individuais.

<a id="spostare-e-ruotare"></a>
### Movimento e rotação

com **Mover** (M), tome o objeto selecionado ou clique no que se move. Escolha um ponto de base e seu destino. Verifique a previsão antes do segundo clique. Para traduzir em uma direção, ponto, digite a distância e pressione Enter. A tab é a partir do norte. Você também pode entrar componentes leste e norte separados por um semicolo. O passo normal é um metro. O Ctrl permite a livre circulação. Para uma adaptação fina, as fitas movem 10 cm, mover um metro e Ctrl um centimetro, seguindo as direções da tela mesmo em um plano rotado.

dentro **Mover**Pressione R para **Rodar**. A rotação é em torno do centro, a menos que você coloque um ponto de base primeiro. Move em passos 5°, mantenha Ctrl para ajuste fino ou Shift para turnos quadrados ou digite o ângulo. Além do comando R, retorna ao desenho rectangular. Tire a mão central para se mover ou a mão mais norte para rotar. Em 3D, use as armadilhas orientais e nordianas, xy manuseio ou anel. A impressão de um dígito abre um campo pelo manual. Esc cancelará a preview e, em seguida, deixará a ferramenta.

Para copiar, mantenha o Alt no último clique ou em lançamento, incluindo em 3D. No plano você pode pressionar C durante um movimento. Verifique a árvore para o original e verifique o que a cópia contém. Movendo um edifício leva seus campos livres, exclusões e sub-campos com ele. Veja outras variantes. Um sub-campo rota em seu plano de telhado mesmo no plano, tomando qualquer azimuth explícito com ele. Se ele deixasse o campo, mude o pivot ou reduza o ângulo.

Para replicar um layout no revestimento oposto, use **Copiar** e **Colar** do menu de contexto sub-campo. Siga a previsão, veja o nome de suporte e clique no destino. Esc cancelou a colocação. Um avião semelhante pode manter linhas manuais, enquanto um outro fio pode exigir um novo arranjo. As linhas não são copiadas. Se uma parte da área projetar além do telhado, traga toda a linha de saída para dentro antes de confirmar. Para transferir o uso original **Recortar** Verifique as conexões restantes na área de origem.

<a id="prevenzione-incendi"></a>
### Bombeiros italianos

No perfil italiano, completo **Bombeiros italianos** no edifício em questão. Pesquisa por número ou palavra-chave, por exemplo, a entrada da lista italiana para garagens. Compare a descrição, o limite e a página exibidos com os registros do projeto. A Meridiana permite a bandeira de controle e oferece o relevante **Categoria** A seleção é única, quando única. Se várias são possíveis, você precisa dos detalhes da atividade. **Sem atividade sujeita a controlo** Também se limpa a categoria. Em projetos que apresentam o formato 24, **Atividade não especificada** A bandeira é mantida para a conclusão.

em **Verificações**Revise as notas para o relatório. No plano, inspeccionar as colunas, grupos, corredores e espaço em torno das aberturas e equipamentos. Distinguir instalações de telhado e integradas. O menu de telhado permite que você adicione bandas de fogo como obstáculos neste telhado ou todos os telhados relevantes. Verifique primeiro o alcance, e depois inspire as exclusões criadas. **Laje de cobertura resistente ao fogo** Acontece a condição declarada. As paredes do compartimento subjacentes não aparecem automaticamente. Onde uma faixa deve permanecer clara, rastreá-la do desenho como uma exclusão explícita. A isolamento, a assinatura e a documentação requerem verificações fora do desenho.

<a id="controllo-in-3d-e-sezioni"></a>
### 3D e secções

Para verificar uma caminhada acima de uma linha, abri-se **Arquivo > Settings > Navegação** Leia os gestos para o estilo ativo. Em estilo CAD, apertar com o botão médio para pan e usar os botões médio e esquerdo juntos para a órbita. Zoom com a roda. Clique em uma face de cubo para uma vista direta ou um lado ou canto para uma vista oblique. A Hover destaca a região, mantendo o seu nome lido. Clique duas vezes para ajustar o desenho.

Os controles de visão ao lado do cubo incluem **Ir para Início**, **Projeção paralela**, **Ajustar ao desenho** e **Definir esta vista como Início**A seguir, o controle de secção e o controle de zoom. Pin uma vista oblique para lembrá-lo com a Casa. Aplicar a projeção paralela para comparar alinhamentos e verificar se o botão permanece pressionado. Em uma vista estreita, olhe abaixo do cubo e escorre a barra horizontalmente.

Possibilidade **Caixa de secção** Na barra de ferramentas ou com Ctrl+Shift+X. Levar os rostos com as seis mãos até que o corte passe pelo caminho e módulos. Orbit para recuperar uma mancha deslumbrada. Para uma baía oblique, ativar a rotação da caixa e treinar na vista. Antes de traçar, escolha o eixo com X, Y ou Z. Se você conhece o ângulo, entre e pressione Enter. **Ver a secção** A visão se reverte para a cortada e **Voltar à vista anterior** Restauração do frame.

Com a geometria IFC visível, escolha **Alinhar com aresta ou face**. Para uma elevação, selecione o rosto e verifique o lado sugerido na preview. Usar **Apoiar no ponto** para colocar a peça na superfície ou **Apenas orientar** Mudar a direção sem solicitar a colocação. Para uma fenda, escolha o bordo e o eixo. Usar **Inverter** Se a direção for reversa. Confirmar a posição e verificar as mãos nos novos eixos. Com a caixa ativa na vista 3D, Ctrl+Z e Ctrl+Y agem na história da seção.

Esc cancelou o gesto atual. **Repor a caixa de secção** (Ctrl+Shift+Y) restaura os limites originais e a orientação. Desligue a seção para ver todo o terreno, edifícios, geometria IFC, módulos e mapa. Se um obstáculo está faltando apenas na seção, verifique o corte antes de desenhar novamente.

<a id="pensiline-per-parcheggi"></a>
### Estacionamento de canópias

em **Parking de Canoa...** Começa com dimensões baí e espaços por sequência. Escolha uma linha com uma única faixa para uma faixa de fronteira ou duas faixas de trás para trás para uma ilha central. - Defina altura clara, tração e rotação. Compare as colunas cantilever em uma linha com as colunas em duas linhas. Entre as colunas por linha ou veja a proposta. Verifique a página de acesso na preview e inspire as folhas e colunas relativamente às linhas de tráfego em 3D.

Se a rede de módulos for conhecida, use **Inserir módulos** Escolha o produto, orientação e linhas. Se a rede exceder o espaço dentro das margens, reduza as linhas ou muda a orientação. Para estabelecer a impressão de pé primeiro, coloque a estrutura de bar no plano e mude para **Instalação**. Clique direito sobre a canópia no plano ou em 3D, escolha **Módulos sobre uma marquesina…**Verifique o nome e escolha **Ao longo da vertente** ou **Ao largo da vertente**. Configuração do módulo, sobrepõe **Para além da estrutura** e **Borda livre**E depois confirmar. Verifique o sub-campo em cada coluna e ambos os aspectos antes de propor as cordas. As folhas e colunas contribuem para a sombra e aparecem no relatório e IFC. A dimensão estrutural está fora do cálculo.

<a id="terreno-e-tavoli-fissi"></a>
### Rackes solares e fixos

Para um plot aberto, distinguir um limite para preencher de um curso pré-definido de estruturas. Para o primeiro, desenhe uma área de terra em **Instalação** E escolher [A montanha](#montaggio). Para o último, aberta **Apresentação de “Racos de terra fixos”**. Comece com um rack, use **Escolher módulo…** e definir orientação, módulos por linha, linhas ao longo da faixa e lacunas. Verifique a largura e a profundidade na preview. A mudança de orientação muda as dimensões eficazes e pode colocar a última racha fora do plot.

Clique na altura de baixo bordo para levantar ou baixar o rack inteiro. Redigir a margem alta para manter a margem baixa fixa e mudar a faixa. Acelera o Azimuth e aumenta **Número de estruturas** Além de um para permitir **Passo entre filas**. Se adicionar linhas causar sobrelap, leia o mínimo exibido e aumentar a pista. A previsão mantém o último acordo válido até que seja corrigido. Escolha se você **Inserir módulos**Confirmando e colocando o grupo.

Para uma revisão, selecione o grupo e use **Editar estruturas fixas no solo…**. Verifique o número e o ponto mantidos em grupos mais antigos também, depois ambos os extremos da pegada revisada e a altitude de baixo bordo. No terreno de deslizamento, comparar várias seções com os níveis de pesquisa. A exibição do terreno IFC não garante que uma corrida regular siga cada mudança no nível. Onde as secções precisam de altitudes diferentes, o modelo corre separadamente e verifica as fundações e as transições externamente.

<a id="il-sottocampo"></a>
## O sub-campo

Um sub-campo liga um modelo de módulo e se encaixa em uma superfície. em **Instalação**, primeiro decidir se manter uma fronteira usável ou definir a rede diretamente. Com nada selecionado, coloque o **Implantação por defeito** para futuros subcampos. Para reutilizar uma solução existente, selecione o subcampo de amostra e escolha **Usar como valores por defeito**. Verifique a primeira nova colocação, especialmente quando se move do teto para o chão.

1. Para ocupar uma parte específica, usar **Implantação** e a S. Desligue as posições do módulo e veja a previsão antes de fechar. A linha de saída resultante se encaixa os módulos de perto. Começando dentro de uma área existente pode adicionar módulos usando seu produto e montar. Se o gesto se misturaria duas áreas separadas, cortá-lo e trabalhe em uma ao mesmo tempo.
2. Para estudar alternativas, abra o **Implantação** Clique direito ou menu e escolha o telhado. **Superfície com implantação automática**. Feche o limite vazio, selecione e confira o módulo, montante, margens e potência de destino opcional. Pressão **Preencher**. **Esvaziar** Remove a linha e mantém o limite. Em uma área automática com módulos removidos manualmente, **Preencher** podem ser restauradas. Em uma área já completa, leia a razão ao lado do comando com deficiência.
3. Para um telhado, escolha **Um subcampo em cada vertente** do menu do telhado. Verifique as superfícies triangulares onde uma mesa completa pode não se encaixar. Se uma área cruzar duas colunas, compare o campo indicado com a seção e use **Dividir na cumeeira** quando disponível. Verifique as duas partes e suas orientações. Se o menu oferece **Sair do grupo**Separe o sub-campo antes de movê-lo por conta própria.

Para várias áreas vazias agrupadas em um único cheque, consulte a lista antes de escolher **Preencher tudo**. Um único Ctrl+Z não enche o todo. Aguarde até que o relatório de layout seja claro. Os números mostrados no momento podem descrever o desenho anterior. Leia o número de módulos, Po,cc, azimuth e tilt, depois a pista, a distância clara, o ângulo limitado e os grupos onde estão presentes. Se os módulos estão faltando, primeiro verifique o espaço usável e depois [Exclusões](#le-esclusioni).

<a id="piano-di-posa-ausiliario"></a>
### Plano de suporte auxiliar

Em uma superfície IFC, a fronteira pode ser correta enquanto o avião reconstruído perde os braquetes. Localize a área auxiliar reportada sobre importação ou selecione um sub-campo existente. sob **Plano de suporte auxiliar**Possível **Utilizar um plano de colocação independente**. Entre elevada no centro da área, aeronave tint e azimuth do sul, positiva para o oeste. Um nível medido no baixo limiar difere da elevação central. Derive o último da seção antes de entrar.

Encha a área se vazia e compare os clearances em ambos os lados na seção. Se um lado penetra o telhado, verifique o sinal de azimuth, a faixa e a data vertical. O avião se move e rota com o sub-campo. Desativando-o restaura as referências de edifício e campo originais, ao mesmo tempo que mantém os parâmetros. O modelo recebido permanece inalterado.

<a id="le-file-a-mano"></a>
### Roi por mão

Para preencher uma faixa estreita, use **Fila de módulos** e a L. Clique no início da frente e depois no final, ou digite a comprimento e pressione Enter. Veja qual lado a linha ocupa. Você pode rastrear a linha em reverso. Em um layout existente, a linha usa o módulo e montante do sub-campo. Verifique os padrões para uma primeira colocação. Uma linha vermelha pode permanecer em lugar mesmo em cima de uma luz de nuvem. Undo ou cortá-lo e verifique a limpeza em ambos os lados.

Para colocar um produto diferente ao lado, escolha **Row > Row em uma nova área**. Configura o módulo e montar para novas áreas e começar em espaço claro ao lado do primeiro. Verifique os sub-campos separados na árvore. Se o novo curso se juntar ao anterior, desligue e comece mais longe usando o novo comando de área. Os primeiros permanecem no lugar.

Clique uma vez para selecionar um módulo e novamente no mesmo módulo para selecionar a linha. Clique direito e escolha **Selecionar a fila**. Tire o quadrado final para prolongar ou cortar a linha ou usar o comando de menu correspondente. Mova-o com M, incluindo em 3D, e veja se permanece dentro da área. **Adicionar uma fila atrás** Adicione um pedaço atrás da última linha. Leia a seleção antes de pressionar Remover, enquanto remover a linha remove todas as suas posições.

A primeira edição manual de linha mantém o arranjo alcançado. As mudanças subsequentes de placas não realizam automaticamente as linhas. **Verificações** bandeiras, margens, sombras e, se for caso disso, grupos e corredores. **Repetir a implantação automática** Solicita confirmação porque reabastece as linhas. As omissões individuais permanecem onde existe uma posição correspondente. Use Ctrl+Z se você perder uma correção necessária. Um novo modelo de dimensões semelhantes pode permitir adaptação automática. Se oferecer uma escolha entre adaptação e reposição, verifique qual conserva alinhamento com a restrição física.

<a id="correggere-singoli-moduli"></a>
### Adaptação de módulos individuais

Para aceder a um hatch, clique em Shift-clicar os módulos. Ctrl-click traz um módulo na seleção. Drag esquerda para a direita para incluir apenas objetos totalmente fechados, direito para a esquerda para incluir qualquer coisa tocada. Para uma saída irregular de chateia, mantenha o botão esquerdo ainda antes de tirar livre. O início do ataque determina a regra de seleção. Para mudar de painéis para linhas, clique direito e escolha **Seleccionar as suas linhas**. Verifique a conta e pressione Remover uma vez. No menu de contexto, distinguir o remover módulos do remover todo o sub-campo. Para restaurar uma posição, clique em direita na faixa e use **Adicionar um módulo aqui**. Mesmo além do fim de uma linha curta, o comando adiciona apenas um módulo se a área tiver espaço.

Para girar um painel ao lado de uma chimney, use **Explodir a fila**. **Explodir as filas** A operação é estendida para o subcampo. As posições se tornam linhas independentes. Para uma posição de módulo único, clique duas vezes ou girar por 90° e mova-o. Para pistas e pares, primeiro verifique o que uma posição contém. Os identificadores preservam as referências de linha e omissão, onde possível. Ainda inspecione a rota elétrica após uma mudança de geometria, especialmente se você remover um módulo do meio.

<a id="montaggio"></a>
### Estrutura de montagem

Antes de mudar **Estrutura de montagem** em uma planta de fio, uso **Arquivo > Salva como uma nova revisão** Verifique a superfície. A proposta distingue o chão, o teto plano e o campo de deslizamento. Em caso de falhas, **Cobertura plana até** A proposta inicial é apresentada enquanto **Vertente máxima para fileiras inclinadas e leste-oeste** Limitações de escolhas disponíveis. Se uma montante estiver ausente, verifique o plano selecionado e a faixa medida antes de ajustar os padrões. Não há editor de layout de elevada para fachadas verticais.

- **Coplanar na vertente**. Em um telhado de metal, escolha um retrato ou paisagem, encha e compare a queda na seção com o eufem. A superfície determina o plano do módulo. Para uma queda reversa, verifique primeiro o telhado.
- **Integrado na cobertura (BIPV)**. Descreva a parte que substitui a cobertura e selecione montagem integrada. Verifique as articulações e as linhas de flush e leia os controlos específicos. Recordar quaisquer seções montadas acima da cobertura separadamente, mesmo no mesmo tapete.
- **Linhas inclinadas, ancoradas**. Em um telhado de terraço escolha o módulo Tilt e azimuth. Limpar **Automático** Para um valor explícito e ler a convenção do campo, do sul com o oeste positivo. Configura o palco e compare o alto limiar com a próxima linha na seção. Se a linha se vê em outro lugar, verifique se você entrou em uma porta medida do norte.
- **Linhas inclinadas, lastreadas**. Mantenha a mesma geometria para comparar uma solução balastada. Revisão do espaço, sombra e alerta de restrição do módulo em **Verificações**. O desenho não mede o balast ou verifica o palco.
- **Pares leste-oeste**. Em um teto apropriado ou no chão, escolha o montante antes de usar **Preencher** ou **Fila de módulos**. Verifique os dois arcos caindo da fila, o isolamento entre os pares e as margens de ambas as metades. O cálculo usa a diferença de ridge e o isolamento entre os pares. Para converter uma linha única existente, primeiro mudar a montagem sub-campo. Verifique se a proposta elétrica separa os dois aspectos.
- **Linhas montadas no solo**. Desligue o plot fora das pegadas do edifício, verifica a referência do chão e orienta a primeira linha. Configura as pausas entre as mesas e veja o campo na parte mais estreita. Se um montante de telhado aparecer, procure um edifício abaixo da área. Para utilização de estruturas dimensionadas [Rack fixos](#terreno-e-tavoli-fissi).
- **marquise ou carport**. Começando com o [Estrutura](#pensiline-per-parcheggi)Verifique o avião em cada linha de espaços e verifique quais módulos seguem o suporte. Para alterar a capacidade de estacionamento, edite primeiro as bolhas, depois recai as linhas de fuso.

<a id="moduli-per-tavola-in-altezza"></a>
### Módulos por mesa, transversalmente

Para uma tabela 2V, escolha módulos de retrato e configura **Módulos por mesa, transversalmente** para dois. Esta dimensão corre por toda a linha ao longo do plano do módulo. Coloque a lacuna ao longo da barra. Compare seções antes e depois, pois a profundidade e o aumento mudam e o pó solar pode aumentar.

Usar **Módulos por mesa, ao longo** Divida a linha em grupos repetitivos. Zero mantém linhas contínuas. Entre em **Entre mesas** - Inspeção da última mesa antes de um obstáculo. Se um grupo inteiro desaparecer, verifique o espaço para o grupo inteiro incluindo articulações. Uma posição de reserva pode ser insuficiente.

<a id="la-posa-dei-moduli"></a>
### Posicionamento de módulos

em **Posicionamento de módulos**Compare as alinhamentos em uma área automática trapezoidal. com **Alineados**, a escolha inicial, as linhas compartilham uma rede cuja origem favorece o número de módulos. Verifique as colunas ao longo do bordo diagonal. com **Desplazados meio módulo** Uma linha pode ganhar espaço ao mudar metade de um módulo em relação ao seu vizinho. com **Livre**Cada linha usa sua própria faixa e pode ficar mais longe do que o pico. Compare os fins de linha e continuidade de acesso, bem como o total.

Um subcampo mais antigo marcado **Tal como guardado** Mantenha seu arranjo até que você mude o modo. Verifique manualmente posições esquecidas, que permanecem excluídas onde a nova rede repete um módulo. Se a alinhamento não estiver disponível, verifique as linhas manual antes de decidir se desligar novamente.

<a id="potenza-richiesta"></a>
#### Potência solicitada

Set **Potência solicitada** em kWp para aproximar-se de um alvo, o resultado que pode exceder. Por exemplo, 45 kWp dividido por 475 W por módulo dá cerca de 94.7. Com espaço suficiente e posições únicas, os módulos 95 dão o valor mais próximo, redondo para 45.13 kWp. Um leite favorece o valor mais baixo. Para um projeto rigoroso, verifique o resultado e reduza o objetivo se necessário. Zero usa o espaço disponível.

Escolha onde tirar as linhas. Comece no almoço ou arrinde para manter o lado oposto claro. A opção menos sombra compara grupos contaguais, permitindo uma última linha parcial e favorecendo a frente em um pedaço. Estima sombras de obstáculos na janela de design e no mesmo dia estendidas por duas horas em ambos os extremos. Veja o ano em **Produção**. As tabelas e módulos em uma única posição permanecem juntos. As omissões manuais não contam. Se falta de espaço, leia a capacidade máxima e o defeito.

<a id="distanze-e-margini"></a>
### Espaçamentos e margens

Abrir **Espaçamentos e margens** Identificar os pontos finais da distância a mudar. Os valores iniciais comuns são 2 cm entre módulos, 2 cm entre linhas de flush, 0.5 m do limiar da área e 0.3 m entre tabelas. Verifique os valores de sub-campo reais como os defeitos de projeto podem diferir. Se o perfil aplica estrias ou corredores adicionais, revisão [Bombeiros italianos](#prevenzione-incendi) antes de reduzir a margem.

<a id="dal-bordo-dellarea"></a>
#### Da borda da área

**Da borda da área** Reserve espaço dentro do poligono usável. **A partir da cumeeira** referência ao limite do telhado. Para sub-campos adjacentes, verifique a fronteira interna e a distância das ondas separadamente. Se você trazer módulos diretamente, a linha de saída segue a rede e a margem interna não tem efeito. Se o recorte do perímetro consuma a área, verifique a forma e as unidades antes de mudar a restrição.

<a id="tra-le-file"></a>
#### Entre fileiras

A montanha de Flush **Entre fileiras** É a diferença entre as linhas sucessivas. Distinguir-o da articulação entre módulos na mesma mesa. Nas linhas manual, os intervalos de módulo e linha podem mover os módulos selecionados ou todos os módulos se nenhum deles não for selecionado. Verifique a seleção antes de confirmar. Margens e divisões de tabela aplicam-se a novas linhas ou em relaios, dependendo do tipo de saída.

<a id="passo-delle-file"></a>
### Passo entre filas

Para linhas individuais de topo ou de terreno, leia a distância entre os pontos correspondentes nas linhas sucessivas na seção. O Pitch inclui profundidade projetada e uma franja clara. com **A partir do sol** A diferença depende da orientação, da ascensão e da [Dia e horas](#giorno-e-ore-del-sottocampo). com **Inclinação dada**Entre no espaço de design. Se for menor que a profundidade, o intervalo calculado parará em zero. Compare o real e o pedido.

com **Relação de cobertura do solo** (GCR), o programa divide a dimensão da mesa ao longo da faixa, incluindo as lacunas, pela relação especificada. O valor inicial é 0.5. Verifique o ângulo limite após cada mudança. Evite derivar essa relação dividindo a área total do módulo por toda a área do site, que inclui estradas e exclusões.

<a id="fuori-dalle-ombre-degli-ostacoli"></a>
### Fora das sombras dos obstáculos

Com um banco de chimneys para o sul, registar o número inicial e permitir **Fora das sombras dos obstáculos** em uma área automática. Compare a lacuna criada por trás das camadas para a janela de design e o número de módulos perdidos. Em linhas manuais, leia os avisos e ajuste as posições afetadas. Se **Verificações** sugere o filtro, comparar energia anual com e sem esses módulos também. Uma perda de percentagem menor pode coincidir com uma energia total menor.

<a id="le-esclusioni"></a>
## As exclusões

com **Zona de exclusão** (X), rastrear uma luz de nuvem, ventura de fumo, abertura, máquina ou rota de acesso. Escolha o tipo em propriedades e coloque uma limpeza extra da saída. Para um passeio de frio sem partes elevadas, verifique que a altura é zero. Para um chimney entrar a altura medida acima do telhado. As altitudes indicadas por tipo são indicativas. Verifique a faixa clara no plano e a sólida em 3D. A rastrear uma linha de saída ampliada e adicionar a mesma clearance novamente, sem necessidade, reduz a área usável.

Para um duque suspenso entrar no topo como **Altura** e o subsequente como **Altura de base**tanto em relação ao telhado quanto ao chão. O DHA identifica o obstáculo levantado. A luz pode passar abaixo enquanto a impressão de pé permanece excluída do layout. Se a base alcançar ou exceder o topo, o sólido desaparece e não lança sombra. Corrigir os níveis antes de interpretar o mapa.

<a id="oggetti-puntuali-e-lineari"></a>
### Objetos individuais e lineares

Para representar uma linha de árvores ou uma fenda, aberta **Apresentação de objetos 3D...** e o Escolha o tipo e veja em propriedades se contribui para a sombra. com **Escolher e colocar**Clique no plano ou no telhado ou no plano 3D. Cada clique no plano coloca uma cópia. Fim com o Esc. Defina as dimensões de altura, coroa ou corpo e rotação usando os campos disponíveis. Uma pessoa dá escala à cena e não tira sombra calculada. Para um edifício vizinho com várias alturas, modelar seus corpos reais e telhados em vez disso.

Para árvores regularmente espalhadas escolher **Ao longo de uma linha**e Set **Passo** e considerar **Girar ao longo da linha**. Clique no início e no fim e veja a última instância. Para um cluster irregular escolher **Pequeno grupo**e Set **Raio** e **Variação** Clique no seu centro. Onde as posições individuais foram analisadas, coloque-as um por um. Fendas, hedges e caminhos seguem a linha desenhada. Clique em cada mudança de direção e conclua o caminho. Verifique a espessura e a sombra de cada segmento, especialmente nos cantos. Se o acesso também deve permanecer claro, verifique a área reservada no layout e desenhe qualquer exclusão perdida sem duplicar o volume de sombra.

<a id="leggere-la-mappa-di-irraggiamento"></a>
### Leia o mapa do sol

Para distinguir a sombra de chimney da da do edifício vizinho, definir uma data e hora nos controlos solares e observar a sombra se move através do telhado. Abra o calendário a partir da data e ajuste o relógio local ou jogue o dia de amanhecer ao pôr do sol. Paro quando a sombra chega ao limiar do interesse. Voltar ao dia de design seleciona o meio-dia solar para a janela geral. Verifique qualquer janela sub-campo individual. Depois, permitindo **Mapa solar** e) de **Vista** ou **Análise** em **Modelação** e **Instalação**. Leia a lenda compartilhada para o plano e 3D. Caminhar sobre o mesmo teto ou localização do módulo e comparar a perda de obstáculos, a radiação anual e as horas de sol para o dia selecionado. As unidades mudam com a quantidade.

Após uma edição, o mapa anterior pode permanecer deslumbrado até que o novo resultado chegue. Aguarde antes de mover uma linha. Uma superfície esquecida por falta de memória não pode ser tratada como livre de perda. Se uma área aparecer clipe apenas em 3D, desligue a caixa de seção. Desligue o mapa para recuperar o [Cores de string](2-impianto.md#sulla-pianta). A perda de radiação local e a perda de corrente elétrica são avaliadas em diferentes fases.
