<a id="4-consumi"></a>
# 4. Consumo

Quanto de energia o workshop vai usar enquanto a aranha do teto é gerando? Dois sites que usam 12,000 kWh por ano podem dar respostas muito diferentes. Um trabalha de segunda a sexta-feira, o outro corre fria por noite. Antes de dimensionar o sistema, determine quando o site tira energia e verifique se a simulação refletirá as horas de fechamento.

<a id="da-dove-vengono"></a>
## Onde vem da

Abrir **Consumo** com Ctrl+4 e escolher **Base**. Use uma conta para identificar o ponto de abastecimento. Entre em **Código POD**Escolha **Fornecimento** de Domestic, Outros usos em baixa tensão e voltagem média, e entrar **Potência contratada** em kW. Se o código for flagrado, verifique a sequência IT, três dígitos, E e oito dígitos. Isso verifica o formato. A entrada do código não recebe leituras de metro.

Defina o limite de carga. Se o telhado fornecer apenas o workshop, deixe o médio de escritório separado. Quando um gerador já está em funcionamento, as importações de rede podem omitir a demanda atendida no local. Reconstruir a demanda sobre intervalos de correspondência dos registros disponíveis antes de modelar uma substituição. Se você tem apenas leitura de importação, identifique exatamente qual carga você está modelando.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Escolher uma base e preservar as leitura

Use leitura se eles cobrem operações representativas, faturas mensais se você conhece o padrão sazonais, ou bandas anuais se tudo que você tem é uma queda de tarifa. Com um total você pode explorar vários calendários plausíveis. Recordar o período e distinguir as leituras reais das estimativas e ajustes. Adicionar doze contas com datas de sobrecarga conta parte da carga duas vezes.

Salve uma revisão antes de mudar a base. A mudança de uma curva medida remove as leituras do cálculo e os dados atuais. Voltar a um total anual limpa as falhas mais finas. Undo as alterações imediatamente para recuperar-las, ou reabrir a revisão ou importar o arquivo original novamente. Variantes no mesmo projeto compartilham dados de consumo.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### De um total anual a uma semana de trabalho

Escolher **Total anual**, entre 12,000 abaixo **Consumo anual** Escolha a **Perfil típico**. com **Escritório**e verificação **Semana** A diferença entre a tarde de um dia e o domingo. Switch para **Constante** Sem mudar o total e recompor. A carga média permanece em torno de 1.37 kW, ou 12,000 kWh dividido por 8,760 horas. No segundo caso, a curva de duração torna-se horizontal. Se o total também mudar, verifique se o campo ainda está configurado para automaticamente.

Para uma casa, distinguir a ocupação do dia da ausência durante as horas de trabalho. Para a indústria, compare uma mudança de dia por semana, duas mudanças incluindo sábado pela manhã e operação contínua. As lojas, escolas e hotéis têm cada um seu próprio perfil. A forma pesa horas, tipos de dia e meses de maneira diferente. Mesmo que o total venha de uma conta, a hora pico resultante ainda é uma estimativa.

No perfil italiano, zero no campo anual invoca a estimativa automática. Até 20 kWp o programa assume uma casa. Além desse tamanho, assume um negócio de mudança única com demanda baseada na produção onde disponível, ou estimada a partir da capacidade do sistema. É uma convenção de modelagem. Em um armazém, a produção e o consumo anuais semelhantes podem, portanto, ser consequência da própria estimativa. Verifique a explicação abaixo dos campos e da fonte antes de tirar conclusões sobre as operações do site.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Preservar a demanda sazonais ao fazer contas

sob **Anual, por período**, tente 6,000 kWh para F1, 4,000 para F2 e 2,000 para F3. Selecionar **Calcular**, verifique o 12,000 kWh total e compare as três somas no **Meses** Mesa de trabalho. A mudança do perfil redistribui a energia dentro de cada banda, ao mesmo tempo que preserva os três totais de energia. Uma banda deixada a zero junto com duas bandas completadas não contribui. Obtenha a leitura perdida antes de aceitar a divisão.

