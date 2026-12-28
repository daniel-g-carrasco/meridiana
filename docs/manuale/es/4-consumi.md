<a id="4-consumi"></a>
# 4. Consumo

¿Cuánta energía se utilizará durante el taller mientras se genera la array de techo? Dos sitios que utilizan 12,000 kWh al año pueden dar respuestas muy diferentes. Uno trabaja de lunes a viernes, el otro corre en las tiendas frías durante la noche. Antes de medir el sistema, establezca cuándo el sitio atrae la potencia y verifique que la simulación refleja sus horas de cierre.

<a id="da-dove-vengono"></a>
## Dónde viene de

Abrir **Consumo** Ctrl+4 y seleccione **Base**. Utilice una factura para identificar el punto de suministro. Entrar en el **Código POD**, elegir **Suministro** de Domestic, Otros usos a baja tensión y tensión media, y entrar **Potencia contratada** en el kW. Si el código está marcado, verifique la secuencia IT, tres dígitos, E y ocho dígitos. Esto verifica el formato. La entrada del código no recibe las lecturas de metro.

Define el límite de carga. Si el techo sólo suministra el taller, deja el metro de oficina separado. Cuando un generador ya está en funcionamiento, las importaciones de red pueden omitir la demanda que se cumple en el sitio. Reconstruir la demanda sobre intervalos de ajuste de los registros disponibles antes de modelar una sustitución. Si solo tienes las lecturas de importación, identifique exactamente qué carga está modelando.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Elegir una base y preservar las lecturas

Utilice las lecturas si cubren operaciones representativas, las facturas mensuales si conoces el patrón de temporada, o las bandas anuales si todo lo que tienes es una disminución de los aranceles. Con un total, puede explorar varios plausibles. Recordar el período y distinguir las lecturas reales de las estimaciones y ajustes. Añadir doce facturas con fechas de sobrecarga cuenta una parte de la carga dos veces.

Salva una revisión antes de cambiar la base. El cambio de una curva medida remove las lecturas de la calculada y los datos actuales. El retorno a un total anual limpia las más finas descuentos. Undo el cambio inmediatamente para recuperarlos, o reabrir la revisión o importar el archivo original de nuevo. Las variantes del mismo proyecto comparten datos de consumo.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### Desde un total anual hasta una semana de trabajo

Elegir **Total anual**, entre 12,000 en el **Consumo anual** y seleccione a **Perfil típico**. con **Oficina**El cheque **Semana** La diferencia entre la tarde de un día y el domingo. El cambio a **Constante** Sin cambiar el total y recomputar. La carga promedio permanece alrededor de 1.37 kW, o 12,000 kWh dividido por 8,760 horas. En el segundo caso, la curva de duración se convierte en horizontal. Si el total también cambia, verifique si el campo todavía está configurado para automático.

Para una casa, distinguir la ocupación del día de la ausencia durante las horas de trabajo. Para la industria, comparar el cambio de un día de semana, dos cambios incluidos la mañana del sábado y la operación continua. Las tiendas, escuelas y hoteles cada uno tienen su propio perfil. La forma pesa horas, tipos de día y meses de manera diferente. Incluso si el total proviene de una factura, la hora de punta resultante sigue siendo una estimación.

Bajo el perfil italiano, cero en el campo anual invoca la estimación automática. Hasta 20 kWp el programa asume una casa. Más allá de ese tamaño, se asume un negocio de cambio único con demanda basada en la producción donde está disponible, o estimada desde la capacidad del sistema. Es una convención de modelado. En un almacén, la producción y el consumo anuales similares pueden, por tanto, ser consecuencia de la estimación misma. Véase la explicación debajo de los campos y la fuente antes de sacar conclusiones sobre las operaciones del sitio.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Conservar la demanda de temporada cuando se ingresan las facturas

bajo **Anual, por periodo**, trate de 6,000 kWh para F1, 4,000 para F2 y 2,000 para F3. Seleccionar **Calcular**, ver el 12,000 kWh total y comparar las tres cantidades en el **Meses** Mesa de la mesa. El cambio del perfil redistribuye la energía dentro de cada banda mientras se conservan los tres totales de energía. Una banda que queda a cero junto a dos bandas completadas no contribuye nada. Obtenga la lectura que falta antes de aceptar la división.

