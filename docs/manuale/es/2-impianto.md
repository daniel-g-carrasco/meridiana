<a id="2-impianto"></a>
# 2. Instalación

En **Instalación**Comenzamos con los módulos que realmente se han puesto. Para una escuela con un techo principal, un gimnasio que se enfrenta a una dirección diferente y una canopa, primero ver cada uno de ellos. [Subcampo](1-modello.md#il-sottocampo). Luego, seleccione los componentes, asignar las líneas a las entradas y inspeccionar las conexiones en el plan. Un cambio en el diseño de la línea puede dejar los módulos desconectados incluso cuando el kWp total coincide con el objetivo.

Distinguir un módulo fuera de una línea de una línea sin entrada. En el primer caso, el módulo no tiene lugar en una secuencia de conexión. En el segundo la secuencia existe y se puede recuperar al asignar un destino. Resolver ambos antes de calcular. **Un módulo desconectado no contribuye a la producción**Aunque se toma espacio y puede derramar sombra. Mantenga una variante con el cable original para evaluar el efecto de los cambios.

<a id="il-pannello-di-destra"></a>
## El panel a la derecha

Presión Ctrl+2. Lea el resumen de la potencia de pico instalada con los cálculos de módulos y líneas, la potencia AC con el cálculo de inversores y la relación DC/AC con las entradas utilizadas. Seleccione un subcampo y luego una línea. El título identifica el objeto actual. En una ventana estrecha, la figura de selección puede reemplazar una figura general. Caminar por la columna para los detalles. Si aparece un alerta de desconectamiento, nota tanto el número como la potencia afectada. La energía de la calculación requiere un resultado de cálculo.

Abrir **Módulos**, **Inversor** o **Almacenamiento** según el valor que se debe editar. Haz clic en el título de nuevo para que se rompa la sección. En **Módulos**, con no seleccionar ningún subcampo, está definido el **Implantación predeterminada**. Para corregir una placa de techo existente, haga clic en su área y verifique el nombre antes de cambiar el módulo o la orientación. Para añadir una línea de un producto diferente junto, utilizar **Fila en una superficie nueva** Como se describe en [Ratas por mano](1-modello.md#le-file-a-mano).

<a id="quote-nella-scheda-moduli"></a>
### Dimensiones en el panel de módulos

Compara el plan típico y la sección. La línea inferior en el plano corresponde a la línea izquierda en la sección. Arrows punto descenso, comenzando en los lados opuestos del rebote para los pares este-oeste. Una sola línea aparece por sí misma. Para muchas líneas, el gráfico muestra un par para explicar su relación. Leer el cuadro general en el sub-campo.

Hover sobre una dimensión para destacar su espalda. Verifique las marcas finales incluso cuando la figura se sienta en una línea de extensión. Haz clic en una dimensión editable, escriba en la unidad que se muestra y presiona Enter. Esc mantiene el valor anterior. Los números de la espuma son resultados. Para aumentar un claro intervalo mostrado como resultado, editar el parámetro de control, por ejemplo [paso entre filas](1-modello.md#passo-delle-file). Consulte la nueva sección y las huellas.

<a id="prodotti-del-progetto-e-dei-sottocampi"></a>
### Proyecto y productos sub-campeones

En **Productos**Usar el **Módulo**, **Inversor** o **Batería** La Rue. Tome una marca, parte de la designación o una calificación de potencia y seleccione el resultado completo. Si dos modelos se diferencian sólo por un suffix, abre la hoja de datos antes de decidir. Para un módulo, también se verifica la longitud, la anchura y la potencia calificada. Dos clases en la misma familia pueden dar la misma red con diferentes tensiones y corrientes.

Para reemplazar los paneles escolares mientras se mantienen los paneles de canopy, primero seleccione el subcampo de canopy y asigna explícitamente su producto. Cambiar el módulo del proyecto. Subcampos establecidos para **Como el proyecto** Sigue la nueva elección. Un modelo explicitamente asignado permanece en la punta, incluso si coincide temporalmente con el modelo general. Verifique los primeros y últimos módulos en cada superficie después de las actualizaciones de diseño. Si el cambio alcanza demasiadas áreas, presiona Ctrl+Z, revise las áreas que siguen el proyecto y repita.

En el **Inversor** Verifique el tick antes de buscar. Identifica el modelo que se debe reemplazar. Para unidades más idénticas, cambie la cantidad. Para añadir una unidad diferente, seleccione **Añadir un modelo**. **Un modelo más** Immediatamente se lista la fabricación seleccionada y sus productos. El objetivo de la propuesta es cambiar a los fabricantes. Verifique que la primera unidad permanece en la lista y que la potencia AC se ajusta a las unidades deseadas. La adición de una unidad no asigna líneas a ella.

El **Batería** La cantidad cuenta los sistemas en paralelo. Abrir **Almacenamiento** y verifique la combinación de AC con un convertidor independiente o la combinación de DC con un inversor híbrido. Para la combinación de DC, verifique el modelo de inversor y los límites de batería declarados. Si la configuración es invalida, lea el elemento que impide la aplicación y corregir el componente o número de sistemas. Consulte el resumen después de aplicar la configuración y continúe [consumo](4-consumi.md) para evaluar el uso del almacenamiento.

<a id="il-catalogo-dei-prodotti"></a>
## El catálogo de productos

Abrir **Catálogo de productos…** Mantener la ventana junto al plan. Seleccione la tabla de tipo del producto antes de buscar. Para investigar un sustituto para un módulo interrumpido, siga estos pasos.

1. Verifique el mercado inicial y los filtros de estado. Un modelo anterior puede faltar cuando se limita a los productos actuales para Europa. Mostrar todos los productos y buscar la designación exacta. Removemos las palabras innecesarias, ya que los términos de búsqueda deben coincidir.
2. Expandir la familia y ver **Clases de potencia**. El valor previamente elegido puede ser una clase media. Seleccione uno en el documento. Si una clase carece de datos esenciales, lea por qué no está disponible. Si un filtro de gama devolve menos productos que lo esperado, elimine el límite y verifica los valores desconocidos.
3. Se clasifica por una cantidad relevante y selecciona candidatos. Usar **Comparar** Para ver hasta cuatro productos de lado a lado. Verifique las dimensiones primero, luego las tensiones, las corrientes, los coeficientes de temperatura y las referencias de la hoja de datos. Un campo vacío no puede establecer una equivalencia.
4. Volver al producto y clase requeridos. **Usar** Se utiliza el módulo o la batería y **Añadir** Introducir el inversor. Consulte el resultado en la línea y panel correspondientes. Para un optimizador, abre el catálogo desde el inversor previsto para evaluar la compatibilidad en contexto.

<a id="schede-personali-e-importazione-da-pvsyst"></a>
### Los registros personales y la importación de PVsyst

Unidad abierta sin lista **Producto nuevo…** bajo el tipo correcto. El editor distingue módulos, inversores, microinvertores, optimizadores y baterías. Comienza con el fabricante y el modelo exacto. Recuerda la fuente de la hoja de datos y revisión. Introducir valores en las unidades indicadas. Si una hoja cubre varios tamaños, siga la misma columna a lo largo y verá las notas de pie para excepciones. Una categoría de catálogo solo no garantiza el soporte de cálculo para cada arquitectura.

Si tiene la hoja de datos, derrite en la zona designada o use **Elegir la ficha técnica…**. La lectura prepara campos para la revisión. Verifique la página y confía de las entradas extraídas, especialmente donde una célula de mesa esparce varios modelos. Correcta datos inconsistentes y deja incondientes límites opcionales no documentados. Si falta una entrada de cálculo esencial, detenga y obtenga la hoja adecuada.

Para el archivo de componentes elegir **Importar de PVsyst…**. Usar `.PAN` Para un módulo y `.OND` para un inversor. Compare el nombre y las notas de importación antes de aceptar el producto. Al importar en el editor personal, puede corregir los campos antes de salvar. Para el sitio y las variantes, siga el [Proyecto PVsyst](1-modello.md#riprendere-un-progetto-pvsyst) El procedimiento.

Consulte el destino en el catálogo personal. Para duplicar, primero ver la designación y revisión de la entrada existente. **Guardar y usar** registrar el producto y aplicarlo en el contexto originario. Consulte el listado personal y la elección del proyecto por separado. El proyecto conserva una copia de los datos que utiliza. Para adoptar una hoja revisada, verifique el producto asignado y repita el diseño y las verificaciones de cable.

<a id="leggere-i-dati-degli-ingressi"></a>
### Leer los datos de entrada

Considere un inversor con varios pares de conectores asignados a la misma MPPT. Utilice la hoja de datos para identificar los rastreadores independientes, los conectores que comparte cada rastreador y los límites que se aplican en agregado. En el editor se distinguen pares de entrada DC, líneas por MPPT, corriente máxima por entrada, límite de tractor y límite general. Recordar la fuente de los límites y cualquier condición declarada basada en el número de líneas paralelas.

Un conector de reserva en el mismo tracker no proporciona un segundo punto de operación independiente. Las corrientes comparten la tensión operativa y sus corrientes se añaden. Si el documento da solo un máximo general, no lo proporcione arbitrariamente a través de los rastreadores. Verifique las corrientes de corto circuito y la ventana MPPT separadamente de la corriente operativa y la tensión máxima de DC. Resuelve alertas de datos desconocidos incluso cuando el diagrama de cable sea completo.

<a id="dimensionare-gli-inverter"></a>
## El tamaño de los inversores

Véase el perfil aplicado al sitio. **Estándar** no proporciona medidas eléctricas automáticas o propuestas de cordas automáticas. Utilizar los datos de los equipos declarados y [dibujo manual](#disegnare-una-stringa-a-mano). Cuando la búsqueda está disponible, complete el diseño para una nueva planta y espera para las cifras actualizadas. En **Inversor**El set **Relación CC/CA deseada**La relación de potencia de pico de módulo con la potencia de AC del inversor nominal. Compare con el actual en la resumen. El valor de la búsqueda cambia el objetivo. Las unidades existentes permanecen en el lugar para que pueda comparar los dos valores.

1. Abrir **Elegir los inversores automáticamente…**. Encuentra al fabricante y ver si sus registros disponibles soportan el tamaño. La estrella añade la forma a los favoritos. Si no aparece ningún candidato, verifique el filtro y la disponibilidad de los límites eléctricos.
2. Verifique si la búsqueda cubre toda la planta o sólo los módulos desconectados. Cuando se resigna toda la planta, permite el sustitución de unidades y líneas. Confirmar el hecho y seguir la búsqueda en la barra de empleo. Si cancelas o editas el proyecto durante la búsqueda, la propuesta obsoleta se desmarca.
3. Inspeccion **Inversores dimensionados** y **Otras propuestas válidas** Cuando está disponible. Compara las cantidades, los modelos y la relación por unidad. En el grupo de relación de destino, la búsqueda favorece menos inversores, luego menos modelos y proximidad a la relación. Para elegir una alternativa **Usar esta** y rechaza la asignación. Use Ctrl+Z para recuperar la configuración anterior si es necesario.

El tamaño completo busca una solución para cada módulo. La relación solo podría sugerir una unidad con suficiente potencia pero demasiado pocos rastreadores para el gimnasio y los dos canopy se deslizan. Si no se encuentra ninguna combinación, verifique si el problema se refiere a posibles longitudes, entradas físicas, corrientes o datos ausentes. Un tiempo o límite de búsqueda no establece la imposibilidad eléctrica. Mantenga la solución inicial y investiga las restricciones reportadas. Si el programa se detiene repetidamente inesperadamente durante una búsqueda, grabar el paso y la mensaje para **Ayuda > Reporta un problema...**.

Si el cambio de objetivo pone la configuración fuera de la banda, **Redimensionar los inversores** Aparece el Con un fabricante de tamaño registrado, el comando puede reiniciar la búsqueda directamente. En caso contrario, se abre el diálogo de selección. Después del cálculo anual inspecciona la cripta para cada unidad. La capacidad no utilizada en el inversor de gimnasio no puede recuperar la energía que se ha clegado en el inversor escolar.

<a id="ampliare-un-impianto-già-collegato"></a>
### Extender una planta de cableado

Para agregar una array sin revertir las líneas existentes, primero verifique que los únicos módulos fuera de las líneas son los destinados. Clica derecha en el plan **Instalación** y elegir **Proponer inversores y cadenas para los módulos en ninguna cadena**. Consulte el número en la caja dedicada. Para restringir la búsqueda a favoritas, estrella el elegible hace. Si no hay una forma preferida, descuida la restricción y ajuste la selección.

Leer cómo se utilizaron las entradas de reserva en unidades existentes y qué unidades se añadieron. En esta búsqueda **Detener la búsqueda** Solicita la mejor propuesta encontrada hasta ahora, si está disponible. **Cancelar** Dejar de la búsqueda. Compare al menos una línea existente antes y después y recoge los módulos libres restantes. Para utilizar solo los inverteres instalados, comience con [Completar las cadenas](#le-stringhe-sono-tue).

<a id="schede-degli-inverter-e-numerazione"></a>
### Cartas de inversor y número

Elegir un inversor de su tarjeta o de la **Cadenas** El selector. Seleccionar una de sus líneas también lo lleva al foco en el panel. Las tarjetas compactas muestran número, nombre, potencia, rincón y los números de entrada usados y un símbolo de estado. Fue el clic en la dirección para expandir o colapsar. Las tarjetas con errores permanecen abiertas. La expansión es un ajuste de visión y no se registra como datos de proyecto eléctrico.

Para unidades idénticas, renome cada una con F2 o el menú de la tarjeta y comproba **Ficha técnica…**. Toma el número por la manzana de la mano en la línea de inserción, o enfoca la tarjeta y presiona Alt+Up o Alt+Down repetidamente. Cada movimiento puede ser inadecuado. Las líneas siguen su unidad y el primer número en sus nombres cambia. Después de reordenar, ajuste los nombres antes de comparar una impresión vieja con el proyecto.

<a id="tre-viste-delle-stringhe-e-degli-mppt"></a>
### Tres vistas de las líneas y MPPTs

En **Cadenas**, seleccione la unidad y abre el menú de vista. Se recuerda la elección de la visión. Al cambiar las vistas, verifique cuál inversor se muestra y siga la misma línea por nombre. Un nombre como `1.3.2` identifica el número de secuencia de inversor, entrada y string en esa entrada, en ese orden.

- **Entradas como fichas**. Para distribuir las líneas entre los seguidores, lee cada título de tarjeta, el símbolo de peor estado y las conexiones a continuación. Una entrada no utilizada es marcada de forma gratuita. Un signo más aparece donde hay espacio para otra cinta. Si no, inspeccione la capacidad y los límites antes de elegir otro MPPT. Haz clic en el símbolo de estado para abrir el cheque correspondiente cuando esté disponible.
- **Esquema unifilar en miniatura**. Cada línea representa una entrada. Las barras utilizan los colores del plan y sus longitudes representan los cálculos de módulos. Para las líneas paralelas, busque longitudes desiguais, haga clic en cada barra y comparar los números. Dublado para redescrever o derecha para el menú. Comienza una cinta en una caja de botón libre. El diagrama no muestra longitudes de cable.
- **Tabla**. Para marcar excepciones a través de la lista comparar líneas, módulos, Uoc, Umpp y estado. Escanear horizontalmente si la columna de estado está fuera de vista. Seleccione la línea para los detalles y doble clic sólo para redescrever. El resumen da el número de líneas y los módulos fuera de ellos.

En **Cadena elegida**, inspecciona las cantidades eléctricas contra sus límites en las barras, luego el destino y la ruta. Para una barra cerca de un control límite cuál condición produjo el valor. Si una entrada sigue mostrando un alarma después de que una línea sea corregida, abra las líneas paralelas y lee el control combinado.

<a id="le-stringhe-sono-tue"></a>
## Las líneas son tuyas

Un nuevo diseño, cambio de módulo o inversor adicional no instruye al programa a reiniciar el cable. Las líneas salvas permanecen el punto de partida. Incluso en los proyectos que predan el formato 14, las líneas propuestas anteriormente se mantienen en apertura sin marcar un cambio. Distinguir una opción de tamaño que incluye conexiones de simplemente agregar un producto de catálogo.

En el panel de uso **Encadenar automáticamente…** Buscar una nueva distribución a través de los inverteres disponibles. En la historia de edición se puede identificar el cambio por **Proponer las cadenas** seguido por el camino. Con la habilitación de reemplazo, se reconstruyen las líneas en el alcance. Para mantener la conexión **Completar las cadenas** de la barra de herramientas del menú de la barra de herramientas. La búsqueda considera módulos libres y capacidad restante, incluyendo cualquier espacio para las líneas paralelas compatibles. Si todos los módulos seleccionados son válidos, no hay nada que completar.

Una búsqueda completa puede dejar algunos módulos libres si las entradas son insuficientes. Consulte los restos en la mesa y en el plan. Una búsqueda no terminada o una superada por un edit deja el cable anterior en lugar. Para eliminar todos los cableos deliberadamente, seleccione **Eliminar todas las cadenas** y leer la confirmación. El layout permanece intacto. Ctrl+Z restaura las conexiones.

<a id="delimitare-la-proposta"></a>
### Definición del ámbito de la propuesta

Abrir **Encadenar automáticamente…**. Comprobación **Sobre qué** y **Cadenas que hay** Antes de presionar **Cadena**. Con los módulos libres, el diálogo ya puede sugerir la completación solo. Puedes seleccionar módulos en el plan mientras se abre el diálogo. Para trabajar en el gimnasio seleccione sus módulos y comproba **Módulos seleccionados**. Con la habilidad de reemplazo, una línea que cruza la selección puede afectarse en pleno. Véase los módulos fuera de la selección también.

Para revisar las líneas de una unidad, abra su menú y seleccione **Encadenar este inversor…**. Confirmar el alcance antes de la sustitución. Para especificar un futuro destino, seleccione la zona en el plan y en **Subcampo seleccionado** Sete **Inversor de la propuesta** y opcionalmente **Entrada de la propuesta**. La selección automática deja la asignación abierta. Si una asignación explícita lleva a una entrada inadecuada, corregirlo antes de intentarlo de nuevo. Modificar el uso de una línea existente **Mover a…**.

bajo **Faldones**Se especifica si la ruta puede continuar en otra cara del mismo edificio. Inicialmente, separan un rostro sin obstrucción de uno sombrado por una habitación de planta. Para evaluar una continuación, revisar las notificaciones sobre diferentes exposiciones. Con los optimizadores, el modo de un solo rostro permite la continuación cuando sea necesario. La proximidad en el plan solo no puede establecer compatibilidad.

<a id="scegliere-il-percorso-delle-stringhe"></a>
### Elegir el camino de la cordilla

bajo **Recorrido de las cadenas**Comenzamos con la geometría de la línea. Deja **Módulos en serie** En el **propuesto** para ver una solución derivada de las entradas. Para compararlo con una longitud de diseño, entre el cuadro y vea los restos y los límites de nuevo. Las configuraciones propuestas afectan a nuevas conexiones. Inspeccionar el camino resultante para cada estrategia.

- **Ida y vuelta a lo largo de las filas** Sigue una línea y vuelve a la siguiente. Probarlo donde un chimney interrumpe una línea y la siguiente línea puede completar el curso. Verifique donde la conexión cambia de línea.
- **Una fila por cadena** Mantener cada secuencia en una línea. Una larga línea puede tener varias líneas completas. Si la división deja un residuo, inspeccione los módulos libres en los extremos y comparar una longitud diferente.
- **En U sobre dos filas** Ronda la mitad de la línea a lo largo de una línea y vuelve a lo largo de la otra. Para llevar ambos extremos al mismo lado, comparar las líneas adyacentes de una longitud similar y un número de serie uniforme. Una línea única se trata separadamente. Inspecciona los módulos de exceso si una línea es más corta.
- **Una fila por MPPT** El objetivo es recoger las líneas de una línea en la misma entrada. Cuando la sombra varía entre las líneas, comparar la asignación de los rastreadores en el diagrama. Si una línea requiere demasiadas conexiones paralelas, revisar la división o la unidad.

<a id="condizioni-delle-verifiche"></a>
### Condiciones de las comprobaciones

Abrir **Condiciones de las comprobaciones** y entrar **Temperatura más baja del emplazamiento** de los datos del diseño. Verificar el valor de inicio para la ubicación. Los perfiles que suministran condiciones de diseño los utilizan antes del cálculo anual. con **Estándar** Algunos datos pueden faltar en esta fase. Luego, inspeccione los detalles de la línea para identificar los extremos de temperatura celular tomados desde el año y los valores todavía se establecen explícitamente. Mantenga las mismas condiciones al comparar dos configuraciones y verifique que los resultados son actuales.

Para una línea de bandera, abierta **Cadena elegida** y comparar los siguientes valores a su vez con la hoja de datos componente y la fuente en [Comprobaciones](verifiche.md).

1. **Tensiones de circuito abierto**. Comparación de UOC con inversor y módulo maxima. Si es excesivo, verifica el modelo y la serie de cuentas. Trate de redistribuir los módulos en líneas más cortas y rechazar la tensión caliente.
2. **Rango de tensión MPPT**. Comparar ambos extremos de Umpp. Una corta red para cumplir con el límite frío puede ahora caer debajo de la ventana cuando se calienta. Si no se cumplen las dos condiciones, evalúa una entrada alternativa adecuadamente evaluada o otro modelo.
3. **Cortes y líneas paralelas**. Verificar las corrientes operativas y de corto circuito por separado para la entrada, MPPT y la unidad donde esté disponible. Un alarma que aparece sólo después de una segunda conexión puede afectar al importe o a un límite condicional. Moviendo una línea a un rastreador independiente y comprobar tanto la fuente como el destino.
4. **Compatibilidad y protección**. Leer los avisos sobre longitudes, orientaciones, protección de las líneas paralelas y límites del fabricante. La falta de información requiere verificación contra el componente real. Un tick sólo confirma los controles realizados con los datos disponibles.

<a id="disegnare-una-stringa-a-mano"></a>
## Descargar una cinta por mano

Para recorrer alrededor de una luz de nieve entre líneas desiguais, zoom en la zona. En **Instalación** Los anillos ya están visibles. En otras fases con un plan de uso **Cadenas en planta** y W. Identificar el inversor y la entrada en **Entradas como fichas**. Si la unidad está ausente, añade primero de la catálogo.

1. Presione la señal de entrada más para definir el destino. **Dibujar una cadena** en la barra de herramientas reutiliza la entrada de la línea seleccionada o busca la primera entrada gratuita en el inversor activo, cayendo de vuelta a la primera entrada listada. Verifique la tarjeta destacada antes del primer módulo.
2. Clica el primer módulo y sigue el orden de conexión. En las carreras regulares, trae a través de los centros de panel. Utilice clics individuales cerca de la apertura. Verifique los números de secuencia, el último módulo destacado y el número contra el rango de entrada. Investiga un salto inesperado antes de continuar.
3. Si un módulo pertenece a otra línea, el mensaje lo identifica. Para transferirlo deliberadamente, haga clic en Shift. Después de confirmar, también véase la línea original, ya que puede ser demasiado corta. No puede incluir el mismo módulo dos veces en la secuencia.
4. Backspace remove el último módulo. Entrar o doblar clic termina el recorrido, mientras que Esc desactiva el proyecto. Durante el diseño del menú de contexto **Cerrar la string**, **Retornar el último módulo** y **Descarga la string**. Después de realizar el cambio, Ctrl+Z restaura la corriente anterior.

<a id="ridisegnare-invertire-o-cambiare-ingresso"></a>
### Redireccionar, reversar o cambiar las entradas

Si la ruta es correcta pero corre la manera equivocada, haga clic derecho en la cinta en la tarjeta o el diagrama y seleccione el reverso. Verifique qué módulo lleva el primer número. Para cambiar el inicio, fin o una sección media, seleccione **Volver a trazar** En **Cadena elegida** o doble clic en la barra de la barra. Seguir todos los módulos para mantener en el orden previsto, saltar cualquiera para dejar. Presiona Esc para salir sin cambios. Confirmando un redraw vacío puede eliminar la cinta.

Para corregir el destino, utilizar **Mover a…** Elegir la unidad y la entrada. Siga el nuevo nombre en el plan y ver si ha creado una conexión paralela. Para eliminar una ruta, seleccione la barra en la lista y pulse Enviar o use el comando de tarjeta. Con el foco en los módulos seleccionados en el plan, Delete puede eliminar los paneles del diseño. Si es así, descuida inmediatamente y repita desde el panel.

<a id="togliere-una-macchina-conservando-i-percorsi"></a>
### Eliminar una unidad mientras se mantiene las rutas

Cuando se sustituye una unidad mientras se mantiene la orden de serie, se distingue **Sacar de la instalación** de **Vaciar sus cadenas** En el menú inversor. El primero elimina la unidad y deja sus líneas sin una entrada. El segundo mantiene la unidad y limpia sus líneas. Después de eliminar la unidad solo, seleccione cada rama no asignada y asignarla a la nueva unidad. Verifique los números de unidades como posteriores inversores pueden haber sido renumbrados.

Para trabajar del plan, elija **Eliminar una cadena**, **Eliminar un inversor** o **Eliminar un inversor y sus cadenas**. Véase el punto de un módulo que está conectado a la unidad prevista y haga clic en ese módulo. El último comando también afecta a las otras líneas de la unidad. Presiona Esc para salir. Un módulo fuera de una red carece de la conexión necesaria para identificar un inversor. Para una cinta sin entrada, borra la misma cinta o recupera de la pantalla.

<a id="confrontare-collegamenti-importati"></a>
### Comparar las conexiones importadas

Para revisar una alocación MPPT diferente recibida en formato JSON, abre la variante de fuente en el salvado `.mer` El proyecto utilizado para **Archivo > Exportación de la variante PV (JSON) ...**. Elegir **Archivo > Conexión de Importación de PV (JSON)**. Verifique la cubierta de la propuesta en la previsión y revise los cambios de entrada separadamente de los cambios de orden de serie. Los circuitos conservan sus propios módulos. Para cambiar la adhesión de la línea, trabajar en el dibujo.

Si la revisión es diferente, la propuesta es incompleta o hay conflictos, detener y ver el variante exportado y el perfil utilizado. No edite los identificadores para forzar un partido. Cuando la comparación le permite seguir, seleccione **Guardar la copia del proyecto…** y un nuevo nombre. Reabrir la copia y ver el cambio de línea en el diagrama y en el plan.

<a id="ottimizzatori-singoli-doppi-e-parziali"></a>
### Optimización única, dual y parcial

Abrir **Optimizadores…** en la tarjeta de unidad y ver el modelo propuesto, componentes compatibles y **Ficha técnica…**. Configure los módulos máximos por optimizador si se ofrece. El modelo determina si un par está conectado en serie o en paralelo. Verificar las limitaciones de entrada, de producción y de potencia, los números del dispositivo y las condiciones específicas del inversor. Si se reverta a la propuesta del programa, verifique qué producto ha seleccionado para el módulo.

Para una línea interrumpida por una apertura, abra el menú de una red optimizada y seleccione **Módulos en cada optimizador…**. Comenzar con **Un módulo cada uno** o, cuando se permite, **Parejas en el orden de la cadena**. Un tick se une a que modula al anterior. Limpiar el tico en el primer panel después de la apertura si debe comenzar un nuevo grupo. Verifique el dispositivo y module los totales, luego presione **Aplicar**. Si el número permitido se excede, divide el grupo superado. Recueja los grupos físicos retenidos después de revertir una cadena o eliminar un módulo.

Dos módulos en un optimizador comparte su MPPT. Verifique el modelo, la orientación y el tito de ambos. Para la optimización parcial, seleccione módulos en el plan y haga clic derecho para agregar o eliminar optimizadores o limitarlos a módulos sombrados por obstáculos. Consulte las consejos para identificar los paneles ajustados. Si la combinación requiere software del fabricante, falta datos o utiliza una arquitectura no apoyada, pararse en el check disponible. Para los modelos de SolarEdge apoyados, el cálculo considera límites horarios documentados. No reproduce firmware propiedad.

<a id="sulla-pianta"></a>
## En el plan

Hover sobre un módulo en el plano o en 3D. Leer el hecho, el modelo, la potencia en Wp, sub-campo, posición de la línea, inversor y entrada. Para un módulo no conectado, busque su identificador y **Fuera de una cadena**. Con el cable visible, inspecciona los módulos marcados por una frontera roja. Si el punto identifica una línea pero no una unidad, busque **Sin entrada** En el panel antes de intentar completar.

El color distingue las líneas cercanas incluso a través de las líneas adyacentes. Eliminar una cinta conserva el otro color. Siga el nombre cerca del primer módulo y su líder hasta la ubicación. Un tico verde indica un resultado correcto, un triángulo amarillo llama a la revisión y un símbolo rojo indica un error como la tensión fuera de la ventana o una entrada ausente. Las etiquetas siguen la dirección de la línea mientras que el símbolo permanece justo. Los nombres de sobrecarga desaparecen cuando se zooman. Zoom en o use la punta. Los cuentos circulares se extienden para múltiples dígitos en **Comprobaciones** También .

Seleccione la cinta para destacarla y leer su orden. Los módulos vecinos tienen un enlace directo. Un arco encendido identifica un salto incluso durante el dibujo. Siga los números antes y después del arco para distinguir un despegue deliberado de una omisión. Con los optimizadores, también comproba los enlaces entre los dispositivos. El camino muestra la secuencia eléctrica. Los comprimentos actuales, los cambios en el nivel y la polaridad terminal requieren verificación separada.

Antes de moverse a [Producción](3-producibilita.md)Compare los módulos instalados y conectados, comprobe las unidades sin líneas y resolve las entradas que faltan. Después de la calculación revisite las líneas más cerca de sus límites y clipe en cada inversor. El total anual combina las contribuciones de unidades individuales y puede mascarar la carga desigual.
