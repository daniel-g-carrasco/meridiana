<a id="laboratori"></a>
# Oficina de projeto

**Um cliente envia um desenho. O que você deve criar primeiro?** O ponto de partida aqui pode ser uma pesquisa medida, uma seção de telhado, uma imagem, um modelo federado ou um registro elétrico. A decisão muda mesmo se o cliente sempre perguntar a mesma pergunta, “Quantos módulos serão adequados?”.

O que `Esempi` A pasta na edição ilustrada contém projetos de formação independentes. Abra uma cópia com **Arquivo > Abre**, salve sob um nome diferente e trabalhe nessa cópia. Alternativamente, reconstrua-se das dimensões e compare as junções descritas aqui. Os arquivos são reservados, com tempo sintético incorporado e sem permissões de rede. Lugares, equipamentos, cargas e distâncias servem o exercício. As ilustrações são apenas exemplos de treinamento.

**Método de trabalho.** Primeiro, escreva um critério de rejeição. Por exemplo, uma alternativa é incomparável se perder um obstáculo ou usar uma carga menor. Verifique duas dicas independentes após cada operação, como o número e a última linha realmente tirada. Nos casos 01 a 06 e 09 o intermediário entregue é o apoio ou a colocação. O leitor escolhe o design elétrico. Casos 07, 08 e 10 incluem circuitos para inspeção crítica.

<a id="caso-01"></a>
## 01 · Jardim de Artes, três zonas em um telhado de forma U

**Breve** O operador quer o máximo de módulos possível. A equipe de manutenção precisa de acesso ao equipamento. A torre de escada no jardim sobe acima do telhado. Mascar o jardim com uma exclusão em um rectangulo deixaria uma superfície fictiosa no modelo. Abrir `01.mer` e verificar o vazio entre as duas asas.

**1 · Construa o volume.** Em Modelação, escolha Construção de um modelo e a forma U. Entre 36 × 25 m, uma profundidade de base de 11 m e 9 m asas. Use o canto sul-oeste como referência local. Escolha um telhado plano em 8 m com um parapete 0.50 m. A cortina remove 18 × 14 = 252 m² de uma extensão 900 m². A área do telhado é 648 m². Uma leitura de 900 indica o rectangulo de limite.

**2 · elevada e extensão separada.** De (14, 11) construir uma torre de 6 × 6 m escada, 13 m de altura do chão. Busque um passo de 5 m em seção. Na esquina ocidental encontra o volume de 4 × 3 m cuja base está 1.10 m acima do telhado e cuja própria altura é 1.20 m. Sua margem superior é de 10.30 m acima do chão. Se ele começa no telhado, o vazio está faltando. Verifique a exclusão de colocação sob um objeto levantado separadamente.

**3 · Desenho de três sub-campos.** A começa em (1, 1) e mede 34 × 9 m. B e C começam em (1, 12) e (28, 12), cada um 7 × 12 m. Mantenha o 3 × 2 m vent em (5, 4) e o 2 × 4 m chimney em (21, 3) em A. Mantenha a isola entre os campos em ambas as alternativas. Teste o layout em uma asas antes de estender a opção para todos os três.

**4 · Mudança de montante.** Em variante `S 15°` Leia os módulos 46, 5 e 15. Switch para `E–W 10°` Repita por zona. Os números são 56, 10 e 18. Em 450 W por módulo o total aumenta de 29.70 para 37.80 kWp, um ganho de 8.10 kWp. Apenas alguns lugares duplicam a conta na aça B. Descubra quais pares sobreviveram ao redor do equipamento levantado.

**5 · desafia a proposta.** Verifique o mapa em ambas asas no mesmo intervalo. Compare como cinco módulos isolados podem ser feitos com dez posições em direções opostas. Pergunte onde os cabos funcionam e quem serve a unidade levantada. Se a resposta exige mover a torre de escada, economize uma nova revisão. As variantes compartilham a geometria de construção.

<a id="caso-02"></a>
## 02 · Ateliers de porto, três telhados de uma seção

**Breve** A pesquisa mostra um workshop em gabula, uma loja de mono-pitch e um prédio hipped mais alto. em `02.mer` Eles medem 32 × 18, 15 × 18 e 9 × 10 m. As águas estão em 7, 9 e 14 m. Veja primeiro o pequeno edifício sul. Ele afeta seus vizinhos apesar de não ter módulos.

