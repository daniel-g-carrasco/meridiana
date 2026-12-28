<a id="5-bilancio-ed-economia"></a>
# 5. Balanço e economia

Em um centro de distribuição com barras de carga à frente leste e um armazém à frente oeste, o design de maior valor ainda pode deixar o start-up do transportador da manhã dependente da rede. Começa com uma variante sem armazenamento ou limite de exportação. Computa a produção com o tempo escolhido, veja as mudanças abaixo [Consumo](4-consumi.md) e aberta **Balanço e economia** com Ctrl+5. Após cada mudança, selecione **Calcular** e verifique a variante, fonte e resumo de plantas calculadas antes de comparar os números.

<a id="autoconsumo"></a>
## Autoconsumo

Esta figura responde à pergunta de um produtor. Quanto de toda a energia gerada chega às cargas locais, diretamente ou da bateria? Sem armazenamento, uma hora com 6 kWh de geração e 2 kWh de demanda dá 2 kWh de uso local e 4 kWh de exportação. Se a próxima hora não tiver sol ou armazenamento e requer mais 3 kWh, a rede fornece esses 3 kWh. O consumo de energia em ambos os dias é de 2 em 6, cerca de 33%. Não ter duas semanas de demanda contra a geração esconderia essa troca.

em **Balanço**Começa com a queda mensal da produção. Com armazenamento, o segmento auto-consumido da barra representa o uso direto e **Para a bateria** representando a carga. A porcentagem de tile contam a energia que realmente voltou para cargas, além do uso direto. Adicionar tanto carregamento e descarga como energia útil contaria a mesma energia duas vezes.

<a id="autosufficienza"></a>
## Autossuficiência

Do ponto de vista do usuário, os 2 kWh fornecidos no exemplo cobrem 40% da demanda de 5 kWh. Na segunda **Balanço** desmantelamento, adição de fornecimento direto, descarga da bateria e importações de rede por mês. O valor deve corresponder ao consumo mensal. Se o consumo de si mesmo é alto, mas a auto-suficiência é baixa, examine a expansão para placas de telhado inutilizadas. Se você já exporta pesado e ainda compra energia à noite, tente um perfil de geração posterior ou troque a demanda antes de dimensionar o armazenamento.

em **Ano**Cada coluna representa um dia e cada linha uma hora de energia utilizada no local. Leia áreas de luz e escuro contra a escala do gráfico. Para interpretar um fim de semana lull, comparar o mesmo período em **Consumo > Ano**. Se a demanda por refrigeração continua, mas o suprimento solar desaparece, verifique o registo horário. Se a demanda também diminui, o funcionamento do site é a restrição.

<a id="imporre-un-limite-allo-scambio"></a>
### Definição de um limite de exportação

Em propriedades econômicas, sob **Energia injetada**Distinguindo **sem limite** de zero em **Limite de Exportação**. Zero impede todas as exportações. Entre o limite em kW, recompense e busque o kWh curto nos detalhes. Nas 6 kWh horas acima, sem uma bateria e com um limite de 1 kW, 2 kWh são usados, 1 exportado e 3 cortados. A produção disponível permanece em 6 kWh. Incluir cortamento ao lado dos segmentos de bar para reconciliar o total.

O limite é aplicável após uso e carregamento direto. Se um carro de estacionamento fornecer apenas carregamento semanal, inspeccione os domingos de verão separadamente. Uma bateria já cheia no sábado não pode absorver o excedente indefinidamente. A fase horária suporta uma estimativa de energia. O comportamento transitório e o desempenho do controlador de exportação requerem dados e verificações separados.

<a id="configurare-una-batteria-reale"></a>
### Configurar uma bateria real

em **Plano > Armazém > Configuração**, uso **Escolher bateria…**. Identificar o sistema completo e sua energia usável. Para um retrofit com um converter independente, escolha o acoplador e uma bateria especificada para esse uso. Para a combinação de DC, selecione o inversor híbrido do projeto abaixo **Inversor de armazenamento**. Se a unidade esperada está faltando, verifique os inversores instalados na variante primeiro.

Entre o número de **Completar sistemas de bateria em paralelo**. Dois sistemas com 5 kWh usáveis cada um fornece 10 kWh se o parado permitir. Não introduza o número de módulos internos em um único sistema. Um converter compartilhado pode limitar a potência mesmo quando a capacidade aumenta. A eficiência deve cobrir uma jornada de ciclo total, ou explicitamente especificada sobre essa base na folha de dados ou introduzida pelo designer. A eficiência de descarga só é insuficiente.

