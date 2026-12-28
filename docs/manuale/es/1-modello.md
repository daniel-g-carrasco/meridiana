<a id="1-modellazione"></a>
# 1. Modelado

Antes de llenar un techo, identifica el avión que apoyará los módulos. En **Modelado**, construye la estructura, verifica los niveles y distingue las superficies usables de las obstrucciones. El cambio a **Instalación** para desmarcar los subcampos y desmarcar las líneas. Si una línea parece cruzar un rebote, vuelve al modelo y verifique el techo antes de reducir el número de módulos.

Para una nueva encuesta, comience con el sitio y una dimensión de control. Si recibe un modelo, comienza con la previsión de importación y véase la posición del techo frente a la encuesta. Utilice un archivo separado para probar cambios en el edificio. Las variantes dentro de un proyecto comparten edificios y obstáculos.

<a id="verifiche-e-disposizione-dei-pannelli"></a>
## Control y panel de diseño

Usar **Ver > lado a lado** para dibujar en el plan mientras verifica la ubicación de la selección en 3D. Ctrl+Shift+2 expande el plan, Ctrl+Shift+3 la vista 3D. Repita el comando para restaurar ambas vistas. Si pierde el modelo mientras zooma, mude el indicador en la vista afectada y presiona F para el marco de la selección. Clare la selección y repita para que todo se ajuste. Si la barra de menú está oculta, presiona Alt para revelarlo. **Botones pequeños en dos filas** Reduce la anchura de los grupos de barra de herramientas. Encuentra grupos que aún no se ajusten a **Más**.

Elegir **Seleccionar** (V), haga clic en el objeto y leer el **Propiedades** Título: Ctrl+P). Cuando se cambia entre objetos con los mismos campos, la página mantiene su posición de rol. Verifique el nombre antes de escribir. El panel de ayuda explica el campo activo. F1 se abre **Ayuda de este campo**. Las claves de herramientas que se muestran aquí son las defectos. Cambiarlos en **Archivo de la etiqueta: Settings Keyboard**. Al editar un campo, terminar o cancelar la edición antes de presionar una clave de herramientas.

**Comprobaciones** (Ctrl+J) se abre inicialmente en **Instalación**. Haz clic en una barra de estado para llegar al primer elemento en ese nivel. Para un objeto particular, utilice su error o símbolo de alerta en el plan, en 3D o en el panel de planta. Esto mantiene la fase actual y abre el panel hasta que la siguiente fase cambie. Utilice el comando de la tabla o su botón cerrado para una elección duradera. Ctrl+Shift+M te lleva a los cheques. Leer el artículo antes de usar **Corregir la comprobación actual** (Ctrl+.) para aplicar la corrección disponible.

Meridiana recuerda preferencias por fase y layouts por forma de ventana. **Proyecto** y **Propiedades** De nuevo aparece en la startup. Windows ya está abierto para mantener sus propios arranjos. Si sólo se ve el dibujo, trate Ctrl+0. Ctrl+Shift+0 restaura el diseño de la configuración.

<a id="il-sito"></a>
## El sitio

El sitio determina el origen del dibujo y la ubicación utilizada para la posición solar y el tiempo. En **Archivo > Nuevo**, introduzca un enlace de ciudad, dirección, coordenadas o mapa. Las sugerencias como usted escribe provienen de los municipios de ISTAT incluidos y los proyectos recientes en este ordenador. **Buscar** Envíe la consulta de dirección a la Nominatim de OpenStreetMap cuando sea permitido. Para un edificio industrial, verifique el marcador contra el propio edificio. El centro de la ciudad y incluso la entrada del vehículo puede estar a una distancia del techo.

Los formatos reconocidos incluyen grados decimales, grados y minutos decimales, grados con minutos y segundos, Google Maps, OpenStreetMap y Apple links, WGS84 o ED50 UTM y Gauss-Boaga Roma40. Compare el formato y la fecha detectados debajo del campo con el bloque de título de la encuesta. Si la entrada es ambigua, corregir el detalle marcado. Si la posición parece plausible pero descuida, verifique el sistema de coordenadas también. Puedes seleccionar el punto en el mapa. Presión **Crear y dibujar** Después de este control. Terminar con la desplazar el sitio antes de dibujar, mientras que todavía puede cambiar el origen.

Abrir **Datos opcionales del proyecto** Recordar lo que ya sabes. Cada línea tiene un consejo que explica cómo se utiliza su valor. Clare un campo de tensión o de potencia o ingrese cero para marcarlo como no especificado. En el perfil italiano, la tensión guía la regla de conexión propuesta. Estos campos no afectan la posición solar o el tiempo.

En las propiedades del sitio, leer el país y el aplicado **Perfil normativo**. **Automático** Se utilizan coordenadas y fronteras offline. En el mar o en un país sin perfil, el programa utiliza **Estándar**. Tenga especial atención a lo largo de las costas y fronteras. Una elección explícita permanece fija si el sitio se mueve. Cuando reabres un proyecto más antiguo, verifique su perfil guardado. **El perfil del proyectista…** En el **Archivo** El menú identifica el firmador del informe por separado. Para Italia, verifique la región que se ha inferido desde el enderezo, en particular para la versión de los cheques de Lombardia.

En Polonia, entrar en el régimen de construcción aplicable. Si selecciona la regulación 2026, introduzca las dimensiones del sector de techo declaradas y el método de cierre de DC. En **Comprobaciones**, distinguir las comparaciones numéricas con las referencias de los párrafos de los exitosos controles documentales. Recuperar cualquier dimensión que se pierda de los dibujos de diseño.

Seleccione el régimen aplicable en las propiedades del emplazamiento. Cada perfil cubre los casos estudiados. Las normas de edificación se refieren a Viena en Austria y a Baviera en Alemania. Para Bélgica, Francia, Países Bajos, Portugal, Reino Unido, España y Suiza, lea el ámbito antes de elegir. La dirección por sí sola no determina la aplicabilidad.

Para una cubierta industrial en España, indique el tipo de intervención y compruebe las exenciones. Si se solicitan dimensiones de los grupos, obténgalas del plano e introdúzcalas en las propiedades. Deje sin declarar los valores desconocidos. Abra la fila de comprobación, consulte la referencia y distinga los límites obligatorios de las recomendaciones. El resultado solo se refiere a los datos declarados. Documente por separado la conexión, las condiciones de venta y los incentivos.

<a id="cartografia-e-riservatezza"></a>
### Mapa y privacidad

Para una encuesta local, se puede **Proyecto reservado**. La búsqueda de dirección y los anexos utilizados por Meridio permanecen en el ordenador. En **Nuevo** y en las propiedades del sitio se puede permitir mapas y PVGIS separadamente, retirar la autorización y salvar. El proveedor de mapas recibe la zona en vista y el nivel de zoom. PVGIS recibe las coordenadas. Desactivar la privacidad del proyecto restaura las preferencias generales, incluyendo la búsqueda de dirección externa.

