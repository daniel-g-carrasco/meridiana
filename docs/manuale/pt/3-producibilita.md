<a id="3-producibilità"></a>
# 3. Produção

Um piso de telhado não bloqueado, um telhado plano com linhas encolhidas e uma canopa ao lado de um edifício podem ter a mesma potência estimada. Eles diferem em quando recebem luz solar, como suas células estão correndo e como as sombras se movem através das cadeias. Para explicar uma diferença na produção, mantenha uma variante de base e mude uma condição ao mesmo tempo.

Abrir **Produção** com Ctrl+3. Nas propriedades, a revisão dos arredores por orientação, arrefecimento, inversores e perdas. Verifique o tempo e selecione **Calcular** Ou pressione F5. Siga o progresso na barra de status. Depois de concluir, verifique o resumo calculado da planta e **Fonte**. Se um editador faz os resultados obsoletos, qualquer figura ainda visível descreve o curso anterior. Se um erro ocorrer, leia os detalhes e resolva a causa antes de registrá-los.

<a id="collegamento-dei-moduli"></a>
## Modulo de conexão

Comece com o número abaixo **Arrasão**. Para cada orientação, compare o número de módulos, kWp, tilt e azimuth com o layout. Dois placas de telhado podem dar duas contribuições separadas. Um layout oriental-oeste em um telhado pode fazer o mesmo. Se você esperou duas direções e só vê uma, consulte o layout e a orientação em **Instalação** antes de alterar os coeficientes de perda.

Em seguida, compare módulos conectados com módulos colocados. Somente módulos em uma corrente conectados a uma entrada de um inversor presente no design geram energia. Sem módulos colocados, não há arredores para computar. Com módulos colocados, mas nenhum conectado, a produção é zero. A comparação PVGIS também leva em conta as conexões. Um módulo fora de uma corrente permanece no plano, contribui para a capacidade de DC instalada e pode lançar uma sombra.

Se você adicionar uma linha além de uma luz de telhado, escolha **Ir à instalação** e localizar os módulos não conectados. Verifique o inversor e a entrada, complete as faixas se a configuração o permitir ou redireça a conexão afetada. Revisão **Verificações** Pressione o F5. Se a capacidade permanecer a mesma enquanto o módulo conectado conta e o kWh aumenta, você trouxe parte do layout existente para o serviço. Recorde quaisquer módulos que deixam deliberadamente desconectados.

<a id="il-meteo-del-sito"></a>
## O tempo do site

Hover Over **Fonte** acima dos resultados. Leia a origem e a duração e, para um EPW, a estação e a distância. Distinguir o tempo selecionado para a próxima corrida da fonte anexada às figuras no display. Veja também o último em **Balanço e economia**Em **Consumo** Quando a demanda é estimada pela produção, em **Instalação** para as condições derivadas do ano e na lenda do mapa. Identificar o tempo sintético explicitamente.

Um ano típico combina a radiação solar horária, temperatura e vento e pode reunir meses de anos diferentes. Use-o para comparar os desenhos com base no mesmo tempo. Explique uma leitura de um metro para um mês passado particular também exigiria que o tempo desse mês e as condições operacionais reais. Uma discrepância com um ano típico só não pode estabelecer uma culpa.

<a id="pvgis"></a>
### PVGIS

Verifique a localização do mapa e a elevação disponível primeiro. Com permissão autorizada, a Meridiana pode já ter solicitado os dados. Escolher **Do PVGIS** para atualizarem. O serviço do Centro Comum de Pesquisa da Comissão Europeia fornece o ano típico e, separadamente, o perfil horizontal distante. Para estes dois conjuntos de dados, o programa tenta a versão 5.3 e, se necessário, 6 beta.

Se o ano chega, mas o horizonte não faz, o tempo pode ainda ser usável. Em uma valha, verifique especificamente a fonte do horizonte antes de avaliar a produção da manhã cedo. Um tick permite o uso do perfil disponível. Não pode reconstruir a armadilha por si só. Abrir **Detalhes** na barra de status para distinguir manutenção, problemas de conexão e dados perdidos. Usar **Tentar novamente** Quando o serviço for novamente disponível.