Leia o resultado antes de aplicar. Por **Configuração incompatível**Corrigir o par, modelo ou quantidade. Por **Compatibilidade desconhecida**, procurar evidências que cobrem os modelos exatos, mesmo dentro de uma marca. Um par documentado pode ainda faltar limites de tensão, corrente, carga ou descarga ou a quantidade permitida. Se o cálculo parar, forneça dados documentados ou reverte ao caso sem armazenamento. Reassignar a bateria após substituir um inversor híbrido. Usar **Remover armazenamento** para tirar o sistema do design deste diálogo.

Escolher **Aplicar configuração de armazenamento** Verifique o modelo, **Quantos** e custo instalado por kWh usável abaixo **Balanço e Economia > Armazenamento**. Você também pode reabrir o catálogo ou escolher **Sem bateria** Aqui . Se você mudar a quantidade, recuar os limites na planta. Após a computação, comparar a capacidade e a energia fornecida para as cargas no resumo. A capacidade mede quanto você pode armazenar de uma vez. A segunda figura adiciona despesas ao longo do ano.

<a id="controllare-il-ciclo-giornaliero"></a>
### Verificar o ciclo diário

O balanço começa com o armazenamento vazio. Ele cobra por PV excedente e descargas contra demanda residual dentro dos limites de potência e capacidade. Como um check, em um ciclo completo 4 kWh tomados em 90% de eficiência de rotação pode retornar 3.6 kWh dado a demanda e tempo suficientes. Deixe a energia ainda em armazenamento no final do período. Compare casos do mesmo estado inicial e inspire as primeiras horas ativas no registo.

O programa usa a produção de AC e aplica eficiência de rota-trip equivalente uma vez, mesmo com o DC coupling. Não dá crédito para recuperar o clipe de inversor. O resultado não representa arbitragem tarifária, carga de rede de noite ou autonomia de backup. Se o armazenamento contribui pouco, procure primeiro por horas excedentes e depois por demanda de rede subsequente. Uma escola fechada por semanas pode faltar a segunda condição.

<a id="il-primo-anno"></a>
## O primeiro ano

Abrir **Fatura** e comparar as colunas com e sem o sistema mês a mês. O cálculo cobre a componente variável nos preços introduzidos. Evitar a compra de 100 kWh a 0,25 €/kWh permite poupar 25 €. Vender 40 kWh a 0,10 €/kWh no mesmo período rende mais 4 €. Não o retire novamente da coluna com o sistema. Compare as diferenças mensuais e compare com **Ahorro, primeiro ano**permitindo a rotinação.

<a id="simulare-una-comunità-energetica"></a>
### Modelo de uma comunidade energética

Sob o perfil italiano, mantenha uma variante de base e permita **O sistema está numa comunidade (CER)** no outro . Entre a percentagem compartilhada, o preço de zona esperado em €/MWh, TRASE em €/kWh e percentagem de subvenção de capital. Verifique a zona inferida do endereço ou selecione Norte, Centro ou Sul e ilhas explicitamente. em **Como é calculado**Verifique a zona, tarifas e incentivos separadamente das vendas.

Com 1,000 kWh exportado, uma participação de 60% dá 600 kWh de energia compartilhada modelada. A estimativa aplica-se à percentagem das exportações anuais sem reconstruir as importações horárias dos outros membros. Um limite de exportação ou armazenamento pode reduzir essa base. O modelo aplica o preço premium e o componente TRASE à energia compartilhada durante os primeiros vinte anos da análise. A subvenção afeta a ajustamento tarifário e não é automaticamente retirada do investimento. A elegibilidade do documento e a base para as suposições separadamente.

<a id="valore-attuale-netto"></a>
## valor actual neto

sob **Parâmetros financeiros** Defina o termo, taxa de desconto, crescimento do preço da energia, crescimento de custos corrente e degradação do módulo. O perfil italiano começa aos 25 anos, com uma taxa de desconto de 4% e crescimento anual de 2% para ambas as séries. Minus um para a degradação requer o valor da folha de dados. Em caso de ausência, o cálculo utiliza 0.4% por ano. A degradação reduz a produção a partir de dois anos. Mantenha-o separado da degradação inicial induzida pela luz.

No valor presente líquido (NPV), o custo inicial é contado em total. Em 4%, um receito líquido de € 104 por ano a partir de agora vale € 100 hoje. O programa suma os fluxos descontados e deduce o outlay inicial. Um NPV positivo indica um excesso sob as suposições mencionadas. Para testar a dependência do crescimento de preços, duplicar o design e definir o crescimento de preços para zero, deixando tudo o resto inalterado. Verifique a diferença em NPV ao lado da energia em kWh, que deve permanecer inalterado neste teste.

<a id="il-rendimento"></a>
## Retorno

