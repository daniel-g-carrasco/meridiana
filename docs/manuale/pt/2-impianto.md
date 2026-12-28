<a id="2-impianto"></a>
# 2. Instalação

em **Instalação**Comece com os módulos que realmente estão disponíveis. Para uma escola com um teto principal, um ginásio em frente a uma direção diferente e uma canopa, primeiro verifique cada um. [Sub-campo](1-modello.md#il-sottocampo). Em seguida, selecione os componentes, atribua as cordas às entradas e inspeça as conexões no plano. Uma mudança na layout de linha pode deixar os módulos desconectados mesmo quando o total kWp corresponde ao alvo.

Distinguir um módulo fora de uma fila de uma fila sem uma entrada. No primeiro caso, o módulo não tem lugar em uma sequência de conexão. Na segunda, a sequência existe e você pode recuperá-la atribuindo um destino. Resolva os dois antes de calcular. **Um módulo desligado não contribui para a produção**Embora ele possa levar espaço e tirar sombra. Mantenha uma variante com o fio original para avaliar o efeito das mudanças.

<a id="il-pannello-di-destra"></a>
## O painel à direita

Impressão Ctrl+2. Leia o resumo para a potência de pico instalada com módulos e contas de corrente, potência AC com contas de inversor e relação DC/AC com entradas usadas. Selecione um sub-campo e, em seguida, uma faixa. A lista identifica o objeto atual. Em uma janela estreita, a figura de seleção pode substituir uma figura geral. Coloque a coluna para os detalhes. Se um alerta de desconectamento aparecer, note tanto o número quanto a potência afetada. A energia de calcular requer um resultado de cálculo.

Abrir **Módulos**, **Inversor** ou **Armazenamento** de acordo com o valor a ser editado. Clique novamente no título para quebrar a seção. em **Módulos**, com nenhum sub-campo selecionado, você está definindo o **Implantação por defeito**. Para corrigir uma placa de telhado existente, clique em sua área e confira o nome antes de mudar o módulo ou a orientação. Para adicionar uma linha de um produto diferente ao lado, use **Fileira numa nova área** Como descrito em [Roi por mão](1-modello.md#le-file-a-mano).

<a id="quote-nella-scheda-moduli"></a>
### Dimensões no painel de módulos

Compare o plano típico e a seção. A linha inferior no plano corresponde à linha esquerda na seção. Arraste ponto de baixa, começando nos lados opostos da caverna para pares leste-oeste. Uma única linha aparece em si mesma. Para muitas linhas, o gráfico mostra um par para explicar sua relação. Leia o número geral no sub-campo.

Caminhar sobre uma dimensão para destacar o seu espaço. Verifique as marcas finais mesmo quando a figura está sentada em uma linha de extensão. Clique em uma dimensão editável, digite na unidade exibida e pressione Enter. O SC mantém o valor anterior. Os números de fogo são resultados. Para aumentar uma clara lacuna mostrada como resultado, edite o parâmetro de controle, por exemplo [paso entre filas](1-modello.md#passo-delle-file). Veja a nova secção e a pegada.

<a id="prodotti-del-progetto-e-dei-sottocampi"></a>
### Projetos e produtos sub-fondo

em **Produtos**Use o **Módulo**, **Inversor** ou **Bateria** A Roi. Digite uma marca, parte da designação ou uma classificação de potência e escolha o resultado completo. Se dois modelos diferem apenas por um sufixo, abra a folha de dados antes de decidir. Para um módulo verificar comprimento, largura e potência também. Duas classes na mesma família podem dar a mesma rede com diferentes tensões e correntes.

Para substituir os painéis escolares enquanto mantém os painéis de canopy, selecione primeiro o sub-campo de canopy e atribua explicitamente o seu produto. Mude o módulo do projeto. Sub-campos definidos para **Como o projeto** Siga a nova escolha. Um modelo explicitamente atribuído permanece punhado mesmo que temporariamente coincida com o modelo geral. Verifique os primeiros e últimos módulos em cada superfície após as atualizações de layout. Se a mudança atingir muitas áreas, pressione Ctrl+Z, examine quais áreas seguem o projeto e repita.

Em que o **Inversor** Verifique o tick antes de procurar. Identifica o modelo a ser substituído. Para unidades mais idênticas, alterar a quantidade. Para adicionar uma unidade diferente, escolha **Adicionar um modelo**. **Mais um modelo** A lista de produtos selecionados e seus produtos. A ideia é mudar os fabricantes. Verifique se a primeira unidade permanece listada e que a energia AC corresponde às unidades pretendidas. Adicionar uma unidade não atribui cordas a ela.

O que **Bateria** A quantidade conta os sistemas em paralelo. Abrir **Armazenamento** e verificar a combinação de AC com um converter independente ou a combinação de DC com um inversor híbrido. Para o DC coupling, verifique o modelo do inversor e os limites de bateria declarados. Se a configuração for inexistente, leia o item que impede a aplicação e corrigir o componente ou número de sistemas. Verifique o resumo após aplicar a configuração e continue a [consumo](4-consumi.md) Avaliação do uso de armazenamento.

<a id="il-catalogo-dei-prodotti"></a>
## O Catálogo de Produto

Abrir **Catálogo de produtos…** E mantenha a janela ao lado do plano. Escolha a tab de tipo do produto antes de pesquisar. Para investigar uma substituição para um módulo interrompido, siga estas etapas.

1. Verifique o mercado inicial e os filtros de status. Um modelo anterior pode faltar quando limitado aos produtos atuais para a Europa. Mostre todos os produtos e procure a designação exata. Remova palavras desnecessárias, pois os termos de pesquisa devem corresponder.
2. Expande a família e veja **Classes de potência**. O valor pré-seletado pode ser uma classe média. Escolha o que está no documento. Se uma classe não tem dados essenciais, leia por que não está disponível. Se um filtro de faixa devolver menos produtos do que o esperado, remova o limite e veja valores desconhecidos.
3. Selecione por quantidade relevante e selecione candidatos. Usar **Comparar** Para ver até quatro produtos de lado para lado. Verifique as dimensões primeiro, depois as tensões, as correntes, os coeficientes de temperatura e as referências de folha de dados. Um campo vazio não pode estabelecer equações.
4. Voltar ao produto e classe necessários. **Usar** A bateria ou o módulo e **Adicionar** Insira o inversor. Verifique o resultado na linha e painel relevantes. Para um optimizador, abra o catálogo do inversor pretendido para avaliar a compatibilidade no contexto.

<a id="schede-personali-e-importazione-da-pvsyst"></a>
### Registos pessoais e importação de PVsyst

Para uma unidade não listada aberta **Novo produto…** sob o tipo certo. O editor distingue módulos, inversores, microinverters, optimizadores e baterias. Comece com o fabricante e modelo exato. Recorde a fonte e revisão do ficheiro de dados. Entre valores nas unidades indicadas. Se uma folha cobre vários tamanhos, siga a mesma coluna ao longo e verifique as notas de pé para exceções. A única categoria de catálogo não garante o suporte de cálculo para cada arquitetura.

Se você tiver a folha de dados, deixá-la na área designada ou use **Escolher a ficha técnica…**. A leitura prepara campos para revisão. Verifique a página e confie nas entradas extraídas, especialmente onde uma célula de mesa expande vários modelos. Corrigir dados inconsistentes e deixar limites opcionais não documentados desconhecidos. Se uma entrada de cálculo essencial for ausente, parar e obter a folha apropriada.

Para um arquivo componente escolher **Importar do PVsyst…**. Usar `.PAN` Para um módulo e `.OND` para um inversor. Compare o nome e importa notas antes de aceitar o produto. Ao importar para o editor pessoal, você pode corrigir os campos antes de salvar. Para o site e as variantes, siga o [Projeto PVsyst](1-modello.md#riprendere-un-progetto-pvsyst) procedimento .

Verifique o destino no catálogo pessoal. Para um duplicado, primeiro verifique a designação e revisão da entrada existente. **Guardar e utilizar** registar o produto e aplicá-lo no contexto originário. Verifique a listagem pessoal e a escolha do projeto separadamente. O projeto mantém uma cópia dos dados que utilizou. Para adotar uma folha revisada, verifique o produto atribuído e repita a layout e verificações de fio.

<a id="leggere-i-dati-degli-ingressi"></a>
### Leia os dados de entrada

Considere um inversor com vários pares de conectores atribuídos ao mesmo MPPT. Use a folha de dados para identificar os rastreadores independentes, os conectores compartilhados por cada rastreador e os limites que se aplicam em agregado. No editor, distinguem pares de entrada DC, cordas por MPPT, corrente máxima por entrada, limite de tracker e limite geral. Regista a fonte dos limites e quaisquer condições declaradas com base no número de linhas paralelas.

Um conector de reserva no mesmo tracker não fornece um segundo ponto de operação independente. As correntes compartilham a tensão operacional e as suas correntes adicionam. Se o documento fornece apenas um máximo geral, não o proporcione arbitrariamente através dos tracker. Verifique as correntes de curvas curtas e a janela MPPT separadamente da corrente operacional e da tensão máxima DC. Resolva as alertas de dados desconhecidas mesmo quando o diagrama de fio estiver completo.

<a id="dimensionare-gli-inverter"></a>
## Avaliação dos inversor

Verifique o perfil aplicado ao site. **Padrão** Não fornece medidas elétricas automáticas ou sugestões de corrente automática. Utilizar dados de equipamento declarados e [Manual de desenho](#disegnare-una-stringa-a-mano). Quando a pesquisa estiver disponível, complete o layout para uma nova planta e espere para contas atualizadas. em **Inversor**e Set **Relação CC/CA desejada**A relação de potência do módulo para a potência do inversor nominal. Compare-o com o atual índice no resumo. A edição do valor muda o objetivo da pesquisa. As unidades existentes permanecem em local, para que você possa comparar os dois valores.

1. Abrir **Escolher os inversores automaticamente…**. Encontre o fabricante e verifique se os seus registros disponíveis suportam o tamanho. A estrela adiciona o make aos favoritos. Se não aparecerem candidatos, verifique o filtro e a disponibilidade de limites elétricos.
2. Verifique se a pesquisa cobre toda a planta ou apenas módulos desconectados. Ao re-recipitar toda a planta, permite a substituição de unidades e cordas. Confirme a preparação e siga a pesquisa na barra de emprego. Se cancelar ou editar o projeto durante a pesquisa, a proposta obsoleta é descartada.
3. Inspetor **Inversores dimensionados** e **Outras propostas válidas** quando disponível. Compare quantidades, modelos e a relação por unidade. No interior da faixa de relação alvo, a pesquisa favorece menos inversores, depois menos modelos e proximidade à relação. Para escolher uma alternativa **Usar isto** e recusa a atribuição. Use Ctrl+Z para recuperar a configuração anterior se necessário.

A solução completa procura uma solução para cada módulo. A relação só pode sugerir uma unidade com energia suficiente, mas poucos rastreadores para o ginásio e os dois canopes. Se não for encontrada nenhuma combinação, verifique se o problema se refere a possíveis comprimentos, entradas físicas, correntes ou dados faltantes. Um tempo ou limite de busca não estabelece impossibilidade elétrica. Mantenha a solução inicial e investigue as restrições relatadas. Se o programa repetidamente parar inesperadamente durante uma pesquisa, note o passo e mensagem para **Ajuda > Relatar um problema ...**.

Se a mudança do objetivo colocar a configuração fora da banda, **Redimensionar os inversores** Aparece em Com um fabricante de tamanhos registado, o comando pode reiniciar a pesquisa diretamente. Caso contrário, abre o diálogo de seleção. Após o cálculo anual, inspecciona a clipa para cada unidade. A capacidade não utilizada no inversor de ginásio não pode recuperar a energia clipada no inversor escolar.

<a id="ampliare-un-impianto-già-collegato"></a>
### A extensão de uma planta de fio

Para adicionar uma aranha sem revirar as cordas existentes, primeiro verifique se os únicos módulos fora das cordas são os destinados. Clique em direita no plano **Instalação** E escolher **singular": "Propor inversores e strings para os módulos em nenhuma string", "plural": "Propor inversores e strings para os módulos em nenhuma string"**. Verifique o número na caixa dedicada. Para restringir a busca aos favoritos, o elegível faz. Se não houver nenhum tipo de preparação preferida, limpe a restrição e ajuste a seleção.

Leia como foram utilizadas entradas de reserva em unidades existentes e quais unidades foram adicionadas. Nesta busca **Parar a pesquisa** A melhor proposta encontrada até agora, se disponível. **Cancelar** abandonar a busca. Compare pelo menos uma linha existente antes e depois e recai os módulos livres restantes. Para utilizar apenas os inversores instalados, comece com [Completar as strings](#le-stringhe-sono-tue).

<a id="schede-degli-inverter-e-numerazione"></a>
### Cartões de inversor e Número

Escolha um inversor de sua cartão ou do **Strings** O Seletor Escolher uma das suas cordas também traz o foco no painel. Os cartões compactos mostram número, nome, potência, string e utilizados-input contas e um símbolo de estado. Clique no título para expandir ou quebrar. Cartões com erros permanecem abertos. A expansão é uma configuração de visualização e não é registrada como dados de projeto elétrico.

Para unidades idênticas, renomear cada uma com o F2 ou o menu do cartão e verificar **Ficha técnica…**. Tire o número pela manuseia de entrada para a linha de inserção, ou focar o cartão e pressionar Alt+Up ou Alt+Down repetidamente. Cada movimento pode ser inútil. As cordas seguem sua unidade e o primeiro número em seus nomes muda. Depois de reordenar, ajuste os nomes antes de comparar uma impressão antiga com o projeto.

<a id="tre-viste-delle-stringhe-e-degli-mppt"></a>
### Três visões de cordas e MPPTs

em **Strings**, selecione a unidade e abra o menu de visualização. A escolha de visão é lembrada. Ao mudar as vistas, verifique qual inversor é exibido e siga a mesma linha por nome. Um nome como `1.3.2` identifica o número de sequência de inversor, entrada e string na entrada, nessa ordem.

- **Entradas como cartões**. Para distribuir as cadeias entre os rastreadores, leia cada título de cartão, o símbolo do pior estado e as conexões abaixo. Uma entrada não utilizada é marcada gratuitamente. Um sinal mais aparece onde há espaço para outra linha. Se não estiver presente, inspire a capacidade e os limites antes de escolher outro MPPT. Clique no símbolo de estado para abrir o check correspondente quando disponível.
- **Diagrama unifilar em miniatura**. Cada linha representa uma entrada. As barras usam as cores do plano e suas longitudes representam os cálculos de módulos. Para as linhas paralelas, procure longitudes desiguais, clique em cada barra e compare os números. Clique duas vezes para redir ou clique direito para o menu. Comece uma linha em uma caixa de entrada livre. O gráfico não mostra comprimentos de cabo.
- **Tabela**. Para encontrar exceções em toda a lista, compare as cordas, módulos, Uoc, Umpp e estado. Escreva horizontalmente se a coluna de estado estiver fora de vista. Selecione a linha para detalhes e clique duas vezes apenas para redescobrir. O resumo dá o número de cordas e os módulos fora deles.

em **String escolhida**Inspeccionar as quantidades elétricas contra seus limites nas barras, em seguida, o destino e a rota. Para uma barra próxima a um check limite que condição produziu o valor. Se uma entrada ainda mostra um alarme depois de uma linha ser corrigida, abra as faixas paralelas e leia o check combinado.

<a id="le-stringhe-sono-tue"></a>
## As cadeias são suas

Um novo layout, mudança de módulo ou um inversor adicional não instrui o programa a reiniciar a ligação. As cadeias salvas permanecem o ponto de partida. Mesmo em projetos que predam o formato 14, as cadeias propostas anteriormente são mantidas à abertura sem marcar uma mudança. Distinguir uma opção de tamanho que inclui conexões de simplesmente adicionar um produto de catálogo.

No uso do painel **String automaticamente…** para procurar uma nova distribuição em torno de inversores disponíveis. Na história de edição, você pode identificar a mudança por **Proporcionar as strings** seguido pelo caminho. Com a substituição ativada, as cordas em alcance são reconstruídas. Para manter as conexões usadas **Completar as strings** do menu de engrenagem automática na barra de ferramentas. A pesquisa considera módulos livres e capacidade restante, incluindo qualquer espaço para as linhas paralelas compatíveis. Se todos os módulos selecionados forem feitos, não há nada a completar.

Uma pesquisa concluída pode deixar alguns módulos livres se as entradas forem insuficientes. Veja o restante na mesa e no plano. Uma pesquisa não concluída ou uma superada por um edit deixa o fio anterior em lugar. Para limpar todos os fios deliberadamente, escolha **Eliminar todas as strings** Leia a confirmação. O layout permanece intact. Ctrl+Z restaura as conexões.

<a id="delimitare-la-proposta"></a>
### Definição do âmbito da proposta

Abrir **String automaticamente…**. Verificar **Sobre o quê** e **Strings existentes** Antes de pressionar **String**. Com módulos livres, o diálogo já pode sugerir apenas a conclusão. Você pode selecionar módulos no plano enquanto o diálogo está aberto. Para trabalhar no ginásio, selecione seus módulos e veja **Módulos selecionados**. Com a substituição ativada, uma linha que atravessa a seleção pode ser afetada em pleno. Verifique os módulos fora da seleção também.

Para revisar as faixas de uma unidade, abra o seu menu e escolha **Adicionar string a este inversor…**. Confirmar o alcance antes da substituição. Para especificar um destino futuro, selecione a área no plano e em **Subcampo seleccionado** Set **Inversor da proposta** e opcionalmente **Entrada da proposta**. A seleção automática deixa a atribuição aberta. Se uma tarefa explícita levar a uma entrada inadequada, corrigir antes de tentar novamente. Para alterar um uso de string existente **Mover para…**.

sob **Faces da cobertura**especificar se a rota pode continuar em outra face do mesmo edifício. Inicialmente, separamos um rosto não obstruccionado de um sombrado por uma sala de plantas. Para avaliar uma continuação, revisite as notificações sobre diferentes exposições. Com os optimizadores, o modo de um rosto permite a continuação quando necessário. A proximidade em si só não pode estabelecer compatibilidade.

<a id="scegliere-il-percorso-delle-stringhe"></a>
### Escolha o caminho de linha

sob **Trajecto das strings**Começando pela geometria. Deixar **Módulos em série** em **sugerido** para ver uma solução derivada das entradas. Para compará-lo com uma extensão de design, entre o número e veja os restos e limites novamente. As configurações propostas afetam novas conexões. Verifique o caminho resultante para cada estratégia.

- **Através e de volta entre as fileiras** Ele segue uma linha e volta ao longo da próxima. Tente onde um chimney interrompe uma linha e a próxima linha pode completar o curso. Verifique onde a conexão muda de linha.
- **Uma fileira por string** Mantenha cada sequência em uma linha. Uma longa linha pode manter várias cadeias completas. Se a divisão deixa um restante, inspire os módulos livres nos extremos e compare uma diferença de comprimento.
- **Em U sobre duas fileiras** Corra metade da linha ao longo de uma linha e volta ao longo do outro. Para trazer os dois extremos ao mesmo lado, comparar as linhas adjacentes de comprimento semelhante e uma série igual. Uma linha única é feita separadamente. Verifique os módulos de excesso se uma linha for mais curta.
- **Uma fileira por MPPT** A meta é coletar as cordas de uma linha na mesma entrada. Quando a sombra varia entre as linhas, compare a atribuição do tracker no gráfico. Se uma linha requer muito ligações paralelas, consulte a divisão ou unidade.

<a id="condizioni-delle-verifiche"></a>
### Condições das verificações

Abrir **Condições das verificações** E entrar **Temperatura mínima do local** dos dados do design. Verifique o valor de início para a localização. Profiles que fornecem condições de design os usam antes do cálculo anual. com **Padrão** Alguns dados podem estar faltando neste momento. Depois, inspeccione os detalhes da linha para identificar extremos de temperatura celular tomados do ano e valores ainda especificamente definidos. Mantenha as mesmas condições quando comparar duas configurações e verifique se os resultados estão atuais.

Para uma linha de bandeira, aberta **String escolhida** e comparar os seguintes valores em vez com a folha de dados do componente e a fonte em [Verificações](verifiche.md).

1. **Tensão de circuito aberto**. Compare Uoc com o inversor e o módulo maxima. Se excessivo, verifica o modelo e a série de contas. Tente redistribuir módulos em linhas mais curtas e recuar a tensão quente.
2. **Intervalo MPPT**. Compare os dois extremos de Umpp. Uma corda cortada para atender ao limite de frio pode agora cair abaixo da janela quando quente. Se a duração não satisfaz ambas as condições, avaliar uma entrada alternativa devidamente avaliada ou outro modelo.
3. **Caminhos e cordas paralelas**. Verifique as correntes operacionais e de currículo curto separadamente para a entrada, MPPT e unidade onde disponível. Um alarme que aparece somente após uma segunda conexão pode afetar a soma ou um limite condicional. Mova uma linha para um rastreador independente e veja a fonte e o destino.
4. **Compatibilidade e proteção**. Leia notas sobre comprimentos, orientações, proteção de fios paralelos e limites do fabricante. A falta de informação requer verificação contra o componente real. Um tick confirma apenas os cheques realizados com os dados disponíveis.

<a id="disegnare-una-stringa-a-mano"></a>
## Desenho de uma linha por mão

Para rodar em torno de uma luz de nuvem entre linhas desiguais, zoom na área. em **Instalação** As cadeias já estão visíveis. Em outras fases com um plano de utilização **Strings na planta** e a W. Identificar o inversor e a entrada em **Entradas como cartões**. Se a unidade estiver faltando, adicione-a primeiro do catálogo.

1. Pressione o sinal de entrada para definir o destino. **Desenhar uma string** Na barra de ferramentas, reutiliza a entrada da linha selecionada ou procura a primeira entrada gratuita no inversor ativo, que cai de volta à primeira entrada listada. Verifique o cartão destacado antes do primeiro módulo.
2. Clique no primeiro módulo e siga a ordem de conexão. Em corridas regulares, percorre os centros de painéis. Use cliques individuais perto da abertura. Verifique os números de sequência, o último módulo destacado e a contagem contra o ramo de entrada. Investiga um salto inesperado antes de continuar.
3. Se um módulo pertence a outra linha, a mensagem o identifica. Para transferir intencionalmente, clique em Shift. Depois de confirmar, verifique também a linha original, pois agora pode ser muito curta. Você não pode incluir o mesmo módulo duas vezes na sequência.
4. Backspace remove o último módulo. Entre ou clique duas vezes termina a rota, enquanto Esc descartará o projeto. Durante a elaboração do menu de contexto, **Encerra a linha**, **Retornar o último módulo** e **Levante a linha**. Após a alteração, o Ctrl+Z restaura a ligação anterior.

<a id="ridisegnare-invertire-o-cambiare-ingresso"></a>
### Redirecionar, reverter ou alterar a entrada

Se a rota for correta, mas corre na direção errada, clique em direita na barra ou diagrama e escolha o reverso. Verifique qual módulo carrega o primeiro número. Para alterar o início, o fim ou uma seção média, selecione **Recriar** em **String escolhida** Ou duplo clique na barra no painel. rastrear todos os módulos para manter na ordem pretendida, escapando qualquer para sair. Pressione Esc para sair inalterado. Confirmando uma redraque vazia pode remover a linha.

Para corrigir apenas o destino, use **Mover para…** Escolha a unidade e a entrada. Siga o novo nome no plano e verifique se você criou uma conexão paralela. Para excluir uma rota, selecione a linha na lista e pressione Remover ou use o comando do cartão. Com foco em módulos selecionados no plano, o Delete pode remover painéis do layout. Se assim for, desligue imediatamente e repita do painel.

<a id="togliere-una-macchina-conservando-i-percorsi"></a>
### Remover uma unidade enquanto manteve as rotas

Quando substituir uma unidade enquanto manter a ordem de série, distinguir **Remover da instalação** de **Esvaziar as suas strings** No menu do inversor. O primeiro remove a unidade e deixa as suas correntes sem uma entrada. O segundo mantém a unidade e limpa as suas cadeias. Depois de remover a unidade sozinho, selecione cada linha não atribuída e atribua-a à nova unidade. Verifique os números de unidades como os posteriores inversores podem ter sido renumbrados.

Para trabalhar no plano, escolha **Eliminar uma string**, **Eliminar um inversor** ou **Eliminar um inversor e as suas strings**. Verifique o ponto em um módulo ligado à unidade pretendida e clique nesse módulo. O último comando também afeta as outras cordas da unidade. Pressione o Esc para sair. Um módulo fora de uma corrente não tem a conexão necessária para identificar um inversor. Para uma fila sem entrada, apaga a própria fila ou recupere-a do painel.

<a id="confrontare-collegamenti-importati"></a>
### Comparação de conexões importadas

Para revisar uma atribuição MPPT diferente recebida no formato JSON, abra a variante fonte na variante salvo `.mer` O projeto utilizado para **Ficheiro > Exportação da variante PV (JSON) ...**. Escolher **Ficheiro > Importação de conexões PV (JSON) ...**. Verifique a cobertura da proposta na previsão e revisite as alterações de entrada separadamente das mudanças de ordem de série. As linhas mantêm seus próprios módulos. Para mudar a associação de string, trabalhe no desenho.

Se a revisão for diferente, a proposta é incompleta ou há conflitos, pare e veja a variante exportada e o perfil utilizado. Não edite os identificadores para forçar um jogo. Quando a comparação permite que você proceda, escolha **Guardar a cópia do projeto…** e um novo nome. Reabre a cópia e verifique a linha alterada no diagrama e no plano.

<a id="ottimizzatori-singoli-doppi-e-parziali"></a>
### Optimização única, dual e parcial

Abrir **Optimizadores…** no cartão de unidade e verificar o modelo proposto, componentes compatíveis e **Ficha técnica…**. Configura os módulos máximos por optimizador se oferecido. O modelo determina se um casal está conectado em série ou paralelo. Verifique as limitações de entrada, de produção e de potência, os conteúdos do dispositivo e as condições específicas do inversor. Se você voltar à proposta do programa, verifique qual produto ele selecionou para o módulo.

Para uma linha interrompida por uma abertura, abra o menu de uma linha otimizada e escolha **Módulos em cada optimizador…**. Começando com **Um módulo cada** Ou, quando permitido, **Casos em ordem de string**. Um tick se une a que modula para o anterior. Limpe o teclado no primeiro painel após a abertura se ele deve iniciar um novo grupo. Verifique o dispositivo e module os totals, depois pressione **Aplicar**. Se o número permitido for ultrapassado, divida o grupo excedente. Recolha os grupos físicos retidos após reverter uma fila ou remover um módulo.

Dois módulos em um optimizador compartilham seu MPPT. Verifique o modelo, a orientação e o teto de ambos. Para otimização parcial, selecione módulos no plano e clique direito para adicionar ou remover otimizadores ou limitar-os a módulos somados por obstáculos. Verifique as dicas para identificar painéis fixados. Se a combinação requer software do fabricante, falta de dados ou utiliza uma arquitetura não suportada, parem no check disponível. Para os modelos SolarEdge suportados, o cálculo considera limites horários documentados. Não reproduza firmware proprietário.

<a id="sulla-pianta"></a>
## No plano

Caminhar sobre um módulo no plano ou em 3D. Leia o make, modelo, potência em Wp, sub-campo, posição de string, inversor e entrada. Para um módulo não conectado, procure seu identificador e **Fora de uma string**. Com a visibilidade de fios, inspecção de módulos marcados por uma fronteira vermelha. Se a barra de entrada identifica uma linha, mas não uma unidade, procure **Sem uma entrada** no painel antes de tentar completar.

A cor distingue as cordas próximas, mesmo em linhas adjacentes. Remover uma linha preserva as outras cores. Siga o nome perto do primeiro módulo e seu líder para a localização. Um tecido verde indica um resultado correto, um triângulo amarelo chama para revisão e um símbolo vermelho indica um erro como tensão fora da janela ou uma entrada ausente. A etiqueta segue a direção da linha enquanto o símbolo permanece em direção direta. Os nomes de sobrecarregamento desaparecem quando o zoom é feito. Zoom ou use o teclado. O número de circuitos é expandido para múltiplos dígitos em **Verificações** também .

Selecione a linha para enfatizá-la e leia a sua ordem. Os módulos vizinhos têm um link direto. Um arco de arco identifica um salto mesmo durante o desenho. Siga os números antes e depois do arco para distinguir um escape deliberado de uma omissão. Com os optimizadores, verifique também os links entre os dispositivos. A rota mostra a sequência elétrica. As longitudes atuais, as mudanças no nível e a polaridade terminal requerem verificação separada.

Antes de se mudar para [Produção](3-producibilita.md)Compare módulos instalados e conectados, verifica unidades sem fios e resolve entradas faltantes. Após o cálculo, revise as correntes mais perto de seus limites e clipe em cada inversor. O total anual combina contribuições de unidades individuais e pode mascarar carga desigual.