Um ano válido para o site permanece disponível se uma atualização falhar. Os dados adquiridos permanecem no cache e são incluídos quando você salvar o projeto, permitindo a re-calculagem offline em outro computador. Se você mover o site, verifique se novos dados foram obtidos. O programa não reutiliza o tempo do local antigo para o novo ponto. sob **Arquivo > Configurações > Privacidade** Você pode desativar o acesso à rede por causa do tempo.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Escolher uma estação e importar um EPW

Para um telhado industrial na costa, comparar estação e local de exposição ao vento, elevação e distância do mar. Uma estação próxima em uma linha de barco pode ser menos representativa do que uma estação mais distante na mesma costa. Manter a razão e uma revisão com o tempo anterior. O tempo pertence ao site compartilhado, então uma nova variante só não pode separar os dois conjuntos de dados.

Escolher **De EPW…** Selecione o arquivo local. A importação suporta a undo e funciona sem permissão de rede. Requer um período horário completo de janeiro a dezembro, com linhas de dados 8,760 em ordem de calendário. Se rejeitado, verifique o título, frequência, valores perdidos e dias adicionais. Obtenha um arquivo consistente sem preencher lacunas com zero. Verifique a estação, a distância e o período após F5 e novamente no relatório. Se os anos de origem faltam, mantenha essa qualificação no que é entregue.

O horizonte permanece separado do EPW. Em zonas de tempo fracionário, um intervalo de produção pode ultrapassar duas horas de consumo. Se 2 kWh espaços porções iguais de cada, o equilíbrio aloca 1 kWh a cada hora, assumindo constante média de energia dentro do intervalo. Compare intervalos no mesmo tempo ao verificar o registo.

<a id="gestire-la-riserva-onebuilding"></a>
### Avaliação do Fallback do OneBuilding

em **Novo projeto** ou site **Propriedades**Possível **OneBuilding** Para permitir um Fallback EPW. A opção começa. Um projeto confidencial também requer permissão para o PVGIS. A desatividade do tempo online nas configurações de privacidade mantém ambos os serviços desligados.

Quando o PVGIS não consegue fornecer o ano e o site não tem dados usáveis, o programa busca o catálogo europeu local para a estação mais próxima dentro de 30 km. Este raio é um programa de seleção de estações. A pesquisa usa coordenadas precisas no computador. Solicitar o arquivo de climate.onebuilding.org revela a área da estação. Se não estiver disponível estação adequada, use um EPW local verificado.

Com o tempo de queda em uso e permissões ativadas, o programa verifica PVGIS novamente em reabertura e a cada 30 minutos. **Manter EPW** Conserva os números. **Usar PVGIS** O ano muda e começa a reescalculagem. **Desfazer** Recuperar os dados anteriores. Revise a escolha com **Do PVGIS**. Um EPW manualmente importado não desencadeia verificações periódicas.

<a id="interpretare-il-secondo-parere"></a>
### Interpretação da segunda opinião

Quando disponível, **PVGIS, segunda opinião** Apresenta o resultado PVcalc ao lado da simulação. Leia o período mostrado na tela, a tecnologia crystSi2025 e a média 2005-2023 do banco de dados SARAH3. A comparação usa seu próprio modelo e agregar perdas. O médio multi-ano pode diferir do ano típico mesmo com geometria idêntica. Uma resposta de comparação ausente não reduz a simulação local.

Se a Meridiana dá 10,500 kWh contra 10,000 kWh, a diferença relativa ao PVGIS é +5%. Usar **Meses** para localizar isso. Uma discrepância de inverno para um armazém por trás de um edifício alto sugere verificar a sombra em ângulos baixos do sol. Uma diferença uniforme exige que você verifica a capacidade conectada e as suposições de perda primeiro. Teste estes guias alterando uma entrada ao mesmo tempo na cópia de comparação.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## As sombras e o mapa do sol