Se o workshop for fechado em agosto, acesse **Mês a mês e por período (faturas)**. A rede pode inicialmente conter números redondos da carga anteriormente calculada. Substitui-os todos, um mês por sequência, confirmando cada célula. Compare as três células de agosto juntamente com o consumo de standby, e depois as doze linhas com o relatório anual. O cálculo agora conserva cada mês e combinação de banda. O perfil ainda determina quais horas dentro de cada combinação contam para esses kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Preparação do médio CSV

Trabalhe em uma cópia com uma linha de cabeçalho e um ponto de medição. Deixe o dia antes do mês e use a hora de início de cada intervalo. Se o fornecedor imprimir as leitura no final dos intervalos, mover cada leitura para o seu começo, incluindo a leitura de meia-noite. Mantenha o original para verificar os limites do dia. O leitor reconhece as tabas, commas e semicóloes. Com uma comma decimal, use um dos outros dois delimitadores.

**Uma linha por intervalo.** Mantenha a data e o tempo juntos ou em duas colunas, mais uma única coluna de valores. Por exemplo, com o cabeçalho `Data,Ora,kW`A linha `15/01/2025,08:15,4` A média é de 4 kW. Remova contadores, totals, energia reativa e exportações da cópia. O leitor pode tratar a última coluna numérica como a leitura e combinar outros campos com a data. Apenas um total plausível não pode identificar a coluna correta.

**Uma linha por dia.** Mantenha a data seguida por 24, 48 ou 96 colunas numéricas em sequência, por horas, meia-hora ou quartos-hora respectivamente, começando à meia-noite. Remova a coluna total diária. Verifique se o número de leituras é consistente. Para dias com horas repetidas, prefira linhas de intervalo individuais com offset UTC explícito.

<a id="importare-e-controllare-le-unità"></a>
### Unidades de importação e verificação

Selecionar **Curva medida (CSV)**. Antes de escolher **Importar um CSV…**e Set **energia por intervalo (kWh)** ou **potência média (kW)**. Você também pode abrir o arquivo picker com **Curva** ou **Computação > Importar uma curva de carga ...**. Verifique o número de valores importados e compute o ano. O número refere-se a leituras reconhecidas, que podem desnumerar as horas resultantes.

Quatro quartos sucessivos, em média 4 kW, representam cada um 1 kWh de cerca, ou 4 kWh no total. Se a hora mostra 16 kWh, provavelmente você lê kW como kWh. Por outro lado, se o arquivo já mostra quatro leituras de 1 kWh, escolher kW daria apenas 1 kWh em total. Corrigir a unidade e importar novamente. Para linhas de tempo, o programa converte energia usando o espaço médio entre momentos distintos. Normalize os dados primeiro se a frequência de amostragem muda.

<a id="verificare-calendario-e-lacune"></a>
### Verificar o calendário e ler as lições faltadas

As leituras no mesmo horário são adicionadas. As linhas duplicadas podem inflatar a demanda, enquanto um quarto perdido pode reduzi-la sem deixar uma hora perdida. Verifique duplicados, sinais negativos, lacunas e mudanças de escala antes de importar. Se não for encontrado nenhum par válido, verifique o título, o delimitário, a data e o separador decimal numa linha ordinária e uma com valores fracionários.

Quando as horas voltam, duas leitura locais às 02:00 podem representar momentos diferentes. O tempo de estampamento como `2025-10-26T02:00:00+02:00` e `2025-10-26T02:00:00+01:00` Deixe o programa distinguir. Sem desfeitos, horas ambíguas podem ser perdidas e horas de primavera inexistentes podem mudar para frente. Uma lacuna no calendário sozinho é evidência insuficiente de um fechamento.

O mapa de cálculo apresenta dias para o ano de referência, olhando perto de cada data para o mesmo dia da semana. Rejeita uma curva se mais de 20% das horas desaparecerem após a alinhamento. Dentro desse limite, interpolará lacunas e pode estender valores nos limites. Esta tolerância não garante a qualidade dos dados. Se a temporada de pico está faltando, recupere esse período ou use contas e divulga a aproximação.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Reconstruir a demanda em um site de uso misto