**De rectangular para ridículo.** Use um rectangulo de três cliques com o seu primeiro lado ao longo da longa eia. Escolha um telhado de tubo, entre 25° e inspire os fins de tubo. Na seção cruzada, a metade horizontal é de 9 m. A elevação esperada é de 11.20 m, adicionando 9 vezes o tangente de 25° a 7. Se o rega correr paralelo ao lado curto, corrigir os extremos antes da colocação.

**Distinguir os sistemas de montagem.** O primeiro pico carrega 41 módulos de flush-mount. Os outros 50 são integrados. Conversar ambas as assunções de construção com o designer de telhado. A diferença de nove módulos sozinho não pode medir a vantagem de qualquer método, uma vez que o primeiro pó contém também um vent e chimney. Para uma comparação controlada, duplicar a variante e mudar a montagem no mesmo pico.

**Avaliação de Cross-check.** Encontre 60 módulos do terceiro campo na loja 16°. Em uma cópia, baixe temporariamente o edifício hipped, regenere o mapa durante o mesmo período e veja qual área muda. Se não houver alterações, verifique o período, a direção do sol e a localização do volume. Restaura a altura da pesquisa antes de economizar.

<a id="caso-03"></a>
## 03 · Escola, saída irregular e linhas desenhadas à mão

**Breve** Você receberá um plano com uma escala de impressão não confiável e duas dimensões de verificação. A linha de saída em metros é (0,0), (24,0), (24,9), (17,9), (17,15), (0,15). Cerca do primeiro ponto. Trabalhe vertex por vertex desta vez. Uma forma L que é menor ou maior do que a imagem subjacente é um alerta precoce.

**Começando com uma imagem local.** Importar do menu de fundo. Calibração usando os dois extremos do lado longo de 24 m. Com Medir, repare imediatamente a profundidade de 15 m e 7 m de volta em diferentes direções. Se apenas o primeiro lado concorda, procure a distorção de escaneamento ou perspectiva. Mantenha as dimensões analisadas e solicite uma base corrigida antes de derivar outras distâncias.

**Construa a interrupção.** em `03.mer` O telhado está em 6 m e o parâmetro é 0.35 m alto. O equipamento ocupa 4 × 2 m a partir de (10, 6). O subcampo A corre de (1, 1) para (16, 14). Com 12° de montanha encurrada, desenha três linhas do oeste para o leste. O primeiro vai de (2, 2) para (15, 2), o segundo de (2, 6) para (9, 6) e o terceiro de (2, 10) para (15, 10).

**Verificação .** Há 28 lugares, onze mais seis mais onze. Verifique se a lacuna enfrenta o equipamento. Teste uma linha média mais longa, inspire o alerta e volte à longitude anterior. Tente colocar automaticamente uma variante e identificar o acesso perdido se você aceitar cada posição disponível.

<a id="caso-04"></a>
## 04 · Duas ilhas de estacionamento, estrutura e módulos

**Breve** O proprietário mostra duas linhas opostas de estacionamentos e uma linha diagonal separada. O mesmo módulo é solicitado em ambos os alinhamentos. em `04.mer` Olhe da parte abaixo. O espaço aberto debaixo dos telhados revela como o suporte funciona. Um edifício fechado com um telhado de parede introduziria paredes ausentes do parque de carros.

**Estrutura em primeiro lugar.** Em Modeling, uma canópia com oito espaços por linha e duas linhas, 2.70 m clearance, 8° slope e 12° rotação. Colocar o segundo 30 m horizontalmente da origem, com seis espaços, uma linha e rotação de -18°. A fumaça de inspecção termina em plano e o lado baixo abaixo na seção. O designer estrutural ainda precisa avaliar os apoios e as fundações.

**E depois o array.** Em Plano, selecione Modulos em uma canopa... do menu de objetos. Use módulos de retrato, 0.02 m gap, 0.20 m overhang e 0.10 m edge allowance. Busque três superfícies, com 34 lugares em cada um dos campos da primeira ilha e 26 no outro. Se há apenas dois sub-campos, primeiro verifique o número de linhas de estacionamento na estrutura.

**Decisão .** Verifique as sombras da sala de esportes em ambas as ilhas. Destaque o fim da linha mais próxima e siga-o em diferentes momentos. Para rotar toda a ilha, edite a estrutura em uma revisão separada. Verifique a rota de cabo para a outra ilha antes de propor uma entrada compartilhada.

<a id="caso-05"></a>
## 05 · Médicos, distribuídos tabelas de terra

**Breve** Um isolamento separa dois grupos, com uma pequena parcela para o noroeste. As origens da pesquisa são (0, 0), (27, 0) e (58, 29). O primeiro check-in `05.mer` A ausência de edifícios. Buscar um telhado para apoiar uma mesa já introduziria uma referência desnecessária.