Comprobación **Archivo > Configuraciones > Privacidad** para los servicios discapacitados en todos los proyectos. La autorización del proyecto no puede volver a la misma. Verifique el acceso MCP por separado, ya que un asistente autorizado puede transmitir los datos que lee del proyecto. Si las placas están ausentes, lea la razón en el plan antes de cambiar la fuente en **Fondo**. Reutilizar los datos disponibles, seleccionar otro mapa o seleccionar **Ninguno** para aclarar el fondo y sus advertencias. **Mapa sobre el terreno** Utiliza imágenes de mapas cachados en 3D. Verificar los niveles contra una encuesta independiente.

<a id="mettere-in-scala-una-planimetria"></a>
### Escalando un plan de sitio

Para este ejemplo, comience con un PDF dimensionado. Necesita una longitud conocida, una referencia norte y un punto que también puede identificar en el plan. Elige una línea larga con puntos finales claros. Reserva una segunda dimensión, preferiblemente a través de la primera, como un cheque. Un eje en el plano y la longitud de la columna de un techo representan diferentes mediciones.

1. Frame el área y seleccione **Importación de una imagen o PDF...**. Puedes usar PNG o JPEG. La primera página PDF se lee como imagen. Si el dibujo se encuentra en otra página o el lector PDF no está disponible, prepare una imagen de la hoja. La hoja inicialmente aparece centrada en la vista a una anchura provisional.
2. En el menú de la imagen, seleccione **A escala con dos puntos…**. Haz clic en ambos puntos finales en la hoja, incluso si la línea es diagonal, entonces introduzca la distancia real en metros. El primer punto permanece fijo a medida que la hoja entera cambia escala. Se rechazan los puntos coincidentes y las distancias no positivas.
3. Usar **Girar…** para la correcta orientación. Un ángulo positivo vuelve la hoja anticlockwise alrededor de su centro. con **Mover con dos puntos…**, seleccione la referencia en la imagen primero, luego su destino. Traducir el último porque la rotación puede mover la referencia.
4. Adaptado **Transparencia**Togo de **Mostrar** y medir la segunda dimensión con D. Si el primer punto coincide pero el error crece con la distancia, verifique las unidades y el ángulo. Si sólo una dirección está de acuerdo, busque distorsión en el escáner. La escala uniforme no puede corregir la perspectiva. Obtenga una base consistente antes de rastrear.

La imagen permanece en el proyecto. Esconde para inspeccionar el trabajo de línea por sí mismo. Para deshacerse de él, usar **Quitar** en la imagen correcta. Si calibratas la hoja equivocada, desmarca la transformación antes de continuar. Los objetos que ya se encuentran en el rastro son objetos independientes.

<a id="passo-delle-file-dal-sole"></a>
### Paso entre filas según el sol

Para comparar dos layouts en el mismo techo plano, mantenga el edificio, obstáculos, módulos y inclinaciones inalterados. En **Instalación**, seleccione el subcampo con líneas encendidas, abierto **Paso entre filas** y elegir **Según el sol**. Cambiar la ventana de diseño en una sola variante. Lea el pico calculado y cuenta las líneas completas que se ajusten. Incluso un pico más corto puede dejar demasiado poco espacio para una línea adicional.

<a id="giorno-e-ore-del-sottocampo"></a>
#### Día y horas del subcampo

El inicial **Predeterminado del proyecto** El día 21 de diciembre es del 10 al 14 en hora aparente solar, muestranse cada 10 minutos. El día o las horas de edición establece una ventana local. **Usar para todos los subcampos** reemplaza el default y limpia las ventanas individuales en un paso inadecuado. Si usted tenía la intención de cambiar sólo el techo sur, descargar inmediatamente y editar ese subcampo.

En un lugar en el norte de Italia, moverse la fecha hacia el equinox puede reducir el punto. Recalculado **Producción** y comparar la línea de sombra debajo **Pérdidas**. La ventana controla el espacio geométrico y el filtro de sombra de obstáculos. La sombra puede ocurrir en otras ocasiones del año.

<a id="connessione-e-obblighi"></a>
### Conexión y obligaciones

En el perfil italiano, abierto **Conexión y obligaciones**. Con la selección automática por potencia, comparar el nivel de tensión propuesto con la oferta de conexión. Si se distinguen, entre el nivel documentado. Por **Potencia renovable mínima**, ver la categoría de trabajo, el estado del edificio público, las huellas incluidas y los datos regionales. Un edificio duplicado durante la importación puede distorsionar la zona incluso antes de que se conten los módulos.

Entrar **Potencia contratada**, **Superficie de los locales**, **Locales** y condiciones de riesgo especiales de los registros relevantes. En [Comprobaciones](verifiche.md)Identificar los datos detrás del resultado sobre las cualificaciones de diseñador y cualquier suposición hecha para las entradas desaparecidas. Verifique una nota de precaución basada en los datos perdidos antes de utilizarlo en el informe.

<a id="gli-edifici"></a>
## Los edificios

Para rastrear un taller en un ángulo hacia el norte, seleccione **Edificio** y b) Clica los rincones externos en secuencia, incluyendo los rincones reentrantes. Observa la longitud, dirección y área mientras vas. Cerca el primer punto o haga clic derecho y seleccione **Cerrar el contorno** Al menos tres verticales. Backspace elimina el último punto y Esc cancela el dibujo. Si un lado se cortará a través del patio, regresará al último rincón confiable antes de cerrar. Verifique la huella seleccionada y el volumen en 3D.

Para una base rectangular, se puede **Rectángulo con tres clics** R) En el instrumento de dibujo. Haz clic en un cuadro, luego el final del lado de referencia, luego ajuste la profundidad en el lado requerido de esa línea. Si conoces la longitud, ponga en la dirección requerida, escriba la distancia y presiona Enter. Para ajustar la dirección de la primera página, va de vuelta y corregir esa página antes del tercer clic.

<a id="guide-e-misure-di-controllo"></a>
### Guías y verificación de mediciones

En **Precisión**, use F3 para los rasgos y F8 para el dibujo ortogonal. Los ángulos iniciales son el este y el norte. Una vez que el primer lado se atrae, las direcciones ortogonas lo siguen. Siga las guías polares, las extensiones, los paralelos, los perpendiculares y las intersecciones. El cambio mantiene la dirección y Ctrl libera el indicador. Cuando las referencias se agrupan durante una medición, Shift+right-click y seleccione un snap como: **Punto medio** para el siguiente punto. Verifique el marcador antes de hacer clic. Para trabajar a lo largo de una fachada deslizada, pulse A para **Alinear la vista con un lado…** y haga clic en el lado destacado. La restauración se remonta al norte. El edificio mantiene su orientación. Para comprobar un marcador de encuentro, haga clic derecho en el punto, abre **Coordenadas de este punto** y copiar las coordenadas de GIS locales, UTM, geográficas o decimales. Comparar valores en el mismo sistema.

En **Medir** d) Elige **Distancia**, haga clic en un cuadro y doble clic en el otro para terminar. Para un itinerario alrededor de una sala de planta, haga clic en cada cinturón y presione Enter. Lea los espazos individuales y el total al final. En el plan, regresar al primer punto para cerrar el poligono y leer su área. Para una diferencia de nivel, seleccione **Altura** En 3D, tome el pie y mude el límite vertical. Comparación de puntos finales. Un punto libre en un campo puede dar una medición aproximada.

