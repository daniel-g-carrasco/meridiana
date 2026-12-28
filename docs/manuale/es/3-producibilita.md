<a id="3-producibilità"></a>
# 3. Producción

Un piso de techo sin obstrucción, un techo plano con líneas encendidas y una canopa junto a un edificio pueden tener la misma potencia calificada. Se diferencian en cuándo reciben luz solar, cuán caliente se mueven sus células y cómo las sombras se mueven a través de las líneas. Para explicar una diferencia en la producción, mantenerse una variante de base y cambiar una condición a la vez.

Abrir **Producción** con Ctrl+3. En las propiedades, revisar los arágenes por orientación, refrigeración, inversores y pérdidas. Verifique el tiempo y seleccione **Calcular** La presión F5. Siga los avances en la barra de estado. Una vez terminado, ver el resumen calculado de la planta y **Fuente**. Si un editor hace que los resultados sean obsoletos, cualquier figura aún visible describe el curso anterior. Si se produce un error, lea los detalles y resuelve la causa antes de registrarlos.

<a id="collegamento-dei-moduli"></a>
## Modulo de conexión

Comienza con el cuadro de **Arrases**. Para cada orientación, comparar el número de módulos, kWp, tilt y azimuth con el diseño. Dos plazas de techo pueden dar dos contribuciones separadas. Un diseño oriental-oeste en un solo techo puede hacer lo mismo. Si esperas dos direcciones y veas sólo una, revisar el diseño y la orientación en **Instalación** antes de cambiar los coeficientes de pérdida.

Luego comparar los módulos conectados con los módulos colocados. Sólo los módulos en una cadena conectados a una entrada de un inversor presente en el diseño generan energía. Sin los módulos colocados no hay array para contar. Con módulos colocados pero sin ninguna conexión, la producción es cero. La comparación PVGIS también tiene en cuenta las conexiones. Un módulo fuera de una cadena permanece en el plano, contribuye a la capacidad de DC instalada y puede lanzar una sombra.

Si añade una línea más allá de una luz de techo, seleccione **Ir a Instalación** y localizar los módulos no conectados. Verifique el inversor y la entrada, complete las líneas si la configuración lo permite o redirecta la conexión afectada. Revisión **Comprobaciones** y presionando F5. Si la capacidad permanece la misma mientras el número de módulos conectados y el aumento de kWh, usted ha llevado parte del diseño existente al servicio. Recuerda cualquier módulo que intencionalmente se deconecte.

<a id="il-meteo-del-sito"></a>
## El tiempo del sitio

Hover sobre **Fuente** sobre los resultados. Leer el origen y el período y, para un EPW, la estación y la distancia. Distinguir el tiempo seleccionado para la próxima ronda desde la fuente anexada a las cifras en la pantalla. Véase también el último en **Balance y economía**En el **Consumo** Cuando se calcula la demanda de la producción, en **Instalación** para las condiciones derivadas del año y en la leyenda del mapa. Identificar el tiempo sintético de forma explícita.

Un año típico combina la radiación solar horaria, la temperatura y el viento y puede reunir meses de diferentes años. Utilice para comparar diseños en la misma base del tiempo. Explicar una lectura de un metro para un mes pasado particular también requeriría el tiempo de ese mes y las condiciones de funcionamiento reales. Una discrepancia contra un año típico solo no puede establecer una culpa.

<a id="pvgis"></a>
### PVGIS

Véase el mapa de ubicación y la elevación disponible primero. Con permiso autorizado, Meridiana ya puede haber solicitado los datos. Elegir **De PVGIS** para actualizarlos. El servicio del Centro Común de Investigación de la Comisión Europea proporciona el año típico y, por separado, el perfil de horizonte remoto. Para estos dos conjuntos de datos el programa intenta la versión 5.3 y, si es necesario, 6 beta.

Si el año llega pero el horizonte no lo hace, el tiempo puede seguir siendo usable. En una valle, verifique específicamente la fuente de horizonte antes de evaluar la producción temprana por la mañana. Un tick permite el uso del perfil disponible. No puede reconstruir el reino por sí mismo. Abrir **Detalles** en la barra de estado para distinguir el mantenimiento, los problemas de conexión y los datos que faltan. Usar **Reintentar** Cuando el servicio vuelva a estar disponible.