Si el taller se cierra en agosto, cambiar a **Mes a mes y periodo (facturas)**. La red puede contener inicialmente cifras redondas de la carga previamente calculada. Reemplaza todos, un mes por rango, confirmando cada célula. Compare las tres células de agosto junto con el consumo de standby, luego las doce líneas con el informe anual. El cálculo ahora conserva cada mes y combinación de banda. El perfil todavía determina cuáles horas dentro de cada combinación cuenta para esos kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Preparar el metro CSV

Trabajar en una copia con una línea de cabeza y un punto de medición. Póngase el día antes del mes y utilice el momento de inicio de cada intervalo. Si el proveedor imprime las lecturas al final de los intervalos, mover cada lectura a su inicio, incluyendo la lectura de mitad de la noche. Mantenga el original para comprobar los límites del día. El lector reconoce las tablas, commas y semicólonos. Con una comma decimal, use uno de los otros dos delimitadores.

**Una línea por intervalo.** Mantenga la fecha y el tiempo juntos o en dos columnas, más una sola columna de valor. Por ejemplo, con el título `Data,Ora,kW`La línea `15/01/2025,08:15,4` La media es de 4 kW. Removemos los contadores, los totales, la energía reactiva y las exportaciones de la copia. El lector puede tratar la última columna numérica como la lectura y combinar otros campos con la fecha. Un total plausible solo no puede identificar la columna correcta.

**Una línea por día.** Mantenga la fecha seguida por 24, 48 o 96 columnas numéricas en secuencia, por horas, mitad de hora o cuartos de hora respectivamente, comenzando a medianoche. Removemos la columna total diaria. Verifique si el número de lecturas es consistente. Para días con horas repetidas, prefierte las líneas de intervalo individuales con offsetes UTC explícitos.

<a id="importare-e-controllare-le-unità"></a>
### Unidades de importación y verificación

Seleccionar **Curva medida (CSV)**. Antes de elegir **Importar un CSV…**El set **energía por intervalo (kWh)** o **potencia media (kW)**. También puedes abrir el fichero picker con **Curva** o **Computación > Importación de una curva de carga ...**. Verifique el número de valores importados y computa el año. El número se refiere a las lecturas reconocidas, que pueden descuidar las horas resultantes.

Cuatro cuartos consecutivos, de 4 kW cada uno representa 1 kWh de aproximadamente, o 4 kWh en total. Si la hora muestra 16 kWh, probablemente lea kW como kWh. Por el contrario, si el archivo ya muestra cuatro lecturas de 1 kWh, elegir kW daría sólo 1 kWh en total. Correcta la unidad y vuelve a importar. Para las líneas de tiempo, el programa converte la potencia utilizando el espacio mediano entre momentos distintos. Normalizar los datos primero si la frecuencia de muestreo cambia.

<a id="verificare-calendario-e-lacune"></a>
### Revisa el calendario y las lecturas faltantes

Las lecturas en la misma hora se añaden juntos. Las líneas duplicadas pueden inflatar la demanda, mientras que un cuarto desaparecido puede reducirlo sin dejar una hora desaparecida. Verifique para duplicados, signos negativos, escasos y cambios de escala antes de importar. Si no se encuentran pares válidos, verifique el título, delimitar, fecha y decimal separador en una línea ordinaria y uno con valores fraccionales.

Cuando las horas vuelven, dos lecturas locales a las 02:00 pueden representar momentos diferentes. Los horarios de la ISO como `2025-10-26T02:00:00+02:00` y `2025-10-26T02:00:00+01:00` Deja que el programa los distingue. Sin descuentos, las horas ambiguas pueden ser perdidas y las horas de primavera no existentes pueden cambiar hacia adelante. Un desastre en el calendario solo es una evidencia insuficiente de un cierre.

El mapa de cálculo muestra los días del año de referencia mirando cerca cada fecha para el mismo día de la semana. Se rechaza una curva si más del 20% de las horas se quedan tras el alineamiento. Dentro de ese límite interpolará las lacunas y puede extender valores en los extremos. Esta tolerancia no proporciona ninguna garantía de calidad de los datos. Si la temporada de pico está ausente, recupera ese período o utilice las facturas y divulga la aproximación.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Reconstrucción de la demanda en un sitio de uso mixto