Puedes empezar en el plan y terminar en 3D. Distinguir la proyección desde la longitud a lo largo de la cola. Un halo fin mantiene la línea visible frente al fondo. El texto sigue la línea y en 3D se sitúa en la parte visible si hay espacio. Cambiar la visión si una sólida la oscureza. Volver a **Seleccionar** Para hacer clic en una dimensión, haga clic en Shift para agregar mediciones, copiar con Ctrl+C o eliminar con Eliminar. Un clic con el controlador todavía activo añade un punto. **Quitar todas las medidas** Descarga el dibujo. Recordar las mediciones útiles antes de cerrar, ya que el proyecto no las almacena.

<a id="tetto"></a>
### Cubierta

Seleccione el edificio, SIT **Altura de alero** y abierto **Título: Tipo de techo**. En el A **Plana** paracaídas, entrar en una altura de parapete sólo si se ronda alrededor del perímetro entero en esa altura. El parapeto casta sombra en las líneas internas. Para una sección elevada a lo largo de sólo un lado, modelar un obstáculo de la extensión real. Verifique en la sección que el nivel corresponde a la superficie terminada.

Por el A **A un agua** El refugio, el uso **Elegir en planta** y haga clic en el lado bajo. bajo **Material**, ver el material y la capa propuesta para las placas, pantallas, hojas de metal o paneles. Entrar en el encuentro **Inclinación** en el campo o porcentaje apropiado. Véase el alto borde resultante en la sección. Consulte la opción de mantener la altura del ridge al cambiar el rango. Con un rebote fijo, el rebote se mueve, mientras que un rebote fijo permite que el rebote se mueva. Si la caída se reversa, verifique el lado bajo.

Para un edificio de forma L, seleccione **A dos aguas** y sobre el edificio para ver los ríos en el plan. Véase los fines de la guía propuesta en las pistas de las alas. **Cubierta a cuatro aguas** Comienza sin fines de caballos. Cada uno **Alero** generar un pico con el sello común. A **Hastial** Extendemos la pared hasta el techo. Conexión del lado numerado o uso **Elegir en planta**. Si conoces el punto alto, entré **Altura de cumbrera** y leer el derivado. Mira donde se reúnen los montes y las valleas. En una recesión, un lado que no puede formar un final de la guapa sigue siendo un eje y el panel explica por qué. Si la salida se cruza, corregirlo antes de evaluar un techo que ha permanecido plana.

Para proyectos que presentan formato 9 con huellas irregulares, ver el aviso de apertura. El techo ahora sigue la línea de salida y cada subcampo se asigna inicialmente al campo debajo de su centro. Verifique los dos extremos de las líneas largas.

<a id="colmi-decentrati-e-falde-libere"></a>
### Riesgos de descuento y plazas libres

Para dos pistas con diferentes rutas, usar **Cumbrera** (C) En el **Faldón** El menú Clica el inicio dentro del edificio, establece un nivel por encima del eje y rastrea el rebote donde la sección lo muestra. El triángulo del punto medio y la ayuda perpendicular de la mancha con un arreglo central. Para un recuento de descuento, en lugar de hacer referencia a la encuesta. En un L, incluye el cinturón y presiona Enter para terminar. Si los segmentos no pueden definir los plazos, corregir el último punto con Backspace o construir cada avión por separado.

Para un techo de pieza, seleccione **Faldones dibujados a mano**. Usar **Faldón** (P) para cerrar cada salida dentro del edificio. Pon el lado de la uva, nivel y la cola o la cola para cada uno. Compare la profundidad indicada con la distancia transversal encuestada. **Intercambiar alero y cumbrera** Correción de un avión que se enfrenta al camino equivocado. Si dos plazas deben reunirse, se puede **Unir los faldones en una sola cubierta** y ver los niveles resultantes a lo largo del borde compartido. Para un verdadero cambio en el nivel, mantenga los aviones separados donde no deben reunirse.

con **Seleccionar**, seleccione el edificio y atraer un punto de recorte en el plan. Para cambiar su nivel, haga clic en la vertical en 3D o atraer verticalmente. La dimensión sigue el drag y aparece una previsión encendida en el plan. Use Ctrl o Shift para seleccionar varias vertices. Un nivel absoluto los lleva a la misma altura. Un valor firmado aplica el mismo descuento y conserva las diferencias. Si un riego de deslizamiento se convierte en horizontal cuando lo levante, deslizarse y utilizar un descuento.

La primera edición directa de un ridge automático puede convertir el techo en placas manuales adjuntas. Si las vertices no son coplanares, verifique cuántas partes se reportan en el panel y cuáles lleva el subcampo. Moverse un cuello en un techo plano puede inclinar todo el avión. **Hacerlo horizontal** devolver los rincones a la altura del águila. Usar **Hacerlo inclinado** En el menú de contexto para formar placas separadas. Si las verticales están ausentes, desbloquear la caja de sección.

Cuando dos lados deben compartir un punto final, abrir el menú en la parte superior para mantener, seleccionar **Soldar con…** y elegir el segundo. El segundo se mueve al primero en plan y elevación. **Parte** Conserva la posición y permite editarse separadamente. Si un cambio de nivel se envuelve en un punto y la encuesta confirma un solo avión, **Volver a un solo plano** Elimina los niveles individuales en la parte cubierta. Verifique el resultado de la aguja y la espina. Para un despliegue vertical uniforme **Elegir todas las esquinas** y **Subir o bajar…**.

<a id="schiene-dasino-e-locali-tecnici"></a>
### Bandas y habitaciones de plantación sostenidas por Saddle

Para un taller con repetidos bailes, seleccione **Bandas a dos aguas**. Sitio **Cumbrera de las bandas** y **Dirección de las bandas** respecto al norte. Para tomar la dirección de la encuesta, utilizar **Trazar en planta** y haga clic en dos puntos a lo largo de la misma bahía. Introduce la anchura de banda y la columna, la anchura de canal y la profundidad debajo de los lados adyacentes. Usar **Desfase del patrón** Alinear el primer canal con la encuesta. Si el primer partido, pero el último deslizamiento, corregir las largas o llevar. Cada banda crea dos plazas y cada canal uno. Verifique las cuentas y cortes de ancho antes de crear múltiples áreas.

Para los servicios de techo, use B para dibujar un segundo edificio completamente dentro del primero. Meridiana crea una habitación de plantas. Comprobación **Se apoya en**, **Altura de base** y el ojo, sobre todo en una columna. Moverse el edificio principal lleva la habitación con ella y su huella excluye los módulos debajo. **Parte de** grupos de cuerpos bajo un nombre común y datos de fuego. Si la habitación parece subir del suelo, corregir su soporte y comprobar una salida de proyección.

<a id="edificio-da-modello"></a>
### Edificio desde una plantilla

En **El edificio de la construcción de un templado...**También disponible en **Plantilla**, elija un rectángulo, L, T, U o trapezoide. Para un almacén de forma U, fija las dimensiones exteriores y la recesión mientras ve la previsión. Ajuste la rotación hasta que el patio se abre en la dirección derecha. Presión **Colocarlo en planta** y haga clic en el ángulo sudoeste previsto. Consulte la anchura del patio y las longitudes de alas debajo **Lados**. Para una apertura asimétrica, ajuste el lado individual antes de definir el techo.