Un año válido para el sitio permanece disponible si una actualización falló. Los datos adquiridos permanecen en el cache y se incluyen cuando se salva el proyecto, lo que permite la recalculacin offline en otro ordenador. Si mude el sitio, verifique que se han obtenido nuevos datos. El programa no reutiliza el tiempo del antiguo lugar para el nuevo punto. bajo **Archivo > Configuraciones > Privacidad** Puede desactivar el acceso a la red por el tiempo.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Elegir una estación y importar un EPW

Para un techo industrial en la costa comparar estación y lugar de exposición del viento, altura y distancia del mar. Una estación cercana a través de una ría puede ser menos representativa que una más lejana en la misma costa. Mantenga la razón y una revisión con el tiempo anterior. El tiempo pertenece al sitio compartido, por lo que una nueva variante solo no puede separar los dos conjuntos de datos.

Elegir **Desde EPW…** Seleccione el archivo local. Importación soporta undo y funciona sin permiso de red. Requiere un período horario completo de enero a diciembre con líneas de datos 8,760 en orden calendario. Si se rechaza, verifique el título, la frecuencia, los valores perdidos y los días adicionales. Obtenga un archivo consistente sin llenar las lacunas con cero. Verifique la estación, la distancia y el período después de F5 y de nuevo en el informe. Si los años de fuente están faltando, mantenga esa calificación en la que se puede entregar.

El horizonte permanece separado del EPW. En zonas de tiempo fraccional, un intervalo de producción puede superar dos horas de consumo. Si 2 kWh se extiende porciones iguales de cada una, el balance aloca 1 kWh a cada hora, asumindo una constante potencia media dentro del intervalo. Compare intervalos en la misma base de tiempo al verificar el registro.

<a id="gestire-la-riserva-onebuilding"></a>
### Gestión del Fallback de OneBuilding

En **Nuevo proyecto** o sitio **Propiedades**y capaces **OneBuilding** Para lograr un fallback EPW. La opción comienza. Un proyecto confidencial también requiere permiso para PVGIS. La desactivación del tiempo en línea en las configuraciones de privacidad mantiene ambos servicios desactivados.

Cuando PVGIS no puede suministrar el año y el sitio carece de datos usables, el programa busca el catálogo local europeo para la estación más cercana dentro de 30 km. Este rayo es un programa de configuración para la selección de estaciones. La búsqueda utiliza coordenadas precisas en el ordenador. Requesting el archivo de climate.onebuilding.org revela la zona de la estación. Si no hay estación adecuada, utilice un EPW local verificado.

Con el tiempo de caída en uso y las permisiones activadas, el programa verifica PVGIS de nuevo en reapertura y cada 30 minutos. **Conservar EPW** Mantenga los números. **Usar PVGIS** El año cambia y comienza la recalculacin. **Deshacer** Recuperar los datos anteriores. Revisa la elección con **De PVGIS**. Un EPW importado manualmente no desencadenará controles periódicos.

<a id="interpretare-il-secondo-parere"></a>
### Interpretación de la segunda opinión

Cuando esté disponible, **PVGIS, segunda opinión** muestra el resultado de PVcalc junto a la simulación. Lea el período mostrado en la tela, la tecnología crystSi2025 y la media 2005-2023 desde la base de datos SARAH3. La comparación utiliza su propio modelo y agregó las pérdidas. El promedio multianual puede diferir del año típico incluso con geometría idéntica. Una respuesta comparativa ausente no cero la simulación local.

Si Meridiana da 10,500 kWh contra 10,000 kWh, la diferencia relativa a PVGIS es +5%. Usar **Meses** para localizarlo. Una discrepancia de invierno para un almacén detrás de un edificio alto sugieren que se verifica la sombra en ángulos bajos del sol. Una diferencia uniforme requiere que se verifice primero las suposiciones de capacidad conectada y pérdida. Testar estos guías cambiando una entrada a la vez en la copia de comparación.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Las sombras y el mapa del sol