Use a vista 3D para identificar o objeto que tira a sombra, o mapa para localizar seu efeito no plano relevante e o cálculo anual para quantificar a consequência elétrica. Em uma terraço de teto com uma cobertura de escadas, primeiro verifique se o volume realmente projetou acima do nível do teto. Uma exclusão sem altura pode manter os módulos claros sem representar o volume que intercepta a luz solar.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Depois de um dia e ler os voos

Na barra solar da vista 3D, abra o calendário a partir da data, escolha o dia e mova o slider de tempo para o início da mudança. Leia o horário do site. Comece a reprodução, parando quando a sombra chega à primeira linha e comparando manhã e tarde. Repita no inverno e no verão do mesmo ponto de vista. Se o sol está abaixo do horizonte, muda o tempo. Antes de corrigir uma sombra em um lado inesperado, verifique o norte, localização do local e orientação do modelo importado.

No plano ou em 3D, chame-se **Ver mapa do Sol** com o I. Aguarde a previsão e depois o resultado detalhado. Se a lenda diz **por atualizar**, deixe o processamento terminar ou verificar o tempo antes de ler os valores. sob **Cor**Escolha **Telhados** para estudar as superfícies disponíveis antes da colocação ou **Módulos** para avaliar a real layout. Se ainda não houver módulos colocados, volte para o telhado.

em **Automático** modo, onde os módulos se afastam do teto, o mapa anual de radiação dá prioridade ao plano do módulo. Para comparar um layout de flush com um balastado, leia o avião, unidade e fonte na lenda e passe em todos os mesmos locais. As cores semelhantes em diferentes escalas podem representar valores diferentes.

Em um modelo IFC com um pico irregular, alguns módulos podem se sentar em um plano de suporte auxiliar. Na seção, verifique a elevação central e a inclinação relativa ao teto importado. Se o mapa do módulo mostra uma faixa de sombra que você não pode identificar no telhado, verifique qual aeronave a sombra atravessa e em que altura. Corrigir a geometria de referência em uma revisão e comparar os mesmos módulos com o tempo e conexões inalteradas.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Escolher o que comparar

sob **Mostrar**Escolha **Perda %** a isolar o efeito dos obstáculos relativos ao mesmo ponto sem o seu efeito. Se um local receber 1,000 kWh/m² e receber 900, a perda é 10%. Não aplique esse 10% para a saída de toda a linha. Switch para **kWh/m²** Compare a energia solar anual em cada avião. Um campo ligeiramente sombrado ainda pode receber menos energia do que um melhor orientado.

com **Horas de sol**, escolha 21 de dezembro, 21 de junho ou a referência equinox de 20 de março. Compare o limiar ao lado do parapete com o centro do campo. A duração do acesso solar descreve a obstrução geométrica no dia escolhido. Duas horas de baixo sol não fornecem a mesma energia que duas horas perto de meia-noite. Volte à radiação anual e recompense a variante antes de fazer uma escolha final.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separação de horizonte, obstáculo e sombra de linha

em **Perdas** Confira as configurações para **Sombreamento do horizonte distante** e **Sombreamento dos obstáculos da cena**. Em uma variante de diagnóstico, desligue apenas a última, recompute e grava a diferença de kWh. Restaura-o antes de testar o horizonte. O primeiro teste cobre objetos como parâmetros, estruturas de telhado e edifícios vizinhos, o segundo o perfil de terreno distante. As rochas ainda podem sombar-se uns com os obstáculos da cena desativados.

Para as linhas montadas em terreno, comparar duas placas com o mesmo modelo de inclinação e módulo. Verifique se o espaço mais amplo custa uma linha inteira. Em um telhado leste-oeste, inspecciona ambas as orientações em tempos opostos do dia. Para uma canopa cruzada diagonalmente por uma sombra da torre, compare dois layouts de corrente com os mesmos módulos. A área sombria pode permanecer idêntica enquanto a perda elétrica muda. Verifique sempre que as conexões revisadas são feitas.

<a id="i-risultati"></a>
## Os resultados

Leia as quatro principais figuras juntos. Ao comparar dois layouts no mesmo edifício, também registar os módulos conectados, o conjunto de dados do tempo, as perdas e a potência AC. Isso separa um rendimento maior por kWp do efeito de instalar mais módulos.