<a id="dal-modello-dellarchitetto-ifc"></a>
### El modelo del arquitecto (IFC)

Abrir **Archivo de la etiqueta: Importación de un modelo IFC.** o **De IFC** En el **Edificio** El menú. Para un complejo con un taller, caminos y servicios, tengan el IFC2X3 o IFC4 `.ifc` o `.ifczip` archivo, un plan de referencia, dirección norte y al menos un nivel conocido. Siga los avances en la barra de empleo. Puedes cancelar la lectura. Si el proceso alcanza su límite de tiempo o memoria, solicite una exportación menor con los techos, estructuras y obstáculos relevantes. Un archivo de servicio solo puede proporcionar ningún edificio. Por el A `.rvt` El archivo del diálogo puede identificar la versión Revit y explicar cómo obtener un IFC. No puede leer la geometría de Revit directamente.

1. Revisa los cuerpos, los planes de techo, obstáculos, aproximaciones y omisiones. Cuando se faltan los techos, el lector puede reconstruirlos desde placas o paredes. Compare la altura resultante con la sección. Misturar una placa interna para una terraza afectaría a cada nivel posterior.
2. Si las referencias de geometría STEP están faltando, identifica qué partes se han desplazado. Si la geometría no se puede mostrar, la previsión explica el problema y bloquea la importación. Incluso cuando puede continuar, desmarca el diseño en la superficie afectada hasta que haya comprobado las lacunas.
3. Para una revisión inicial, elija sólo los techos y lo que está sobre ellos. Para seguir una máquina compleja, elija un cuerpo por grupo, o uno por elemento para distinguir obstáculos adyacentes. Filtrado por edificio, servicios o ambos. Cuando esté disponible, restrinja los talleres y atrae un rectángulo en la preview para aislar la zona de interés. Verificar los elementos sin asignaturas de almacenamiento también.
4. Para la sombra, seleccione líneas con altitudes, geometría por encima de los módulos dentro de las distancias ofrecidas o el modelo entero. Una canopa de proyección o una máquina suspendida puede admitir la luz debajo. Evaluar si una salida sólida representa la situación. El modelo completo toma más tiempo para contar. Verificar el terreno de pantalla separadamente, especialmente cuando en gran medida hace que el edificio parezca pequeño en el marco.

<a id="posizionare-e-controllare-un-ifc"></a>
### Poner y comprobar un modelo IFC

bajo **Dónde van los edificios**, para un archivo georeferenciado comparar la ubicación propuesta con el sitio. Mantenga el sitio y utilice las coordenadas de modelo o, cuando se ofrece, mover el sitio al modelo. Si la conversión de mapa y **Verdadero** No se acuerda, comparar el ácido Y del archivo con la encuesta norte antes de elegir. Un dirección de muestreo o las coordenadas de muestreo en el modelo son infiables. Sin referencias fiables, utilice el origen del sitio o la ubicación manual.

Presión **Añadir el modelo**. Para la colocación manual, siga la salida previa en el plan. Llevándolo a un rincón conocido, mantenga Ctrl para evitar los desechos no deseados y use R o Shift con la rueda para orientarlo. Para la colocación numérica, presiona C y véase el sistema seleccionado, si UTM, latitud y longitud o coordenadas locales. Si la distancia indicada es excesiva, comproba el sistema, las unidades y la origen. Póngase en contacto con el sitio o pulse Esc para cancelar. Una previsión de la cubierta roja llama a una decisión sobre si sustituir una encuesta preliminar, colocar un cuerpo al lado de ella o mantener ambos. Si no está claro, vuelve a la ubicación.

Después de la colocación, verifique dos rincones ampliamente separados, ondas, parapectos, niveles de base y el suelo al pie del edificio. Compare los basementos y las altitudes absolutas con el cero reconstruido. Permite que la geometría 3D detallada se carga. Los aviones de apoyo derivados y obstrucciones pueden estar escondidos debajo de la geometría original para evitar que se los dibujan dos veces. Aún se vea las exclusiones en el plan y las áreas auxiliares inicialmente vacías. Ctrl+Z evita la importación en un paso.

Renomear el modelo importado con F2 en el árbol. Si un cuerpo está ausente de la lista principal, expandir **Otros cuerpos** antes de repetir la importación. Si un complejo llega a tantos cuerpos, **Los cuerpos del modelo son un solo edificio** Los grupos en el grupo seleccionado. Antes de corregir sólo un cuerpo, ver **Se mueve con el modelo importado**. Descarga para mover ese cuerpo de forma independiente y comprobar la alineación después. Cuando se devuelve el trabajo a través de **Archivo > Exporta el modelo como IFC4...**, distingue el modelo entero, la planta solo y añade al archivo de fuente cuando esté disponible. Conserva el original. Verificar el sistema de coordenadas, los identificadores de módulos y las líneas. Los aviones auxiliares son las referencias virtuales. Las propiedades exportadas no crean automáticamente familias nativas en el software BIM.

Para identificar una máquina suspendida que parece tocar el techo, se puede **Propiedades IFC** en la barra de herramientas 3D una vez que la geometría del modelo esté disponible. Haz clic en la máquina y comparar el título y las propiedades con el elemento esperado. Si selecciona la cajada delante de ella, mover el corte o cambiar el punto de vista. Esc clarifica la selección. Descarga la inspección para reanudar los objetos de edición del proyecto. Si el panel solicita otra importación, retire el archivo de fuente antes de atribuir propiedades al elemento.

<a id="riprendere-un-progetto-pvsyst"></a>
### Comenzando con un proyecto PVsyst