Utilice la vista 3D para identificar el objeto que arroja la sombra, el mapa para localizar su efecto en el plano relevante y el cálculo anual para cuantificar la consecuencia eléctrica. En una terraza de techo con una cubierta de escaleras, primero verifique si el volumen realmente proyecta por encima del nivel de techo. Una exclusión sin altura puede mantener los módulos claros sin representar el volumen que intercepta la luz solar.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Un día de seguimiento y leer los planes

En la barra solar de la vista 3D, abre el calendario desde la fecha, seleccione el día y mude el rasgo de tiempo al comienzo del cambio. Leer el horario del sitio. Comienza el reproducción, detiene cuando la sombra llega a la primera línea y compara por la mañana y por la tarde. Repita en invierno y verano desde el mismo punto de vista. Si el sol está por debajo del horizonte, cambia el tiempo. Antes de corregir una sombra en un lado inesperado, verifique el norte, la ubicación del lugar y la orientación del modelo importado.

En el plano o en 3D, llame **Ver mapa del Sol** con yo. Espera la previsión y luego el resultado detallado. Si la leyenda dice **por actualizar**, deja que el procesamiento se termine o verifique el tiempo antes de leer los valores. bajo **Color**, elegir **Cubiertas** para estudiar las superficies disponibles antes de la colocación o **Módulos** para evaluar el layout real. Si no hay módulos que se hayan colocado, vuelve a los techos.

En **Automático** modo, donde los módulos se inclinan lejos del techo, el mapa anual de radiación da prioridad al plano de módulo. Para comparar un diseño de flush con un balastado, leer el avión, la unidad y la fuente en la leyenda y deslizarse sobre los mismos lugares. Los colores similares en diferentes escalas pueden representar valores diferentes.

En un modelo IFC con un pie irregular, algunos módulos pueden sentarse en un avión de apoyo auxiliar. En la sección, ver la elevación central y la inclinación relativa al techo importado. Si el mapa de módulo muestra una banda de sombra que no se puede identificar en el techo, verifique qué avión la sombra cruza y a qué altura. Correcta la geometría de referencia en una revisión y compara los mismos módulos con el tiempo y las conexiones inalteradas.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Elegir lo que comparar

bajo **Mostrar**, elegir **Pérdida %** a) a isolar el efecto de los obstáculos relativos al mismo punto sin su efecto. Si una ubicación recibirá 1,000 kWh/m² y recibirá 900, la pérdida es 10%. No aplique ese 10% a la salida de toda la línea. El cambio a **kWh/m²** Comparar la energía solar anual en cada avión. Un campo ligeramente sombrado puede recibir aún menos energía que un mejor orientado.

con **Horas de sol**, seleccione el 21 de diciembre, 21 de junio o la referencia equinox del 20 de marzo. Compare el borde junto al parapeto con el centro del campo. La duración del acceso solar describe la obstrucción geométrica en el día elegido. Dos horas de bajo sol no proporcionan la misma energía que dos horas cerca de mediodía. Volver a la radiación anual y recomputar la variante antes de hacer una elección final.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separación de horizonte, obstáculo y sombra de línea

En **Pérdidas** Recuerda las configuraciones para **Sombreado del horizonte lejano** y **Sombreado de los obstáculos de la escena**. En una variante de diagnóstico, desactivar sólo la última, recomputar y registrar la diferencia de kWh. Recupera antes de probar el horizonte. El primer test cubre objetos como parábolas, estructuras de techo y edificios vecinos, el segundo el perfil de terreno lejano. Las ramas pueden todavía someterse entre sí con obstáculos de escena disuadidos.

Para las líneas montadas en tierra, comparar dos plazas con el mismo modelo de inclinación y módulo. Verifique si un espacio más amplio tiene un costo completo. En un techo oriental-oeste inspecciona ambas orientaciones en tiempos opuestos del día. Para una canopa cruzada diagonalmente por una sombra de la torre, comparar dos layouts de rincón con los mismos módulos. La zona sombrida puede permanecer idéntica mientras la pérdida eléctrica cambia. Siempre verifique si las conexiones revisadas son feasibles.

<a id="i-risultati"></a>
## Los resultados

Lea las cuatro cifras principales juntos. Al comparar dos layouts en el mismo edificio, también se registran los módulos conectados, el conjunto de datos del tiempo, las pérdidas y la potencia de AC. Esto separa un rendimiento más alto por kWp del efecto de instalar más módulos.