**da reconstrução.** Use tabelas de terreno fixas com dois módulos em cima e oito ao longo, no cenário. Introduza 18° tilt, 6 m pitch e 0.90 m clearance. Repita a mesa quatro, três e duas vezes. Cada mesa tem 16 lugares. Verifique 64 + 48 + 32 = 144 módulos. Onde os nomes se repitam, selecione a série na árvore e veja qual é destacada no plano.

**Avaliação de Cross-check.** Métre o pico entre os cantos correspondentes de linhas sucessivas. A diferença clara entre os lados altos e baixos é menor. Em uma cópia, a ponta aumenta enquanto mantém a linha contada constante. Verifique se a última linha chega ao iselo. Para manter um limite em vez de uma tabela, desenhe a área disponível e estude a montagem de solo dentro daquele poligão. Mantenha a orientação constante.

<a id="caso-06"></a>
## 06 · Campus, quarenta edifícios a partir de IFC

**Breve** O coordenador BIM fornece um modelo rotado. Colocar o plano, identificar os suportes e devolver um desenho que se desloca corretamente. Mantenha a entrada `06.ifc` separado de `06.mer`O estado depois da leitura. Carregar ambos no mesmo documento pode duplicar o contexto.

**A entrada controlada.** Em um novo projeto, escolha Importar um modelo IFC. Verifique a origem, unidades e orientação antes de confirmar. O arquivo leva um 30° verdadeiro norte. Na referência de formação, a origem importada é colocada em (330, −170) m. Adicionar outra rotação manual à que já foi lida mudaria a exposição e alinhamento. Use a cópia preparada para reproduzir um check numérico.

**Verificação de amostra.** O modelo inicial tem dez grupos de quatro edifícios. Procure um telhado plano, um mono-pico, um gabel e uma cova em cada grupo. São 40 corpos e 120 obstáculos. Nos primeiros e últimos grupos, selecione uma unidade de planta, chimney e vent. Verifique se suas bases estão nos telhados pretendidos na seção. Um total correto pode coexistir com um suporte errado.

**Procura em batches.** Selecione um campo, isolá-lo em 3D e desenhe uma primeira área de colocação dentro dele. Verifique o avião antes de encher. Se o apoio importado for fragmentado, analisar a elevação e a deslizamento em vários pontos. Use um avião auxiliar apenas quando os pontos realmente pertencem a uma superfície que pode ser representada como um avião. Se você tem uma placa interna em vez de um telhado, revise a seleção.

**Voltar em volta.** Exportar o plano para a DXF uma vez em coordenadas locais e uma vez no quadro importado. Reabre os dois arquivos. Compare distâncias e coordenadas separadamente para duas vertices distantes. Uma distância correta com uma origem mudada sugere uma falha de quadro. Se as distâncias diferem por um fator de mil, verifique as unidades antes de editar as vertices. - Recorda o quadro exigido pelo destinatário.

<a id="caso-07"></a>
## 07 · hub de distribuição, 104 cordas e uma questão de setor

**Breve** Os instaladores trabalham em quatro armazéns separados. A equipe do site precisa identificar circuitos mesmo em impressões monocromas. em `07.mer` Cada telhado contém 468 módulos, valorados em 450 W. O site tem módulos 1,872, 842.40 kWp nominal, 104 cordas de 18 e onze unidades de treinamento com dez entradas cada. Os produtos e combinações são sintéticos e requerem verificação elétrica independente.

**Comece com a exceção.** Na última unidade de busca para quatro ocupados e seis entradas livres. Compare o total com 11 × 10 − 104. Agora, vamos à fronteira entre o primeiro e o segundo edifício. Cada telhado tem 26 fios. O inversor que toma circuitos de 21 a 30 recebe módulos de dois edifícios. rastrear as rotas antes de aceitar essa atribuição. A única mesa de energia não pode revelar a necessidade de atravessar um jardim.

**A prova do assunto.** Peça um DXF com as cordas. Encontre `FV-S100` no modelo CAD e corresponde a sua etiqueta ao registo. Desligue a sua camada em uma cópia. Inspire o caminho para as marcas de esquerda, girar a camada para trás e rastreá-la para o gráfico. Mude a cor de uma linha próxima no grupo. A identificação por rótulo deve permanecer possível quando as cores se repitam.