Considere un mercado cubierto con las tiendas frías y los canopios de PV que se encuentran en funcionamiento continuamente sobre las barras de los van. Si la refrigeración y la carga comparten un metro, verifique si la curva principal ya incluye los cargadores antes de agregar las lecturas. En un cuarto de hora con 6 kWh en el metro principal, incluyendo 2 en los cargadores, el consumo del sitio sigue siendo 6 kWh. Añadiéndolos de nuevo, aumentaría a 8 kWh exactamente cuando desea evaluar la cobertura solar.

Para modelar nuevos cargadores, preparar una serie separada de incrementos de previsión fuera del programa, alinearlo con intervalos de medición y importar la suma en una revisión separada. En **Semana** Buscar el aumento cuando los vehículos vuelven, luego verifique que la carga de base de la noche no está cambiada si la carga termina durante el día. Si la demanda también aumenta los domingos cuando los vehículos están lejos, ver el calendario utilizado para construir la serie.

En una escuela con un techo recubierto y una sala deportiva de la noche, la sala puede permanecer abierta cuando las salas de clases se cerran. Compare el perfil escolar con las bandas tarifas en un mes de vacaciones y un mes de enseñanza. Si el uso por la noche es significativo, al menos conservan las facturas mensuales y señalan que los horarios de entrenamiento permanecen estimados. Decidir si el campo occidental sirve esa carga requiere lecturas que distinguen tarde por la tarde de la noche.

<a id="i-risultati"></a>
## Los resultados

En **Cómo se calcula**Identificar la base que se utiliza. Si un perfil sintético todavía aparece cuando espera las lecturas, asegúrese de que la importación está terminada y que no ha cambiado los modos. Para la inspección compartida y copias de comandos ver [Los gráficos](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Consumo anual

Compara el tile con la declaración de suministro y **Meses** con las cuentas individuales. Para los datos medidos, también investigue las diferencias debido a la mapeo del calendario. En **Año**Cada columna es un día y cada ronda una hora. Una banda horizontal fuerte sugieren el uso recurrente. Una columna aislada garantiza que verifica las lecturas de ese día. **Día típico** media por hora y mes, desgaste estas excepciones.

Para mostrar cada día en 24 líneas, el **Año** La matriz media la hora de otoño repetida y interpolará la hora de primavera desaparecida de sus vecinos. La matriz anual de la energía utilizada en el sitio sigue la misma convención. Para reconciliar los totales, use la serie horaria con los offset UTC y evite suministrar las células de mapa.

<a id="le-fasce"></a>
### Las bandas

En el calendario italiano del programa, **F1** cubre los días laborales lunes a viernes de las 08:00 hasta pero excluyendo las 19:00. **F2** cubre entre las 07:00 y las 08:00 y las 19:00 y las 23:00 en esos días y las 07:00 y las 23:00 en los sábados. Otras horas, los domingos y las vacaciones públicas caen en **F3**. El check comienza a las 07:00 y 08:00 en un martes ordinario. La diferencia afecta a los ahorros cuando [Precios](5-bilancio.md#prezzi) Diferencias .

<a id="la-forma-dei-consumi"></a>
### Forma del consumo

Leer **Hora punta** El más alto de la hora significa poder. Un breve start-up puede superarlo. **Carga base** Es el quinto porcentaje, un nivel que se ha cumplido o superado durante aproximadamente el 95% de las horas. Una carga media de 2 kW y un pico de 8 kW dan una **Factor de carga** del 25%. **Duración** Las horas se clasifican por descenso de carga. Un pico a la izquierda seguido por una larga sección baja indica algunas horas exigentes pero no le dice cuándo ocurren.

Volver a **Semana** para localizarlos en la semana media. Comparar **Entre las 8 y las 18** y **Fines de semana y festivos** con las horas de apertura declaradas. Estas acciones pueden sobreceder. El sábado a las 10:00 horas pertenece a ambos. Si el sitio solo funciona por la noche y el gráfico se eleva a mediodía, verifique el perfil y la zona horaria antes de proceder al balance.