<a id="energia-allanno"></a>
### Energía anual

La taza muestra la energía típica anual de AC en kWh en el metro después de las pérdidas simuladas. Este es el punto de partida para el equilibrio. Las ventas siguen dependiendo de las limitaciones de demanda, almacenamiento y exportación. En **Meses**, verifique que las energías mensuales añaden hasta el total dentro de la rotación. **Día típico** En lugar de mostrar la potencia media por hora y mes. Una curva de la mañana superior puede explicar la preferencia de un panadería para el escenario de cara al este.

<a id="producibilità-specifica"></a>
### Producción específica

Divide la energía anual por el valor de kWp. Con 12,000 kWh y 10 kWp obtendrá 1,200 kWh/kWp. Una variante 9 kWp que produce 11,250 kWh alcanza 1,250 kWh/kWp pero proporciona 750 kWh menos por año. Si amplias el espacio de línea, comparar la energía total y el consumo de sí mismo antes de elegir la segunda opción.

<a id="indice-di-prestazione"></a>
### Performance Ratio

PR compara el rendimiento específico con la energía solar incidente en los aviones de módulo, pesado por la capacidad de array. Con 1,200 kWh/kWp y 1,500 kWh/m² en el avión en una referencia de 1 kW/m², la relación es 0.80 o 80%. Para múltiples orientaciones, utilice la figura pesada en **Cómo se calcula**. Los datos de estación horizontal o un único valor de techo darían denominadores diferentes.

<a id="potenza"></a>
### Potencia

Leer el módulo kWp bajo las condiciones de prueba estándar (STC), el inversor AC kW y la relación DC/AC. Con 10 kWp en 8 kW AC la relación es de 1.25. Para cuantitar el clipping, busque pérdida de sobrecarga y datos de inversor individuales. Una media mensual redonda para una hora dada puede ocultar las pocas horas cuando uno de los inversores se saturan mientras que otro corre por debajo de la capacidad.

<a id="leggere-e-conservare-un-grafico"></a>
### Leer y ahorrar un mapa

Caminar por una barra, punto o célula para leer su categoría, serie y valor. Con varias series, haga clic en una entrada de la leyenda para ocultarla y haga clic de nuevo para restaurarla. En la tabla compartida, el título se desplaza de **Gráfico** para **Tabla** para leer valores lado a lado y copiar las líneas seleccionadas. Verifique si las columnas representan energía, promedio o porcentaje antes de agregarlos.

En las curvas de largo tamaño, como **Duración** En Consumo, use la rueda sobre el punto de interés o atrae con el botón izquierdo para zoomar en una rama. Descargar con el botón medio para pan y doble clic o elegir **Mostrar todo** para reinstalar el rango. En los gráficos sin zoom, la rueda giran la página.