Para impressão, inspeça a visão geral primeiro, depois o setor atravessa uma fronteira sub-campo. Separe o número local do total. Siga quaisquer folhas de continuação. Mete uma dimensão conhecida no espaço de modelo e veja a escala indicada no layout. Mantenha o problema se o último callout não for distinguido no papel.

<a id="caso-08"></a>
## 08 · Mercado, opondo-se a pistas em um único circuito

**Breve** Um projeto de fio existente parece completo. Abrir `08.mer`Inspira o telhado rotado por 17° e identifica os pares leste-oeste. Em um plano, rastreia uma linha de doze módulos. O designer anterior foi ao longo de seis módulos de um lado e para trás ao longo de seis no outro. Recordar a mudança de exposição mesmo quando o caminho físico é curto.

**Número por tipo de rota.** Seis linhas de doze e três de seis dão 90 módulos. Siga um curto circuito através da distância entre os pares adjacentes. Verifique os valores elétricos e as condições de temperatura separadamente para ambos os comprimentos. Em um novo grupo de variantes por exposição, então recai entradas, comprimentos e módulos de esquerda. Se um módulo for deixado, descobre-o na comparação.

**Resultados de referência.** Com as conexões originais e o tempo sintético, o motor retorna aproximadamente 52,621.49 kWh em 40.50 kWp. Repare após a mudança, mantenha o mesmo ano e carregue o perfil. A energia pode estar disponível mesmo quando um circuito precisa de revisão. Leia os cheques de entrada antes de propõe-o.

<a id="caso-09"></a>
## 09 · Mãe de espinhar, reconstruir telhados de palma com placas livres

**Breve** O plano é um rectangulo de 42 × 24 m. A seção mostra três dentes de 8 m. Um único pico de 24 m preservaria a pegada projetada, mas produziria a altura final errada. em `09.mer` Verifique o perfil de um lado curto com a caixa de seção.

**Construção .** Começando com o envelope, então define três placas livres de 42 m de largura. As margens inferiores estão nos ordinados 0, 8 e 16 m. Repararar cada pista a 7 m com 16° tilt. O aumento por dente é de aproximadamente 2.29 m. Se a segunda pista começa em 9.29 m você tem levado sobre o topo da primeira. Veja também qual o seu nome escolhido como o eave.

**Avaliação de layout.** Em cada plano desenhar um campo de 40 × 6 m montado em flechas retorna um metro na projeção. A, B e C possuem 66 módulos. No lado ocidental, o arquivo está mais alto do que o milho. Inspeccione as sombras de cada dente para o próximo, depois o efeito do edifício vizinho. Se o desenho antigo é esquemático, peça a seção de vidro e junção antes de representá-lo como um volume opaco.

<a id="caso-10"></a>
## 10 · Biblioteca, o mesmo consumo anual e dois horários de abertura

**Breve** O operador planeja abrir mais tarde. O consumo permanecerá próximo a 35 MWh, mas quanto de eletricidade ainda será comprado? Abrir `10.mer`. A carga inicial do escritório é uma estimativa. Os dois arquivos de importação representam cenários de ocupação projetados para isolar o efeito do tempo.

**De pesquisa a string.** A biblioteca mede 18 × 14 m, com 7 m de ondas e um campo de 18°. Há uma torre ao sul-oeste. No rectangulo usável de (1, 1) a (17, 13) localizam quatro linhas de dez. Eles começam com os ordinados 1.4, 4.4, 7.4 e 10.4 m. Comece 2 m da esquerda e termina em 13.7 m. Quando o último começou a 11 m, o programa rejeitou dez módulos fora do campo. Reposite a linha e preserve a margem.

**Antes da computação.** Os módulos de 450 W fornecem 18 kWp. Sobre o ficticio `LAB-20` Encontre duas entradas com uma linha de vinte módulos cada. Verifique as rotas do telhado e leia as mensagens relacionadas. Em Pressão de Produção Compute, espere para a conclusão e verifique o sinal de fonte. O tempo sintético dá 24,760.59 kWh por ano. Se você baixou um ano diferente, recupere o arquivo original.

**Duas cópias separadas.** Consumo de importação `10-A-UTC.csv` em kWh. Os tempos são locais com despesas UTC explícitas, incluindo mudanças de poupança de luz do dia. Há intervalos 8,760, oito em 8 kWh de 08:00 para 16:00 e seis em 2 kWh em um dia comum. O dia de verificação é de 96 kWh. Salve o caso A e reiniciar o original para `10-B-UTC.csv`. A carga mais alta varia de 16:00 a 24:00. Variantes dentro do mesmo projeto compartilham consumo.