sob **Investimento e custos de exploração** Escolha entre o custo de turnkey por kWp e uma citação total. Um total positivo toma precedencia e é assumido incluir a bateria. Sem um total, tome por exemplo 10 kWp a €1,300/kWp mais 5 usable kWh a €650/kWh. O que **Investimento** A tela deve mostrar €16,250. Com uma citação totalmente inclusiva de €15,000, deve mostrar €15,000. Ao remover o armazenamento, atualize também a quotação total.

No perfil italiano, os custos de execução começam a 20 €/kWp por ano. Inversor substituição defeitos para o ano 12 a €150/kW de energia AC. Configura o ano e o custo da citação, ou use ano zero para excluir o evento. Com 8 kW AC, procura um reposição de € 1,200 no ano escolhido. O opcional **Dedução fiscal durante 10 anos** Divida a percentagem especificada do investimento em dez instalações iguais. Apenas como uma suposição documentada.

em **Ano a ano** Procure um depósito no fluxo líquido de caixa quando o inversor é substituído e para o efeito de descuentos termina. em **Fluxo de caixa**Veja onde o fluxo de caixa cumulativo recupera o investimento. Distinguir o pagamento simples do pagamento descontado nos detalhes. Se a recuperação for fora do período de estudo, relate-a como tal. A extensão da análise muda a suposição econômica.

O que **taxa interna de retorno** É a taxa que faz o NPV zero. Se o programa não puder determinar, inspire os sinais dos fluxos de caixa e use NPV à taxa especificada. **Custo nivelado** Divide o valor atual do investimento, operação e substituição por produção descontada. Cobre toda a geração, incluindo energia que não deslocam compras. Com exportações limitadas, verificar o corte e poupanças reais também.

<a id="prezzi"></a>
## Preços

sob **Energia comprada** Inclua os custos variáveis evitáveis para F1, F2 e F3, incluindo os impostos aplicáveis. Deixe as taxas fixas que permanecem mesmo sem importações. Para um preço frio, o mesmo valor entra três vezes. sob **Energia injetada** Introduza o valor de venda por kWh. Um preço de €100/MWh é €0.10/kWh. Se as vendas inesperadamente dominam NPV, verifique esta conversão primeiro.

Os preços iniciais italianos de €0.25/kWh para compras e €0.10/kWh para vendas são indicativos. Revisão de falhas restantes em **Como é calculado** e **Verificações**. Para um workshop com uma mudança de noite, mude apenas F2 e verifique se a mudança em poupanças reflete o kWh realmente fornecido nessa faixa. Uma descarga da bateria à noite evita compras ao preço da hora de descarga.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## De curvas de tamanho a variantes

Abrir **Tamanho**. Compare o consumo e a auto-suficiência como as mudanças de kWp, depois leia NPV na mesma posição horizontal. A referência marca o design atual. A escala de sujeira geração, poderes avaliados e qualquer citação total proporcional. Ele mantém a configuração de carga e armazenamento. Um segundo teto com um alto parâmetro terá um perfil diferente. Antes de adotar o gráfico máximo, coloque esse teto em uma variante e recompute a sombra.

sob **Armazenamento** Compare a auto-suficiência e NPV contra a capacidade em vez. Estas curvas exploram baterias genéricas com potência em kW igual à metade da sua capacidade em kWh, 90% de eficiência de rotação e o custo de unidade especificado. Para uma citação total, a comparação substitui a bateria original, estimando o seu custo no mesmo preço de unidade. Se a cobertura de placas e NPV cair entre 5 e 10 kWh, verifique o modelo comercial menor e sua potência real.

<a id="confrontare-due-progetti-realizzabili"></a>
### Comparação de dois designs construíveis

Escolher **Variantes > Nova variante deste ...** (Ctrl+Shift+N). Dê nomes claros às opções, como “Oeste Bays Sem armazenamento” e “Oeste Bays Com Armazém”. Você pode reenviar a variante ativa do menu. Escolha o que você deseja editar na barra. Localização, edifícios, obstáculos e consumo são compartilhados. Sub-campos, equipamentos, conexões, perdas e economias distinguem as opções. Use revisões separadas para comparar diferentes geometria de edifícios ou padrões de mudança.

Correndo **Variações > Compare as variantes ...** (Ctrl+Shift+C). Aguarde cada coluna para terminar a computação. Se um erro substitui valores, volte para essa variante e corrija a causa. Compare a capacidade, o rendimento e a sombra primeiro, depois cobertura, investimento, NPV e retorno. O melhor valor desta linha pode pertencer a um design diferente. Copie a tabela e grava o tempo, o perfil de carga e as datas de citação. Para remover uma variante, vá para outra primeiro e verifique o nome a ser removido.