Para copiar con la tecla, haga clic en el punto y presione Ctrl+C. El menú o Shift+F10 abre su menú. Clica derecha un punto y selecciona **Copiar valores** para un punto de verificación, **Guardar SVG…** para un vector de dibujo o **Guardar PNG…** por una imagen. Véase el zoom y la serie visible primero. Reabre la imagen y ver el título, unidades y rango antes de colocarla en un informe externo. Para obtener datos horarios completos, se utiliza el [Registro](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Pérdidas

Utilice el **Pérdidas** gráfico para seguir los pasos de la luz solar al metro. Cada cambio se refiere a su paso. Por ejemplo, perder el 10% de 100 y luego el 10% de los 90 restantes 81. Añadir los dos porcentajes sería incorrectamente dar 80. Para explicar una diferencia entre las variantes, encuentre el primer paso en el que los valores se divierten.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transposición, reflexión y temperatura

**Modelo de transposición** Perez 1990 como punto de partida, Hay y Davies y el modelo isotrófico. Compare con el mismo tiempo si la radiación difusa importa al elegir entre una fachada de deslizamiento y un techo. **Reflectancia del suelo (albedo)** Comienza a 0.20 y es una fracción. Un cambio de valor más alto refleja la radiación. No calcula la generación de atrás para un módulo bifacial.

Para la reflexión de vidrio, ver si el módulo tiene un perfil de Modificador de ángulo de incidencia (IAM), por ejemplo, desde un archivo PAN. De lo contrario, el modelo ASHRAE comienza con b0 de 0.05. Antes de atribuir una discrepancia de la mañana a la tierra, verifique el comportamiento en la incidencia de la grasa.

bajo **Arrases**, establece la refrigeración trasera para cada subcampo para corresponder al detalle de la construcción. El modelo térmico ofrece libre circulación de aire (Uc 29), un duct ventilado detrás de módulos paralelos de techo (Uc 20) o un retro integrado aislado (Uc 15). Para una canopa abierta y un techo integrado, comparar las temperaturas de las células durante horas de alta irradiación. Una parte más aislada disipa menos calor. Verifique la pérdida de temperatura y las condiciones actualizadas en la planta.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinguir los daños eléctricos

Siga la secuencia desde la luz que llega a las células a la potencia DC. El programa separa el efecto del nivel de irradiación de la de la temperatura. Un módulo puede recibir la misma radiación anual que otro, pero pasará más tiempo en luz baja. Antes de atribuir la diferencia al tipo de módulo, verifique el comportamiento descrito en los pasos y cualquier aproximación informada para la hoja de datos disponible.

Para un edificio de paso, identifica una cinta cruzada por la sombra del almacén superior. La luz perdida y la consecuencia eléctrica para los módulos en serie son contribuciones separadas. Por defecto, el cálculo aplica el efecto eléctrico completo de la sombra. Al evaluar los optimizadores, verifique qué módulos comparte cada dispositivo y comparar la energía neta después de la conversión. Los pérdidas de dispositivos o el cliping posterior pueden absorber parte de un ganancio de ascenso.

<a id="impostare-le-perdite-di-esercizio"></a>
### - Definición de pérdidas operativas

En **Pérdidas** Comenzamos con los valores que se han mostrado en el proyecto. Una nueva configuración comienza con el 2% de suelo, la pérdida de calidad de módulo cero y el 1% de malformación. Una pérdida de calidad negativa es un beneficio. Documentar cada cambio. Para un depósito de polvo, comparar dos suposiciones anuales de suelo sin tratar una lectura después de meses de sequía como una media anual fiable.

Conservar **LID de la ficha técnica del módulo** Se selecciona para utilizar la pérdida declarada del primer año o el 1% de retroceso si no existe. Para especificar un porcentaje, clare la caja, introduzca la cifra y vea su origen en los pasos de cálculo. Evite contarla de nuevo en la degradación anual utilizada para el balance.

Las pérdidas iniciales de cable son 1.5% DC en STC y 1% AC en potencia AC. Estas son las condiciones de referencia. Los perjuicios anuales dependen de la carga horaria. Para una canopa lejos de la sustancia, introduzca estimaciones de las cálculos de cable en las condiciones correspondientes. La invailidad comienza a cero y representa una reducción global. Para un cierre de mediano de verano, evaluar las horas específicas por separado.

<a id="come-è-calcolato"></a>
## Cómo se calcula

Abra la tabla de este nombre o siga el enlace desde el panel de ayuda al paso relevante. Leer la fórmula, la explicación, las cifras y las unidades, el origen de cada entrada, el resultado y la referencia. Distinguir las opciones de diseñador de los defectos, las fichas de datos, las fuentes meteorológicas y las cantidades modeladas. Con múltiples arradas, verifique cuál orientación cada paso se refiere antes de compararlo con el total.

Cuando un paso incluye un ejemplo numérico, identifica el reloj o arregla el reloj y compara los valores sustituidos con las cantidades debajo de la fórmula. Clica derecha en la expresión y seleccione **Copiar fórmula (LaTeX)** para mantener su fuente. Incluye valores, unidades y fuentes al citarlo en una nota de cálculo.

Finalizar con **Lo que el modelo no incluye**. Si el diseño depende de la nieve, la respuesta espectral, el ganancio bifacial o las pérdidas transformadoras, identifica lo que la calculada realmente cubre y mantiene los cálculos adicionales separados. Para un inversor de múltiples entradas, verifique los datos disponibles para cada entrada antes de extender un resultado general a MPPTs individuales. Establecer cualquier aproximación que pueda afectar a la elección en el entregable.