Mantenga el `.PRJ` el proyecto y sus archivos variables, por ejemplo `.VC0` y `.VC1`En el mismo folleto. Elegir **Archivo > Importación de un proyecto PVsyst ...** (Ctrl+I), selecciona el proyecto y vea las variantes seleccionadas. Si la lista es vacía, véase los nombres y las carpetas. Presión **Leer las variantes**. Repita después de cualquier cambio de selección. Compare el sitio, las orientaciones, los arándanos y los componentes en la previsión con la variante que intenta utilizar. Los datos de revisión marcados como leídos, aproximados, no importados o faltantes antes de elegir **Crear el proyecto**. Verifique cualquier escena importada en el plan, luego cuenta módulos, inversores y pérdidas. Para introducir un solo fichero de datos, utilice el [Catálogo](2-impianto.md#il-catalogo-dei-prodotti).

<a id="lati"></a>
### Lados

Para extender un cuerpo rectangular, seleccione la salida y cambie la longitud de **Lados** o doble clic en la dimensión del plan. El punto final y la parte siguiente se mueven juntos. Para configurar la fachada entera, atraer el lado paralelo a sí mismo, escribir el descuento y presionar Enter. Véase los rincones adyacentes. Si la salida desaparecería o se cruzaría, reducir el descuento o primero ajustar el vertex que limita el cambio.

Para agregar una recesión, haga clic derecho en el lado y seleccione **Añadir vértices en este lado**. Insertar uno en el punto indicado o dividir el lado en dos, tres o cuatro partes iguales. Descargar verticales para las referencias de encuentro, manteniendo Ctrl para movimiento libre. Después de la trayectoria, el uso **Escuadrar las esquinas** (Q) en ángulos cercanos a la derecha. Verifique el diagonal y cualquier camufla intencional. Si el cuadrado los ha cambiado, los puntos individuales son inadecuados y correctos.

<a id="spostare-e-ruotare"></a>
### Movimiento y rotación

con **Mover** (M), tome el objeto seleccionado o haga clic en el que se mueve. Seleccione un punto de base y su destino. Véase la previsión antes del segundo clic. Para traducir a lo largo de una dirección, punto, escriba la distancia y presiona Enter. Tab se desplaza para llevar desde el norte. También puede entrar en los componentes oriente y norte separados por un semicolo. El paso normal es un metro. Ctrl permite movimiento libre. Para un ajuste fino, las rayas se mueven 10 cm, Shift un metro y Ctrl un centímetro, siguiendo las direcciones de la pantalla incluso en un plano rotado.

dentro **Mover**Presiona R para **Girar**. La rotación es alrededor del centro a menos que establezca primero un punto de base. Moviendo en 5 pasos, mantenga Ctrl para ajuste fino o Shift para giras cuartos, o escriba el ángulo. Fuera del comando R vuelve a la recta de dibujo. Toma la manzana central para mover o la manzana más norte para girar. En 3D, use las arenas orientais y noreste, el mano XY o el anillo. El tipo de un número abre un campo por el manual. Esc cancela la previsión, luego abandona la herramienta.

Para copiar, mantener Alt al último clic o librar, incluido en 3D. En el plano se puede presionar C durante un movimiento. Verifique el árbol para el original y inspecte lo que contiene la copia. Moverse un edificio lleva sus plazas libres, exclusiones y subcampos con él. Véase otras variantes. Un subcampo rota en su plan de techo incluso en el plano, tomando cualquier azimuth explícito con él. Si dejaría el campo, cambiar el pico o reducir el ángulo.

Para replicar un layout en la capa opuesta, use **Copiar** y **Pegar** El menú de contexto del subcampo. Siga la previsión, véase el nombre de soporte y haga clic en el destino. Esc cancelará la ubicación. Un avión similar puede mantener líneas manuales mientras que un otro rasgo puede requerir un nuevo arreglo. Las líneas no se copian. Si una parte de la zona proyectaría más allá del techo, traer toda la salida dentro antes de confirmar. Para transferir el uso original **Cortar** y ver los restos de las conexiones en la zona de fuente.

<a id="prevenzione-incendi"></a>
### Bomberos italianos

En el perfil italiano, completo **Bomberos italianos** en el edificio afectado. Buscar por número o palabra clave, por ejemplo, la entrada de lista italiana para las garas. Compare la descripción, el límite y la página que se muestra con los registros de proyectos. Meridiana permite la bandera de control y ofrece el **Categoría** Entra en el sitio, selecciona el único cuando único. Si hay varias posibilidades, necesitas los detalles de la actividad. **Sin actividad sujeta a control** También se limpió la categoría. En los proyectos que predan formato 24, **Sujeto, actividad sin especificar** Mantenga la bandera para su finalización.

En **Comprobaciones**Revisar las notas para el informe. En el plan inspecciona los recortes, grupos, corredores y espacio alrededor de las abiertas y equipos. Distinguir las instalaciones montadas y integradas. El menú de techo le permite añadir bandas de fuego como obstáculos en este techo o todos los techos relevantes. Verifique primero el alcance, luego inspecte las exclusiones creadas. **Forjado de cubierta resistente al fuego** El registro de la condición declarada. Las paredes de compartimento subyacentes no aparecen automáticamente. Cuando una cinta debe permanecer clara, rastrearla del dibujo como una exclusión explícita. La insolación, la firma y la documentación requieren controles fuera del dibujo.

<a id="controllo-in-3d-e-sezioni"></a>
### Inspección 3D y secciones

Para inspeccionar un paseo por encima de una línea, abierto **Archivo > Configuraciones > Navegación** y leer los gestos para el estilo activo. En estilo CAD, traiga con el botón medio para pan y use los botones medio y izquierdo juntos para orbitar. Zoom con la rueda. Haz clic en un rostro cubano para una vista recta o un borde o rincón para una vista oblique. Hover destaca la región mientras que mantiene su nombre legible. Double-click para ajustar el dibujo.

Los controles de visión junto al cubo incluyen **Ir a Inicio**, **Proyección paralela**, **Ajustar al dibujo** y **Fijar esta vista como Inicio**Se sigue con controles de sección y zoom. Pin una vista oblique para recordarlo con Home. Permite la proyección paralela para comparar las alineaciones y ver que el botón permanezca presionado. En una vista estrecha, mira debajo del cubo y ronda la barra horizontalmente.

Permite **Caja de sección** En la barra de herramientas o con Ctrl+Shift+X. Lleve las caras con las seis manos hasta que el corte pase por el paseo y los módulos. Orbit para recuperar una manzana deslizada. Para un baño oblique, activar la rotación de la caja y atraer en la vista. Antes de sacar, seleccione el ácido con X, Y o Z. Si conoces el ángulo, introduzca y presione Enter. **Ver la sección** Se vuelve la visión hacia el corte y **Volver a la vista anterior** Restablecer el marco.

Con la geometría IFC visible, seleccione **Alinear con arista o cara**. Para una elevación, seleccione la cara y ver el lado sugerido en la previsión. Usar **Apoyar en el punto** para poner el corte en la superficie o **Solo orientar** cambiar de dirección sin solicitar la ubicación. Para una huella, seleccione el borde y el ácido. Usar **Invertir** Si la dirección se reversa. Confirmar la posición y inspeccionar las maneras en los nuevos ángulos. Con la caja activa en la vista 3D, Ctrl+Z y Ctrl+Y actúan en la historia de la sección.

Esc cancela el gesto actual. **Restablecer la caja de sección** (Ctrl+Shift+Y) restaura los límites originales y la orientación. Desactivar la sección para ver todo el terreno, edificios, geometría IFC, módulos y mapa. Si un obstáculo se pierde sólo en la sección, verifique el corte antes de dibujarlo de nuevo.

<a id="pensiline-per-parcheggi"></a>
### Parking de canopías

En **El parque de estacionamiento de la canopa...** Comenzar con dimensiones de ba y espacios por rango. Elige una línea con una sola columna para una barra fronteriza o dos líneas de atrás a atrás para una isla central. -Contactar claramente la altura, la espalda y la rotación. Compare las columnas cantilever en una línea con las columnas en dos líneas. Introduce las columnas por línea o vea la propuesta. Véase la página de acceso en la previsión y inspeccione las pistas y columnas relativas a las líneas de tráfico en 3D.

Si la red de módulos es conocida, utilice **Insertar módulos** y elegir el producto, orientación y líneas. Si la red supera el espacio dentro de las margen, reduce las líneas o cambia la orientación. Para establecer la huella de pie primero, colocar la estructura de bar en el plan y cambiar a **Instalación**. Clica derecha en la canopa en el plano o en 3D, seleccione **Módulos sobre una marquesina…**Verifique el nombre y seleccione **A lo largo de la pendiente** o **A lo ancho de la pendiente**. Configura el intervalo de módulo, sobrehang **Más allá de la estructura** y **Borde libre**Y luego confirmar. Inspeccione el subcampo en cada rango y ambos aspectos antes de proponer las líneas. Las manchas y las columnas contribuyen a sombrer y aparecer en el informe y IFC. El tamaño estructural está fuera del cálculo.

<a id="terreno-e-tavoli-fissi"></a>
### Ratas de tierra y fijos

Para un plot abierto, distinguir un límite para llenar de un curso predefinido de estructuras. Para el primero, dibujar una zona de tierra en **Instalación** y elegir [El montaje](#montaggio). Para el último, abierto **La “cortina” de los rayos de tierra...**. Comienza con una racha, usa **Elegir módulo…** y establecer orientación, módulos por rango, líneas a lo largo de la columna y las franjas. Verifique la profundidad y la profundidad en la previsión. El cambio de orientación cambia las dimensiones efectivas y puede poner el último rayo fuera del plot.

Clica la altura de la parte baja para subir o bajar el rayo entero. Elige la punta alta para mantener la punta baja fija y cambiar el rango. Sete azimuth y aumento **Número de estructuras** Más allá de uno para permitir **Paso entre filas**. Si añadir líneas causa sobrelap, leer el mínimo mostrado y aumentar el punto. La previsión mantiene el último acuerdo válido hasta que se corregirá. Elegir si se **Insertar módulos**Confirmando y colocando el grupo.

Para una revisión, seleccione el grupo y utilice **Editar las estructuras fijas en suelo…**. Verifique el número y el punto conservados en grupos mayores también, luego ambos extremos de la huella revisada y la elevación de la baja margen. En el suelo de la columna comparar varias secciones con los niveles de encuentro. La exhibición del terreno IFC no garantiza que una carrera regular siga cada cambio en el nivel. Cuando las secciones necesitan diferentes elevaciones, el modelo ronda separadamente y verifica las bases y las transiciones externamente.

<a id="il-sottocampo"></a>
## El sub-campo

Un subcampo se une a un modelo de módulo y se ronda a una superficie. En **Instalación**, primero decidir si mantener un límite usable o definir la red directamente. Con nada seleccionado, establezca el **Implantación predeterminada** para los futuros subcampos. Para reutilizar una solución existente, seleccione el subcampo de muestra y seleccione **Usar como predeterminados**. Verifique el primer nuevo alojamiento, especialmente cuando se mueve del techo al suelo.

1. Para ocupar una parte específica, utilizar **Implantación** y S. Ruta alrededor de las posiciones del módulo previsto y vea la previsión antes de cerrar. La línea de salida resultante se ajusta a los módulos de forma estrecha. Comenzando dentro de una zona existente puede agregar módulos utilizando su producto y montar. Si el gesto se fusionaría con dos áreas separadas, cortarlo y trabajar en uno a la vez.
2. Para estudiar alternativas, abriendo el **Implantación** Menú o clic derecho en el techo y seleccione **Superficie con implantación automática**. Cerrar el límite vacío, seleccionarlo y definir el módulo, montaje, margen y potencia de objetivo opcional. Presión **Rellenar**. **Vaciar** Elimina el layout y mantiene el límite. En una zona automática con módulos removidos manualmente, **Rellenar** Puedes restaurarlos. En un área ya completa, lea la razón junto al comando discapacitado.
3. Para un techo de hip, seleccione **Un subcampo en cada faldón** de la mesa del techo. Verifique las superficies triangulares donde una tabla completa puede no se ajuste. Si una zona cruza dos pistas, comparar el campo indicado con la sección y utilizar **Dividir en la cumbrera** Cuando está disponible. Consulte ambas partes y sus orientaciones. Si el menú ofrece **Salir del grupo**Separar el subcampo antes de moverse por sí mismo.

Para varias áreas vacías agrupadas en un único cheque, revisar la lista antes de elegir **Rellenar todos**. Un Ctrl+Z puede enjuagar todo el contenido. Espera que el anuncio de la colocación se clarifique. Las figuras mostradas en el momento pueden describir el dibujo anterior. Leer el número de módulos, Po,cc potencia, azimuth y tilt, luego el punto, la brecha clara, el ángulo límite y los grupos donde está presente. Si los módulos están faltando, primero comprobar el espacio usable y luego [Exclusión](#le-esclusioni).

<a id="piano-di-posa-ausiliario"></a>
### Plano de apoyo auxiliar

En una superficie IFC, el límite puede estar correcto mientras que el avión reconstruido pierde los brackets. Localizar la zona auxiliar reportada en la importación o seleccionar un subcampo existente. bajo **Plano de apoyo auxiliar**y capaces **Usar un plano de colocación independiente**. Introduce la elevación en el centro de la zona, el avión tint y azimuth desde el sur, positivo hacia el oeste. Un nivel medido en la parte baja se diferencia de la elevación central. Derive el último de la sección antes de entrar.

Rellena la zona si está vacía y compara las descargas en ambos lados en la sección. Si un lado penetra el techo, verifique el signo de azimuth, la columna y la fecha vertical. El avión se mueve y rota con el subcampo. Desactivando la instalación, restaura las referencias de edificios y plazas originales mientras conserva los parámetros. El modelo recibido permanece inalterado.

<a id="le-file-a-mano"></a>
### Ratas por mano

Para llenar una barra estrecha, use **Fila de módulos** y la L. Haz clic en el comienzo del borde delantera y luego su final, o escriba la longitud y presiona Enter. Ver qué lado ocupa la línea. Puedes rastrear la línea en el reverso. En un diseño existente, la línea utiliza el módulo y el montaje del subcampo. Verifique los defectos para una primera colocación. Una línea roja puede permanecer en el lugar incluso sobre una luz de nieve. Undo o cortarlo y ver la limpieza de ambos lados.

Para colocar un producto diferente al lado, seleccione **Row > Row en una nueva zona**. Configure el módulo y monta para nuevas áreas y comience en un espacio claro junto al primero. Consulte los subcampos separados en el árbol. Si la nueva ronda se une a la anterior, desmarca y comienza más lejos utilizando el nuevo comando de área. Los primeros permanecen en el lugar.

Haga clic una vez para seleccionar un módulo y otra vez en el mismo módulo para seleccionar la línea. Alternativamente, haga clic derecho y seleccione **Seleccionar la fila**. Tragar la cuarta final para prolongar o cortar la línea o utilizar el comando de menú correspondiente. Moviéndolo con M, incluido en 3D, y verifique que permanece dentro de la zona. **Añadir una fila detrás** Añade un pico detrás de la última línea. Lea la selección antes de presionar Eliminar, ya que el desmantelamiento de la línea remove todas sus posiciones.

La primera edición de la línea manual mantiene el arranjo alcanzado. Los cambios posteriores de la pista no realicen automáticamente las líneas. **Comprobaciones** banderas, margen, sombra y, cuando se aplique, grupos y corredores. **Volver a colocar automáticamente** Se pide confirmación porque reconstruye las líneas. Las omisiones individuales permanecen donde existe una posición correspondiente. Use Ctrl+Z si pierde una corrección necesaria. Un nuevo modelo de dimensiones similares puede permitir la adaptación automática. Si se ofrece una elección entre adaptar y colocar de nuevo, verifique cuál conserva alineación con la restricción física.

<a id="correggere-singoli-moduli"></a>
### Adaptación de módulos individuales

Para acceder a un hatch, haga clic en los módulos. Ctrl-click se encuentra en el módulo de selección. Drag la izquierda a la derecha para incluir sólo objetos completamente cerrados, la derecha a la izquierda para incluir cualquier cosa tocada. Para una salida irregular de la mancha, mantenga el botón izquierdo aún antes de sacar con la mano libre. El inicio del accidente determina la regla de selección. Para cambiar de paneles a líneas, haga clic derecho y seleccione **Seleccionar sus filas**. Verifique el número y presione Eliminar una vez. En el menú de contexto se distingue el módulo de eliminación de la eliminación de todo el subcampo. Para restaurar una posición, haga clic derecho en la franja y use **Añadir un módulo aquí**. Incluso más allá del final de una línea corta, el comando añade sólo un módulo si la zona tiene espacio.

Para girar un panel junto a un chimney, use **Separar la fila**. **Separar las filas** extender la operación a la subcampeón. Las posiciones se convierten en líneas independientes. Para una posición de módulo único, doble clic o girarlo a 90° y moverlo. Para las estacas y pares, primero ver qué contiene una posición. Los identificadores conservan las referencias de la línea y la omisión cuando sea posible. Siempre inspeccione la ruta eléctrica después de un cambio de geometría, especialmente si se ha retirado un módulo del medio.

<a id="montaggio"></a>
### Montaje

Antes de cambiar **Montaje** en una planta de cableado, uso **Archivo > Salva como nueva revisión** y ver la superficie. La propuesta distingue el suelo, el techo plano y el campo de deslizamiento. En los defectos, **Cubierta plana hasta** El control de la propuesta inicial, mientras **Inclinación máxima para filas inclinadas y este-oeste** Limitaciones de las opciones disponibles. Si una montaje está ausente, verifique el plano seleccionado y la pista medida antes de ajustar los defectos. No hay editor de layout de elevación para fachadas verticales.

- **Coplanar sobre el faldón**. En un techo de hoja de metal, seleccione el retrato o el paisaje, rellenar y comparar la caída en sección con el eje. La superficie determina el plano de los módulos. Para una caída reversa, verifique primero el techo.
- **Integrada en la cubierta (BIPV)**. Describe la parte que reemplaza la cubierta y seleccione la montaje integrada. Verifique las articulaciones y las líneas de flush y lee los controles específicos. Recuerda cualquier sección montada sobre la cubierta por separado, incluso en el mismo cuadro.
- **Filas inclinadas, ancladas**. En una terraza de techo, elija el módulo de la inclinación y azimuth. Borrar **Automático** para un valor explícito y leer la convención de campo, desde el sur con el oeste positivo. Configure el cuadro y comparar el borde alto con la siguiente línea en la sección. Si la línea se encuentra en otro lugar, verifique si ha entrado un portador medido desde el norte.
- **Filas inclinadas, lastradas**. Mantenga la misma geometría para comparar una solución balastada. Revisión de espacio, sombra y alerta de restricción de módulo en **Comprobaciones**. El dibujo no mide el balast o verifica el disco.
- **Parejas este-oeste**. En un techo adecuado o en el suelo, seleccione el montaje antes de usar **Rellenar** o **Fila de módulos**. Verifique las dos arenas que caen de la riga, el aislamiento entre los pares y las margen de ambas metades. El cálculo utiliza la franja de ridge y el aislamiento entre los pares. Para convertir una línea única existente, primero cambie el montaje subcampo. Verifique si la propuesta eléctrica separa los dos aspectos.
- **Filas en suelo**. Describe el plato fuera de las huellas del edificio, verifica la referencia del suelo y orienta la primera línea. Configure brechas entre las mesas y ver el campo en la parte más estrecha. Si aparece un montante de techo, busque un edificio debajo de la zona. Para el uso de estructuras dimensionadas [Rackes Físicos](#terreno-e-tavoli-fissi).
- **Marquesina o carport**. Comenzamos con el [estructura](#pensiline-per-parcheggi), verifique el avión sobre cada línea de espacios y verifique que módulos siguen el soporte. Para cambiar la capacidad de aparcamiento, edite primero las barras, luego recoge las líneas de fusión.

<a id="moduli-per-tavola-in-altezza"></a>
### Módulos por mesa, a lo alto

Para una tabla 2V, seleccione los módulos de retrato y **Módulos por mesa, a lo alto** para dos. Esta dimensión se lleva a cabo a lo largo de la línea de módulo. Póngase la distancia a lo largo de la columna. Compare secciones antes y después, ya que tanto la profundidad y el ascenso cambian y el campo solar puede aumentar.

Usar **Módulos por mesa, a lo largo** Dividir la línea en grupos repetitivos. El cero tiene continuas líneas. Entrar en el **Entre mesas** El problema es que se inspecta la última mesa antes de un obstáculo. Si un grupo entero desaparece, verifique el espacio para el grupo completo incluidos los joints. Una posición de reserva puede ser insuficiente.

<a id="la-posa-dei-moduli"></a>
### Colocación de los módulos

En **Colocación de los módulos**Compare las alineaciones en una zona automática trapezoidal. con **Alineados**, la elección inicial, las líneas comparten una red cuyo origen favorece el número de módulos. Inspeccionando las columnas a lo largo del borde diagonal. con **Desplazados medio módulo** Una línea puede ganar espacio cambiando la mitad de un módulo en relación con su vecino. con **Libre**Cada línea utiliza su propia espalda y puede estar más lejos que el pico. Compare los fines de línea y la continuidad del acceso así como el total.

Un subcampo más antiguo marcado **Tal como se guardó** Mantenga su arreglo hasta que cambie el modo. Verifique manualmente las posiciones omitidas, que permanecen excluidas donde la nueva red repite un módulo. Si el alineamiento no está disponible, comprobe las líneas manuales antes de decidir si dejar de nuevo.

<a id="potenza-richiesta"></a>
#### Potencia pedida

Sitio **Potencia pedida** en kWp para acercarse a un objetivo, que el resultado puede superar. Por ejemplo, 45 kWp dividido por 475 W por módulo da alrededor de 94.7. Con suficiente espacio y posiciones únicas, 95 módulos dan el valor más cercano, redondeado a 45.13 kWp. Un tie favorece el valor más bajo. Para un cierre de proyecto estricto, ver el resultado y reducir el objetivo si es necesario. El espacio disponible se utiliza.

Elige dónde tomar las líneas. Comience en la orilla o arrijete para mantener el lado opuesto claro. La opción menos sombria compara grupos contiguos, permitiendo una última línea parcial y favorecendo el frente en una línea. Estima las sombras de obstáculos en la ventana de diseño y en el mismo día extendidos por dos horas en ambos extremos. Entonces, ver el año en **Producción**. Las tablas y módulos en una sola posición permanecen juntos. Las omisiones manuales no se cuentan. Si falta espacio, lea la capacidad máxima y el déficit.

<a id="distanze-e-margini"></a>
### Separaciones y márgenes

Abrir **Separaciones y márgenes** Identificar los puntos finales de la distancia que se cambia. Los valores de inicio ordinarios son 2 cm entre los módulos, 2 cm entre las líneas de flujo, 0.5 m desde el borde de la zona y 0.3 m entre las tablas. Verifique los valores de subcampo reales como los defectos de proyecto pueden diferir. Si el perfil aplica rutas o corredores adicionales, revisión [Bomberos italianos](#prevenzione-incendi) antes de reducir el margen.

<a id="dal-bordo-dellarea"></a>
#### Desde el borde de la superficie

**Desde el borde de la superficie** Reserva espacio dentro del poligono usable. **Desde el perímetro de la cubierta** Se refiere a la frontera del techo. Para los subcampos adyacentes, ver el límite interno y la distancia de las ondas separadamente. Si tragas módulos directamente, la línea de salida sigue la red y la margen interna no tiene efecto. Si el recorte del perímetro consume la zona, verifique la forma y las unidades antes de cambiar el límite.

<a id="tra-le-file"></a>
#### Entre filas

En las montañas de flush **Entre filas** Es la diferencia entre las secuencias sucesivas. Distinguirlo de la articulación entre módulos en la misma mesa. En las líneas manuales, los intervalos de módulo y de línea pueden mover los módulos seleccionados o todos los módulos si no se selecciona. Verifique la selección antes de confirmar. Las margen y las divisiones de la mesa se aplican a nuevas líneas o en relajamiento, dependiendo del tipo de salida.

<a id="passo-delle-file"></a>
### Paso entre filas

Para las líneas individuales de la punta o de la tierra, leer la distancia entre los puntos correspondientes en las líneas sucesivas en la sección. Pitch incluye profundidad proyectada y brecha clara. con **Según el sol** La diferencia depende de la orientación, el ascenso y [Día y horas](#giorno-e-ore-del-sottocampo). con **Paso fijado**Introduce el espacio de diseño. Si es menor que la profundidad, el intervalo calculado se detiene a cero. Comparación de los plazos reales y solicitados.

con **Relación de ocupación del suelo** (GCR), el programa divide la dimensión de la mesa a lo largo de la barra, incluidos los hallazgos, por la relación especificada. El valor inicial es 0.5. Verifique el ángulo límite después de cada cambio. Evite derivar esta relación dividindo la superficie total del módulo por toda la zona del sitio, que incluye carreteras y exclusiones.

<a id="fuori-dalle-ombre-degli-ostacoli"></a>
### Fuera de las sombras de los obstáculos

Con un banco de chimneos al sur, grabar el cuadro inicial y permitir **Fuera de las sombras de los obstáculos** en una zona automática. Compare la brecha creada detrás de los chimneos para la ventana de diseño y el número de módulos perdidos. En las líneas manuales, leer los avisos y ajustar las posiciones afectadas. Si **Comprobaciones** sugieren el filtro, comparan la energía anual con y sin esos módulos también. Una pérdida de porcentaje menor puede coincidir con una energía total menor.

<a id="le-esclusioni"></a>
## Las exclusiones

con **Zona de exclusión** (X), rastrear una luz de nieve, ventan de humo, apertura, máquina o ruta de acceso. Elige el tipo en las propiedades y establezca una limpieza adicional desde la salida. Para un paseo de flujo sin partes elevadas, verifique que la altura es cero. Para un chimney entra la altura medida por encima del techo. Los niveles de altura indicados por tipo son indicativos. Inspeccione la barra clara en el plano y la sólida en 3D. El rastreamiento de una línea ampliada y la adición de la misma limpieza de nuevo reduce sin necesidad la superficie usable.

Para un duque suspendido entrar en la cima como **Altura** y el subterráneo como **Altura de base**tanto en relación con el techo como con el suelo. El Dashes identifica el obstáculo levantado. La luz puede pasar debajo mientras que la huella permanece excluida del diseño. Si la base alcanza o excede el topo, la sólida desaparece y no lanza ninguna sombra. Corregir los niveles antes de interpretar el mapa.

<a id="oggetti-puntuali-e-lineari"></a>
### Objetos individuales y lineales

Para representar una línea de árboles o una cueva, abierto **El objeto 3D...** y el Seleccione el tipo y ver en las propiedades si contribuye a la sombra. con **Elegir y colocar**, haga clic en el suelo o techo previsto en el plan o en 3D. Cada clic en el plan coloca una copia. Terminamos con Esc. Define las dimensiones de altura, corona o cuerpo y la rotación utilizando los campos disponibles. Una persona da escala a la escena y no lanza ninguna sombra calculada. Para un edificio vecino con varias alturas, modelar sus cuerpos reales y techo en lugar.

Para los árboles regularmente escogidos **A lo largo de una línea**El set **Paso** y considerar **Girar a lo largo de la línea**. Fue el inicio y el final y verá la última instancia. Para un cluster irregular elegir **Pequeño grupo**El set **Radio** y **Variación** y haga clic en su centro. Cuando se han investigado posiciones individuales, se las colocan una por una. Fencas, hedges y caminos siguen la línea recogida. Clicar cada cambio de dirección y terminar el camino. Verifique el espesor y la sombra de cada segmento, especialmente en los rincones. Si el acceso también debe permanecer claro, verifique la zona reservada en el diseño y extraer cualquier exclusión perdida sin duplicar el volumen de sombra.

<a id="leggere-la-mappa-di-irraggiamento"></a>
### Leer el mapa del sol

Para distinguir la sombra de chimney de la del edificio vecino, fija una fecha y hora en los controles solares y vea la sombra moverse a través del techo. Abre el calendario a partir de la fecha y ajuste el reloj local o juega el día desde el amanecer hasta el amanecer. Paseo cuando la sombra llega al borde del interés. Volver al día de diseño selecciona el mediodía solar para la ventana general. Verifique cualquier ventana sub-campo individual. Entonces se permite **Mapa de soleamiento** a) de **Ver** o **Análisis** En **Modelado** y **Instalación**. Leer la leyenda compartida para el plan y 3D. Caminar sobre el mismo techo o ubicación de módulo y comparar la pérdida de obstáculos, las horas de radiación anual y la luz solar para el día seleccionado. Unidades cambian con la cantidad.

Después de un editar, el mapa anterior puede permanecer deslizado hasta que llegue el nuevo resultado. Espera antes de mover una línea. Una superficie omitida por falta de memoria no puede ser tratada como libre de pérdidas. Si una zona aparece clipado sólo en 3D, desactivar la caja de sección. Descarga el mapa para recuperar el [Cuerpos de string](2-impianto.md#sulla-pianta). La pérdida de radiación local y la pérdida de corriente eléctrica se evalúan en diferentes fases.