<a id="energia-allanno"></a>
### Energia por ano

A tela mostra energia típica anual de AC em kWh no metro após perdas simuladas. Esse é o ponto de partida para o equilíbrio. As vendas ainda dependem de demanda, armazenamento e limites de exportação. em **Meses**Verifique se as energias mensais adicionam até o total dentro do roteiro. **Dia típico** Em vez disso, mostra a potência média por hora e mês. Uma curva de manhã superior pode explicar a preferência de uma panela para o campo de frente leste.

<a id="producibilità-specifica"></a>
### Produção específica

Divida a energia anual pelo valor de kWp. Com 12,000 kWh e 10 kWp você obtém 1,200 kWh/kWp. Uma variante 9 kWp que produz 11,250 kWh atinge 1,250 kWh/kWp mas fornece 750 kWh menos por ano. Se você ampliou a linha de espaço, comparar a energia total e o consumo de si antes de escolher a segunda opção.

<a id="indice-di-prestazione"></a>
### Performance Ratio

PR compara o rendimento específico com a energia solar incidente no módulo de avião, pesado pela capacidade de array. Com 1,200 kWh/kWp e 1,500 kWh/m² no avião em uma referência de 1 kW/m², a relação é 0.80 ou 80%. Para várias orientações, use a figura pesada em **Como é calculado**. Os dados de estação horizontal ou um único valor do telhado daria denominadores diferentes.

<a id="potenza"></a>
### Potência

Leia o módulo kWp sob condições de teste padrão (STC), o inversor AC kW e a relação DC/AC. Com 10 kWp em 8 kW AC a relação é 1.25. Para quantificar o clipping, procure perda de sobrecarga e dados de inversor individuais. Uma média mensal redonda por uma hora dada pode esconder as poucas horas quando um inversor se saturar enquanto outro corre abaixo da capacidade.

<a id="leggere-e-conservare-un-grafico"></a>
### Leia e economize um mapa

Passar por uma barra, ponto ou célula para ler sua categoria, série e valor. Com várias séries, clique em uma entrada de lenda para escondê-la e clique novamente para restaurá-la. No tab compartilhado, o cabeçalho se muda de **Gráfico** Para **Tabela** Para ler valores lado a lado e copiar as linhas selecionadas. Verifique se as colunas representam energia, média ou percentagens antes de adicioná-las.

Em curvas longas, como **Duração** em Consumo, use a roda acima do ponto de interesse ou arruma com o botão esquerdo para zoar em uma faixa. Desligue com o botão médio para pan e clique duas vezes ou escolha **Mostrar tudo** para reinstalar a faixa. Em gráficos sem zoom, a roda girar a página.