Considere um mercado coberto com lojas frias e canópias de PV continuamente em funcionamento acima das barras de van. Se o refrigeração e a carga compartilham um metro, verifique se a curva do metro principal já inclui os carregadores antes de adicionar leitura. Em um quarto de hora com 6 kWh no metro principal, incluindo 2 nos carregadores, o consumo do site é ainda 6 kWh. Adicionando-os novamente, ele aumentaria para 8 kWh exatamente quando você quer avaliar a cobertura solar.

Para modelar novos carregadores, prepare uma série separada de aumentos de previsão fora do programa, alineá-lo com intervalos de medição e importá-lo para uma revisão separada. em **Semana** Procure o aumento quando os veículos retornam, então verifique se a carga base de noite não está alterada se a carga terminar durante o dia. Se a demanda também aumenta nos domingos quando os veículos estão longe, verifique o calendário usado para construir a série.

Em uma escola com um telhado e uma sala de esportes de noite, a sala pode ficar aberta quando as salas de aula estão fechadas. Compare o perfil da escola com as bandas de tarifa em um mês de férias e um mês de ensino. Se o uso noturno é significativo, mantenha pelo menos as contas mensais e diga que os horários de treinamento permanecem estimados. Decidir se o campo ocidental serve essa carga requer leituras que distinguem tarde da tarde da noite.

<a id="i-risultati"></a>
## Os resultados

em **Como é calculado**Identificar a base realmente utilizada. Se um perfil sintético ainda aparecer quando você espera leitura, verifique se a importação terminou e se você não mudou os modos. Para a verificação compartilhada e cópias de comandos ver [Chápsulas](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Consumo anual

Compare o tile com a declaração de abastecimento e **Meses** com contas individuais. Para dados medidos, também investigar as diferenças devido ao mapa do calendário. em **Ano**Cada coluna é um dia e cada linha é uma hora. Uma banda horizontal forte sugere o uso recorrente. Uma coluna isolada garante que você verifique as leituras daquele dia. **Dia típico** A média por hora e mês, suaviza estas exceções.

Para exibir todos os dias em 24 linhas, o **Ano** A matriz média a hora de outono repetida e interpolará a hora de primavera perdida dos seus vizinhos. A matriz anual da energia utilizada no local segue a mesma convenção. Para reconciliar totals, use a série horária com offset UTC e evite sumando células de mapa.

<a id="le-fasce"></a>
### As bandas

No calendário italiano do programa, **F1** cobre os dias de trabalho de segunda-feira a sexta-feira de 08:00 até, mas exceto 19:00. **F2** cobre as 07:00 a 08:00 e 19:00 a 23:00 naqueles dias e 07:00 a 23:00 nos sábados. Outras horas, domingos e feriados públicos caem em **F3**. A verificação começa às 07:00 e 08:00 de um martes ordinário. A diferença afeta o poupança quando [Preços](5-bilancio.md#prezzi) diferem em

<a id="la-forma-dei-consumi"></a>
### Forma do consumo

Ler **Hora de pico** O mais alto da hora significa poder. Um pequeno start-up pode ultrapassar. **Carga base** É o quinto percentil, um nível que se encontra ou excede por cerca de 95% das horas. Uma carga média de 2 kW e um pico de 8 kW dão uma **Fator de carga** de 25 por cento. **Duração** A hora é de baixa carga. Um pico à esquerda seguido por uma longa seção baixa indica algumas horas exigentes, mas não diz quando eles ocorrem.

Voltar para **Semana** para localizar em média da semana. Comparar **Entre as 8 e as 18** e **Fins de semana e feriados** com as horas de abertura previstas. Essas ações podem ser superadas. O sábado em 10:00 pertence a ambos. Se o site só funciona à noite e o gráfico sobe à meia-noite, verifique o perfil e a zona horária antes de proceder ao equilíbrio.