**Balanço sem armazenamento ou capas de exportação.** Em A o programa dá 19,739.43 kWh de auto-consumo direto, 5,021.16 exportado e 15,300.57 importado. B dá 9,032.70 auto-consumidos, 15,727.89 exportados e 26,007.30 importados. Sempre adicione consumo e importações para recuperar 35,040 kWh. Aumentar o consumo e as exportações para recuperar a produção. Permitir a rotina somente após ambos os controlos.

**Testes de rejeição.** Os arquivos mais curtos `10-A.csv` e `10-B.csv` Simular um portal com 24 colunas fixas por dia para um ano diferente sem uma taxa UTC. As somas iniciais correspondem aos arquivos principais. As importações e alinhamentos com o ano de referência, em vez disso, dão 34,994 e 35,066 kWh. Verifique o calendário, o tempo civil e os intervalos perdidos primeiro. Nunca ajuste a eficiência do módulo para reparar uma carga total.

**Decisão para apresentar.** A mudança de tempo varia em torno de 10,707 kWh de uso direto para intercâmbios de rede. Antes de atribuir um valor econômico para armazenamento, verifique alguns dias para o excedente disponível e a demanda subsequente. Prepare os dois relatórios usando a mesma estrutura e identifique a curva selecionada na primeira página.

<a id="caso-11"></a>
## 11 · De geometria para uma decisão, de volta ao jardim

**O cliente retorna.** Os dezoito módulos adicionais do caso 01 reduzem as compras à rede? Para ler a produção de `01.mer` Apenas deu zero para ambos os placementos no exercício. O desenho contém módulos, mas não tem fio. Abrir `11.mer` Verifique a configuração antes de comparar as variantes.

**restrições comuns.** Ambos usam a unidade de treinamento de seis entradas `LAB-36`. Na variante sul, veja quatro circuitos com 16, 15, 15 e 20 módulos. Traça o quarto, combinando cinco na aia B com quinze na C. Na variante leste-oeste encontram três circuitos de quatorze por exposição, seis no total. Cada entrada permanece em uma única orientação. As rotas atuais entre asas, tensão e limites atuais e compatibilidade do produto devem ser estabelecidas antes de tratar a solução como possível.

**Fixar a base de comparação.** Importar `10-A-UTC.csv` do caso anterior em uma cópia. Ambas as variantes compartilham. Deixe o armazenamento fora e a exportação sem restrições. Compute as duas alternativas, veja o tempo sintético e grava tanto a produção quanto a energia usadas no local. Só então comparar as diferenças.

**A produção.** O layout sul de 29.70 kWp produz 39,568.93 kWh. O layout 37.80 kWp leste-oeste produz 43,759.74 kWh. O aumento é em torno de 4,191 kWh. Dividindo pela capacidade instalada dá aproximadamente 1,332 e 1,158 kWh/kWp. Uma decisão baseada em rendimento total difere de uma baseada em rendimento por kWp.

**Evitar compras.** Com carga A, as importações caem de 12,799.51 para 12,710.32 kWh. A redução adicional é de cerca de 89 kWh por ano. Quase toda a geração extra é exportada. Repita em outra cópia com `10-B-UTC.csv`. As importações caíram de 24,563.81 para 23,950.49 kWh, cerca de 613 kWh menos. Estado que o perfil você usou. Estas diferenças são específicas para essas entradas.

**apresentando a decisão.** Prepare ambos os planos, marque a rota para verificar entre B e C e coloque os balanços lado a lado. Se o objetivo é cortar compras durante o dia de abertura, peça o custo total de oitenta posições adicionais, fios e quaisquer adaptações. Antes de decidir, avaliar o valor de exportação, um possível caixão de exportação e armazenamento. Um fator em um momento.

<a id="verbale"></a>
## Um exercício final sem orientação passo a passo

Voltar ao campus no caso 06. Escolha um edifício de cabelo, um teto plano com um obstáculo dominante e um terceiro edifício mais longe. Documenta a medição utilizada para verificar cada modelo. Crie uma variante de alta cobertura e outra com acesso mais amplo e cordas mais uniformes. Rejeitar uma proposta usando uma visão, um cheque e um valor horário para explicar por que.

Subscreva uma cópia reaberta, uma assunção de declaração PDF, um DXF verificado em dois pontos e uma série horária reconciliada com o equilíbrio. Peça a um colega para localizar o módulo que fez você mudar sua decisão. Se eles precisam ligar para encontrá-lo, pelo menos uma referência cruzada está faltando.