Para copiar com o teclado, clique no ponto e pressione Ctrl+C. Menu ou Shift+F10 abre o seu menu. Clique em direita e escolha um ponto **Copiar valores** Para um check-spot, **Guardar SVG…** para um desenho de vector ou **Guardar PNG…** Para uma imagem. Verifique o zoom e a série visível primeiro. Reabre a imagem e verifique o título, unidades e faixas antes de colocá-la num relatório externo. Para dados horários completos, utilize o [Registo](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Perdas

Use o **Perdas** gráfico para seguir os passos da luz solar para o metrô. Cada mudança tem a ver com o seu próprio passo. Por exemplo, perder 10% de 100 e depois 10% dos 90 folhas restantes 81. Adicionar os dois por cento incorretamente daria 80. Para explicar uma diferença entre as variantes, encontre o primeiro passo onde os valores se diferenciam.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transposição, reflexão e temperatura

**Modelo de transposição** Perez 1990 é o ponto de partida, Hay e Davies e o modelo isotópico. Compare-os com o mesmo tempo se a radiação difusa é importante quando escolha entre uma fachada de esfregamento e um teto. **Reflectância do solo (albedo)** Começa em 0.20 e é uma fração. Uma mudança de valor mais elevada refletiu a radiação. Não calcula a geração traseira para um módulo bifacial.

Para o reflexo de vidro, verifique se o módulo tem um perfil de Modificador de Ángulo de Incidência (IAM), por exemplo, a partir de um arquivo PAN. Caso contrário, o modelo ASHRAE começa com b0 de 0.05. Antes de atribuir uma discrepância da manhã ao solo, verifique o comportamento em incidência de grãos.

sob **Arrasão**, ajuste o arrefecimento traseiro para cada sub-campo para corresponder ao detalhe da construção. O modelo térmico oferece livre circulação de ar (Uc 29), um duct ventilado por trás dos módulos paralelos do teto (Uc 20) ou um reboque isolado integrado (Uc 15). Para uma canopa aberta e um telhado integrado, comparar as temperaturas celulares durante horas de alta radiação. Uma parte mais isolada dissipa menos calor. Verifique a perda de temperatura e as condições atualizadas na planta.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinguindo perdas elétricas

Siga a sequência da luz que chega às células para a potência DC. O programa separa o efeito do nível de irradiação da temperatura. Um módulo pode receber a mesma radiação anual como outro, mas passa mais tempo em baixa luz. Antes de atribuir a diferença ao tipo de módulo, verifique o comportamento descrito nos passos e quaisquer aproximações relatadas para a folha de dados disponível.

Para um edifício em pé, identifique uma corda cruzada pela sombra da escada superior. A luz perdida e a consequência elétrica para os módulos em série são contribuições separadas. Por padrão, o cálculo aplica o efeito elétrico completo da sombra. Ao avaliar os optimizadores, verifique quais módulos compartilham cada dispositivo e compare a energia líquida após a conversão. Perdas de dispositivos ou cliping subsequente podem absorver parte de um ganho de ascensão.

<a id="impostare-le-perdite-di-esercizio"></a>
### Definição de perdas operacionais

em **Perdas** Comece com os valores indicados no projeto. Uma nova configuração começa com 2% de sol, perda de qualidade de módulo zero e 1% de falha. Uma perda de qualidade é uma vantagem. Documentar cada mudança. Para um depósito potable, comparar duas assunções anuais de sol sem tratar uma leitura após meses de seca como uma média anual confiável.

Manter **Degradação induzida pela luz do folheto de dados do módulo** selecionados para utilizar a perda declarada no primeiro ano ou o 1% de retorno se não estiver presente. Para especificar uma porcentagem, apague a caixa, entre a figura e veja sua origem nos passos de cálculo. Evite contá-lo novamente na degradação anual utilizada para o equilíbrio.

As perdas iniciais de corrente são 1.5% DC em STC e 1% AC em potência AC estimada. São as condições de referência. As perdas anuais dependem da carga horária. Para uma canopa longe da substância, entre estimativas dos cálculos de cabo nas condições correspondentes. A invailidade começa a zero e representa uma redução geral. Para um fechamento planejado de meio-verão, avaliar as horas específicas separadamente.

<a id="come-è-calcolato"></a>
## Como é calculado

Abra a tabela deste nome ou siga o link do painel de ajuda para o passo relevante. Leia a fórmula, explicação, números e unidades, origem de cada entrada, resultado e referência. Distinguir as escolhas de design de padrões, datasets, fontes meteorológicas e quantidades modeladas. Com múltiplas arradas, verifique a orientação que cada passo se refere antes de compará-lo com o total.

Quando um passo inclui um exemplo numérico, identifique a hora ou arrange o relatório e compare os valores substituídos com as quantidades abaixo da fórmula. Clique em direita na expressão e escolha **Copiar fórmula (LaTeX)** para manter sua fonte. Inclua valores, unidades e fontes quando o citando em uma nota de cálculo.

Fim com **O que o modelo não inclui**. Se o design depende da neve, resposta espectral, ganho bipal ou perda transformadora, identifique o que o cálculo realmente cobre e mantenha os cálculos adicionais separados. Para um inversor de múltiplas entradas, verifique os dados disponíveis para cada entrada antes de estender um resultado geral para MPPTs individuais. Especifique qualquer aproximação que possa afetar a escolha no entregue.
