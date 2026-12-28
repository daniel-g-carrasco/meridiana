<a id="manuale-di-meridiana"></a>
# Manual de Meridiana

**Empieza por la documentación del cliente.** Con una planta acotada y una sección puedes comenzar el modelado. Si solo tienes una factura y una potencia objetivo, estima el consumo y deja provisional la distribución de los módulos. Antes de importar un IFC comprueba el sistema de referencia. Si retomas un proyecto, reconstruye los cálculos anteriores antes de cambiar parámetros.

Practica en el [taller de diseño](laboratorio.md). Busca cada acción en el [índice de comandos](comandi.md). Para interpretar un aviso del plano, consulta las [comprobaciones](verifiche.md). Antes de delegar una tarea, lee el apartado [servidor MCP](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Un primer trabajo, desde la encuesta a la exposición

**Comienza un registro de trabajo.** Para cada entrada nota fuente, fecha, unidad y confianza. Distinguir la longitud de la capa de la proyección horizontal, la altura sobre un techo de la elevación sobre el suelo y nombrar la potencia de la energía a lo largo de un intervalo. Solicita niveles ausentes del supervisor. Si el trabajo debe continuar, grabar cuál variante o revisión contiene la suposición.

**Seleccione el archivo > Nuevo.** Nombre del proyecto, ubica el sitio, vea el perfil regulador y decide qué servicios pueden recibir información. Enlazar el trabajo local si es apropiado. Salva el primero `.mer` Antes de dibujar. Para un documento de entrada, verifique el nombre, el sitio, la variante y la fuente del tiempo. Use Save para trabajar en una copia.

**Crea las opiniones.** En Modelación, mantenga el plan y 3D del lado al lado. Pica un edificio en el árbol, vea su destacada línea de salida y lee Propiedades. Cubre temporalmente un panel si el espacio es estrecho. Isolar una zona con la caja de sección para leer una diferencia de altura. Si un elemento desaparece, resetar la caja y ajustar el dibujo antes de recrearlo.

**Movimiento entre fases.** Utilice las carpetas o la rueda sobre ellas. En Plant comparar módulos colocados, módulos conectados y entradas. En Producción, ver el año del tiempo y las causas de la pérdida. En Consumo, verifique la fuente de carga. En Balance y Economía comparar intercambios, almacenamiento y asunciones financieras. En la revisión de los avisos de informe y abrir el PDF exportado. Un resultado visible puede pertenecer a un curso anterior. Esperemos que la actualización se termine.

<a id="copie"></a>
### Variante, copia y revisión

**Una variante** Comparar alternativas en el mismo sitio. Desde la configuración actual, seleccione Nueva variante de esta, nombrarla después del cambio y varía una familia de entrada a la vez. El diseño, los productos, los circuitos y las economías pueden diferir. Se comparte el establecimiento de edificios, exclusiones, consumo y informes. Cambiar el obstáculo que derrite dos campos cambia la base de ambas alternativas.

**Una revisión** registrar una nueva base común o congelar un problema. Use Save como nueva revisión y ver el título. Mantener dos archivos para probar diferentes perfiles de carga. Recordar las fechas de entrada y la versión del programa en la comparación. Cuando recupera una sesión cerrada sin la ahorro esperada, verifique cuál versión está abierta antes de aceptar la recuperación. Salva la copia recuperada por separado y compare las últimas modificaciones.

<a id="disposizione"></a>
### Layout y teclado

El panel de proyectos ayuda a identificar y seleccionar objetos. Los objetos activos cambian el objeto. El cierre del árbol persiste a través de los cambios de fase dentro de la ventana. Cuando se reabre, Project y Propiedades vuelven en sus respectivos lados o juntos en la derecha en una ventana estrecha. La anchura de la columna y las opciones de control manual por fase se pueden restaurar desde el perfil local. Los filtros de verificación y la línea actual pertenecen a la ventana. No confíe en dos ventanas que sincronizan las preferencias en tiempo real.

Para el trabajo repetible, grabar el nombre de comando así como el recorte. En un campo de texto, Undo puede afectar al proyecto que está siendo editado. Confirmar o dejar el campo antes de deshacer la geometría. Si un recorte aparece inactivo, lea la combinación salvada y vea el foco, la fase y la selección primero.

<a id="i-capitoli"></a>
## Los capítulos

1. [Modelado](1-modello.md): el sitio, edificios, subcampos, exclusiones, diseño de módulos.
2. [Instalación](2-impianto.md)• inversor y cordas.
3. [Producción](3-producibilita.md): el año hora por hora, resultados, pérdidas.
4. [Consumo](4-consumi.md)d) Dónde viene el consumo y su forma.
5. [Balance y economía](5-bilancio.md)Consumo, factura y flujos de efectivo.
6. [Informe](6-relazione.md)y los entregables.
7. [Comprobaciones](verifiche.md)Nivel, fuentes y Fijo.
8. [Workshop de diseño](laboratorio.md) con once archivos de práctica.
9. [Comando de referencia](comandi.md) con cortes de default.
10. [Manual de operaciones para agentes](agente.md) para los clientes de Meridio y MCP.

<a id="come-chiedere-aiuto"></a>
## Cómo pedir ayuda

- **Ayuda contextual.** Póngase en la marca de la pregunta junto a un grupo de Propiedades o un resultado. La caja de ayuda explica el elemento y muestra la fuente cuando está disponible. Si se permite el Meridio, **Preguntar a Meridio** Abre la conversación con un proyecto de pregunta. Puedes editarlo antes de enviar.
- Para más detalles, seleccione un capítulo de los contenidos de este manual. Para realizar un cálculo, abierto **Cómo se calcula** en la página de resultados. La caja de ayuda no tiene vínculos directos a ninguna de las destinos.
- **F1** Explica el campo con foco de teclado, a lo largo de la ventana.
- **Shift+F1** (¿Qué es esto?) convierte el indicador en un marcador de pregunta: el siguiente clic explica lo que toca.
- **Ctrl+?** Abrir la lista de cortes de teclado.

Los tres comandos también están en el menú de ayuda. Una clave F nunca es la única ruta (en los laptops las claves F son a menudo claves de medios).

**Ver > pantalla completa** (F11) rellenan la pantalla sin el marco de la ventana y la barra de tareas. F11 de nuevo restaura la ventana como era, maximizada o en su posición. Esc no deja pantalla completa, porque las herramientas lo utilizan. La ventana nunca comienza en pantalla completa.

<a id="menu-del-testo"></a>
## Menú de texto

En un campo, abre el menú con el botón del ratón derecho, la clave de menú o Shift+F10.
Una prensa larga está disponible cuando la plataforma lo reconoce. El menú ofrece un
Reduce, Cuta, Copia, Paste, Elimine y Selecciona todos; se deshabilitan los comandos no disponibles.
Eliminar se aplica a la selección. Durante la edición, los cortes actúan en el texto;
El menú se abre y se mantiene el proyecto. Las contraseñas no se pueden copiar.

En el texto de lectura, puede seleccionar un extracto. Copia utiliza la selección, o el conjunto
El texto cuando no hay selección. Con una selección parcial, copiar todo o copiar mensaje
También está disponible. Los valores cortados se copian en total. En Meridio Bubbles Copia
produce texto leible; Copia como Markdown aparece sólo cuando el mensaje tiene un
Formato fuente y copia toda la mensaje ya mostrada. El texto está fijado
cuando el menú se abre, incluso mientras una respuesta todavía está llegando.

Para los números, Paso y Ctrl+V aceptan un comma decimal o punto y la unidad del campo.
El suffix. Conversiones de unidades, como centímetros a metros, y expresiones son
disponibles en campos cuantitativos que ya los apoyan. Un valor tan ambigüo
como 1.500, se rechaza una unidad incompatible, múltiples líneas o un número fuera de la rango.
sin cambiar el campo. Una pasta válida puede ser desmontada con una Undo.

Las tablas copian una célula con su unidad o las líneas seleccionadas como TSV, en el orden mostrado.
Los gráficos copian el punto activo con su serie y unidades; las fórmulas ofrecen la fórmula de copia
y la lax. Los checks retienen Ask Meridio; copiar una línea incluye su detalle y fuente,
Sin duplicados.

<a id="impostazioni"></a>
## Ajustes

Abrir **Archivo de la etiqueta: Settings** con `Ctrl+,`. Redacción de un valor a la vez. Las preferencias se aplican inmediatamente. Utilice el último cambio para volver. Los defectos de restauración afectan a la sección actual y requieren confirmación. Las configuraciones de perfil locales pueden diferir en otro ordenador.

<a id="scrivania"></a>
### Aparición, navegación y teclado

En **Apariencia** Seleccione tema, acento, fondo, font, tamaño de texto y densidad de lista. Aumentar el tamaño del tipo mientras ve una tabla con unidades largas, luego ver la lexitud. Ajuste el icono de la coloración, el color y el segundo color. En un laptop, considere la posición de la barra de herramientas de fase, la barra de menú y la habitación para Ayuda. Reducir las transiciones de movimiento o fase según sea necesario. Distinguir la exhibición de las líneas de las asignaturas eléctricas.

En **Navegación** Probar el estilo del ratón, orbita y centro de orbita en un rincón. Con el pivot mostrado en la columna, zoom en y ver que la referencia permanece debajo del indicador. El mapa de tierra utiliza el servicio de mapa. En **Teclado** Encontrar una acción por nombre, asignar su cortina, resolver conflictos y probarlo después de dejar el campo de búsqueda.

<a id="consensi"></a>
### Privacidad, permisos y fuentes externas

**Decida antes de abrir.** Para trabajar en local, consulte la búsqueda del sitio global, el tiempo, las placas y los switches de actualización en Privacidad. Utilice un proyecto reservado. Desactivar las conexiones externas y trabajar con entradas locales verificadas. Reserva una política de acceso de solicitud. Para proteger las copias exportadas y las cartas compartidas, también debe controlar los destinos y las permisiones.

**dirección .** La búsqueda envía el texto introducido a Nominatim. En un proyecto reservado entran las coordenadas localmente. Véase la previsión del sitio antes de comenzar. El nombre dado a un proyecto no determina su posición.

**Mapa de los** Las solicitudes de servicio de mapas revelan la zona en la pantalla. Si los mapas están discapacitados a nivel mundial, una subvención de proyecto solo es insuficiente. Un proyecto reservado también necesita su propia autorización. Una placa cachada puede permanecer visible después de la revocación. En Maps, seleccione la fuente inicial, vea las fuentes de mapa y ajuste el vello de mapa para contraste de línea. Evite compartir URL personalizados que contienen credenciales.

**El tiempo .** PVGIS recibe coordenadas. Para permitir sólo este servicio en un proyecto reservado, mantener los mapas desactivados y permitir tanto el acceso meteorológico como la subvención del proyecto. OneBuilding Fallback también tiene su propia autorización. La selección de estaciones se realiza localmente y el proveedor ve la solicitud de archivo. Verificar la procedencia del resultado. Con un EPW existente, comparar el tiempo y la distancia antes de sustituirlo.

**Asistentes .** Distinguir el modelo local, el perfil en la nube y el cliente MCP. La autorización de la tarjeta no permite ninguna de ellas. Verificar las lecturas, los anexos y el destinatario incluso cuando un cliente se ejecuta en el mismo PC. Un cliente puede enviar contenido a un proveedor remoto. El revogamiento del consentimiento limita la comunicación futura sin retirar los datos ya enviados.

<a id="operativo"></a>
### Conversación, informe y rendimiento

En **Asistente** Decide si preparar a Meridio en la startup y dar el toque a la conversación con los paneles. Para una burbuja flotante ajustar la anchura y la altura antes de revisar dos vistas. Verifique el modelo local y el tipo de servidor, los perfiles en la nube y los consentimientos. Si se habilitan las respuestas habladas, seleccione el motor de voz, el vocero, el punto y la velocidad. Para Kokoro local, ver el modelo y el intérprete de Python. Test con una frase sin datos de proyecto.

En **Informe** Configure el perfil del diseñador para utilizar para proyectos sin su propia selección. Inspeccion de la dirección en el proyecto abierto. Los detalles del diseñador, el perfil regulador y la selección de capítulos son tres configuraciones separadas.

En **Rendimiento** Comienza con la gestión automática de la memoria. Para un campus grande, intente ahorrar memoria y comprobar la calidad del borde 3D separadamente. Para los cálculos de año de fondo, se establece el tiempo de inicio antes del inicio y el número de procesos. En un laptop, también verá la espera en la batería. Para medir el efecto repite la misma acción sin cambiar la geometría o el clima entre los intentos.

<a id="clienti-e-commesse"></a>
## Clientes y encargos

**Archivo de la etiqueta: Clientes y empleos** muestra tres columnas: clientes, trabajos y detalles con proyectos vinculados y carpetas. **Nuevo cliente** y **Nuevo encargo** Añadirlos sin ventanas separadas. El código de trabajo tiene cinco dígitos y permanece texto, preservando los principales cero. El registro es una base de datos SQLite en el PC, con transacciones y un `.bak` Copia actualizada después de cada escritura. Si la base de datos no puede abrirse, Meridiana alerta sin sobreescribirlo y utiliza un registro temporal, por lo que los proyectos permanecen usables.

En **Archivo > Nuevo**, bajo datos opcionales, elija un cliente y trabajo. El nombre del cliente entra en el informe. Un trabajo reservado detiene la búsqueda en línea y se desprende de inmediato cuando lo seleccione. En el ahorro, Meridiana enlaza el archivo al trabajo y escribe los ID de serie en el proyecto, desde el formato 18. El ahorro de R02 y la reapertura de R01 conservan el mismo enlace.

**Archivo > Abierto** abre un proyecto Meridiana (.mer) o un proyecto PVsyst (.PRJ, también con Ctrl+I). El proyecto PVsyst y sus variantes se convierten en un nuevo proyecto; Meridiana dice primero lo que se acerca o no podría encontrar. Otros archivos se importan donde sea necesario: el modelo IFC en Modelación (Buy button dropdown, Desde IFC), los módulos PVsyst (.PAN) y los inversores (.OND) de sus catálogos en Plant (Importe desde PVsyst...), el año típico de PVGIS y el horizonte en Producción, la curva de carga en Consumo, una imagen debajo del dibujo del menú de fondo en la barra de plan.

<a id="registro"></a>
### Registro y archivos compartidos

En la página del registro, **Vincular carpeta…** añade una cartera existente al trabajo sin mover archivos. Cada hoja tiene su cuadro de control. Sólo cuando se habilite, Meridiana escribe y actualiza `.meridiana-commessa.json`. El deshabilitarlo remove el manifiesto y su copia. Un trabajo reservado nunca tiene un manifiesto. Si una pasta es inaccesible, se muestra el error y la operación se retira en la siguiente escritura sin detener otras carpetas.

**Exportar registro…** Crea un JSON de clientes, empleos, proyectos y carpetas. Si contiene trabajos reservados, Meridiana advierte de que el archivo no está cifrado antes de escribirlo. Los consentimientos de la pasta no viajan en el archivo: permanecen locales y una pasta importada siempre comienza sin un manifiesto. Cambiar el camino o el trabajo requiere un nuevo consentimiento. **Importar registro…** El primer muestra nuevos, actualizados, inalterados y conflictivos registros. **Aplicar la importación** fusionan por ID y mantienen los registros ausentes del archivo. Los códigos, caminos o campos invalidos bloquean todo, sin duplicados silenciosos o escritos parciales.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, canopias y modelo BIM

El **Modelado** La fase es sólo para el modelo: Edit, Draw (construcción, desde un modelo, canopy, pitch, ridge, exclusión) y Precision. Los módulos se encuentran en el **Instalación** fase, en los módulos de orden, inversores, almacenamiento. El grupo de módulos tiene un botón, **Colocar** (S), que atrae el subcampo con sus módulos. El menú también tiene **Fila de módulos** y el **Superficie con implantación automática** (una zona llenada de diseño automático con margen, reglas de brigada de fuego y fuerza de destino, la misma entrada que el clic derecho de un techo), **Rellenar** y **Vaciar** (para el subcampo seleccionado, como en su menú).

Para las parejas de Oriente-Oeste, elija las parejas de Oriente-Oeste montando en la propiedades del subcampo, luego **Rellenar** o **Fila de módulos**. La propuesta eléctrica separa las dos orientaciones.

**Marquesina** atrae la estructura: espacios por línea, una o dos líneas, espazos de ancho y profundidad, altura clara, columna, rotación y columnas (cantileverados en una línea o en dos líneas). Las columnas y las muelles aparecen en la vista 3D, sombras, informes y IFC. Después, coloque los módulos en Plant haciendo clic derecho en la canopa (en el plan o en la vista 3D): **Módulos sobre una marquesina…**. No se incluyen los controles estructurales.

El **Plano de apoyo auxiliar** También puede ser activado en un subcampo existente: la elevación central, el tito y el azimut son independientes de los lados del modelo recibido. Cuando están disabilitados, permanecen almacenados y la referencia original de construcción/pitch se aplica de nuevo. Moverse y girar el subcampo también moverá el avión. Durante la importación de IFC, las superficies que no pueden ser representadas con exactitud por el límite de la pista generan áreas auxiliares explícitas en el resumen, inicialmente sin módulos.

El IFC4 exportado mantiene los identificadores de módulos, los tipos y las propiedades de catálogo/layout/planta. Los aviones auxiliares son referencias virtuales, separadas de los elementos construidos. Las propiedades de IFC no se cuentan automáticamente a las familias paramétricas de Revit nativas. El `.mer` El proyecto integra datos y recursos; el esquema 20 conserva identidades BIM, planes de apoyo y grupos físicos de módulos en optimizadores.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Limitaciones de tamaño y cálculo

**Tamaño** Buscar inversores y líneas en una tarea cancelable. Si cambia el proyecto en medio, la propuesta anterior no se aplica. El criterio prefiera menos inversores, luego menos modelos, luego la relación DC/AC más cercana. La búsqueda verifica la asignación global dentro de los límites suministrados y el catálogo, con un presupuesto declarado. Si no termina, tampoco aplica una elección como óptima ni declara una solución imposible. **Proponer** y **Completar** También se ejecuta en tareas cancelables y mantiene conexiones hasta que la nueva búsqueda se termine y se verifica. Si las entradas son insuficientes, pueden conectar algunos módulos y reportar cuántos permanecen desconectados; **Tamaño** En cambio, requiere una solución para todos los módulos. El número de MPPT, las parejas físicas de los conectores y los límites actuales compartidos son información distinta. Las entradas en el mismo MPPT comparten la tensión operativa. Los límites condicionales en el número de líneas se aplican cuando están presentes en la hoja de datos del modelo.

Un módulo no conectado no contribuye a la producción. La sombra afecta al corriente común de la cadena: no desactiva todos los módulos después de la sombra. El cálculo combina las curvas de corriente-voltación de grupos de células, bypases, líneas y MPPTs. Cuando el gráfico interno del fabricante está ausente, las posiciones de células y las conexiones son asunciones declaradas. Los puntos calientes, la avalancha reversa y el firmware propiedad no se simulan; las comparaciones numéricas no sustituyen las mediciones experimentales.

Dos módulos en un optimizador comparte su MPPT. En el menú de la línea, **Módulos en cada optimizador** Distinguir pares y módulos. Los grupos se conservan después de la eliminación y la reversión de la línea. Los modelos de SolarEdge apoyados aplican límites de entrada y salida horarios documentados. Se reportan datos perdidos y arquitecturas no apoyadas. Cada inversor tiene su propia conversión y limitación: la capacidad de reserva en otra unidad no compensa su cliping. El informe y el CSV dan resultados por inversor; las suposiciones permanecen en **Cómo se computa > Lo que el modelo no incluye**.

<a id="prodotti"></a>
### Catálogo de datos y almacenamiento

Las ventanas de catálogo permiten agregar productos personales, copiar uno para corregirlo y comparar dos a cuatro líneas. Cada registro personal requiere datos esenciales y una fuente. La revisión humana no heredó una prueba anterior de que los valores se han verificado. Los campos técnicos adicionales se pueden editar en JSON con unidades explícitas. No se puede seleccionar un registro inconsistente.

Configure el almacenamiento en la planta, junto a los inversores. La combinación de AC requiere su propio convertidor; la combinación de DC requiere un inversor híbrido, una combinación documentada y los límites de tensión, corriente, potencia y cantidad. La marca no es compatible. Las cantidades paralelas requieren un límite declarado. Aplique registros de un cambio inadmisible. Los resultados permanecen en el equilibrio energético y económico. El modelo actual utiliza un equivalente de AC-bus y una eficiencia general introducida por el diseñador: no recupera la energía de PV perdida para callar en el lado de la DC.

<a id="esportazione-della-variante-fv"></a>
## Exportación de la variante PV

**Archivo > Exportación de la variante PV (JSON) ...** salvando una copia independiente de la variante activa en el núcleo PV abierto 0.1.0. Para exportar otra variante, seleccione y rellenar el comando de nuevo, seleccionando un nuevo archivo. El JSON contiene los módulos colocados, los grupos de diseño, los inversores configurados y las conexiones representables, en el orden crucial de Meridiana. Esta orden no certifica la polaridad terminal.

La extensión del documento lista las coberturas y omisiones, incluyendo otros datos variables, estructuras, optimizadores, resultados y anexos. Las racas fixas son representadas por sus líneas de módulo. En otros subcampos, cada tabla de cambio corresponde a una línea y su cara. El `.mer` El proyecto conserva los datos de trabajo.

Las exportaciones posteriores utilizan el `pv-export-identities` El registro en los datos del perfil de Meridiana. Mantenga el registro para continuar exportando con los mismos IDs. Los módulos colocados automáticamente se identifican por sus slots de red. Los inversores idénticos y no reversibles sólo se pueden distinguir como unidades numeradas. Identidades que el formato nativo no puede distinguir, como una sustitución con la misma clave entre las exportaciones, deben ser verificadas contra el proyecto de fuente.

Con la variante de fuente abierta en un salvado `.mer` El proyecto, el uso **Archivo > Conexión de Importación de PV (JSON)** comparar una propuesta con la revisión exportada desde el mismo perfil. La preview muestra cobertura, cambios en los destinos de MPPT y orden de serie para las líneas existentes, y conflictos. Cada rincón conserva sus módulos. Cuando la propuesta no tiene conflictos, **Guardar la copia del proyecto…** Aplique los cambios juntos en un nuevo archivo.

Reexportar la copia conserva las extensiones opcionales compatibles y lleva los resultados recibidos como registros históricos con sus digestivos de entrada. Una dependencia incompatible, una extensión crítica desconocida o un cambio de archivo después de que la previsión bloquee el ahorro.

<a id="profili-della-relazione"></a>
## Los perfiles de informe

Completa y compacta, elige **Presentación para el cliente**, **Revisión del proyecto eléctrico** o **Energía e hipótesis**A continuación, ajuste los capítulos. Los tres nuevos perfiles mantienen los cheques. Las tablas repiten su título a través de las páginas y los listos de los estados de fórmulas, entradas, unidades, fuentes y resultados.

<a id="come-leggere-i-numeri"></a>
## Cómo leer los números

Cada número dice dónde proviene, con uno de los seis tipos de fuente: un valor que introdujo; un Meridiana estándar, identificado como tal; datos (PVGIS, una hoja de datos, un catálogo); un estándar con edición, artículo y página; un modelo publicado (Perez 1990, el modelo térmico PVsyst); el resultado de un paso anterior. Cómo se computa, en cada página de resultados, muestra pasos con fórmulas. El informe PDF incluye los valores y lista los valores que todavía están en sus defectos al final.

<a id="meridio-lassistente"></a>
## Meridio, el asistente

Para probar Meridio, seleccione un objeto y pregunte “¿Qué entrada en este cheque sigue siendo una estimación?” Abre la fuente citada y compararla con el campo en la ventana. Para un cambio propuesto, solicite el objeto, el valor actual y el nuevo valor. Verifique la diferencia antes de aplicarla.

- **Meridio** En la barra de estado se pone el personaje. Esta opción se comparte con Settings y se recuerda en reinicio.
- **Ctrl+L**, o un clic en el personaje, abre la conversación. Meridio lee el proyecto (checs, resultados, reglas, manual) y respuestas con fuentes. Si una cifra proviene de un defecto o estimación, lo dice así. No cambia nada por sí mismo: propone, y usted aplica la propuesta con un clic y la descarga con Ctrl+Z.
- **Dónde se obtienen los estándares y los límites**: sólo de fuentes vinculadas con el programa, es decir, reglas y cheques con sus fuentes, las 80 actividades en el Allegato I de DPR 151/2011, este manual y documentos que añades. Responde primero a la pregunta, luego dice qué se basa en y qué datos de proyecto lee. Si la respuesta depende de los datos que faltan, explica cada caso y pide esos datos. Si ninguna fuente tiene la respuesta, dice así y llama el documento que lo proporcionaría. No escribe una figura de la memoria.
- **Elegir un modelo.** Meridio utiliza el modelo local en su PC por defecto. En **Sitio de la Asistencia > Assistant** Puede configurar un perfil en la nube para GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral o DeepSeek. Verifique el modelo y la dirección de API, introduzca su clave y conceda el consentimiento al proveedor seleccionado. Para un proyecto reservado, Meridio sólo utiliza el modelo local.

<a id="allegati"></a>
### Documentos y imágenes en una conversación

Meridio acepta los PDFs de texto y los archivos UTF-8 TXT/MD/CSV, también a través de la retirada y la caída: en más de cuatro archivos, 10 MB por archivo, 40 páginas por PDF y 60,000 caracteres en general. La extracción es local; los escaneos necesitan OCR primero. El texto se envía únicamente con el mensaje. El uso de la nube requiere consentimiento específico incluso cuando un mensaje posterior transmite documentos ya en la conversación. Los proyectos reservados permanecen locales. Cuando una conversación contiene documentos, las herramientas que actúan en el proyecto están desactivadas: comience una nueva conversación para usarlas de nuevo. Una propuesta de cartas sigue siendo un proyecto para revisar.

Meridio también ve imágenes (PNG, JPEG, WebP, GIF): use Attach..., atrae las en el chat o paste con Ctrl+V en el campo. El botón de imagen junto a Attach... muestra la vista de fase como lo ves, sin la burbuja y las ventanas. Antes de enviar, la imagen se reduce en el PC (más largo lado 1568 px, no metadatos, a más de 5 MB). La nube pide su consentimiento cada vez: una imagen de pantalla puede mostrar direcciones y nombres que las alianzas no cubren. El uso local necesita modelos con visión (Gemma 4, Qwen VL, LLaVA); si el modelo no puede ver, Meridio dice así.

<a id="progetti-e-attività-locali"></a>
### Proyectos y tareas locales

- Meridio búsqueda `.mer` archivos en los archivos vinculados a los trabajos. El índice permanece en el PC y las actualizaciones en el fondo. Buscar por texto, trabajo, cliente, tipo, potencia, fecha o distancia. "El último lanzamiento similar" muestra sólo una revisión válida por serie y explica el tipo, potencia, montaje, inclinación, distancia y revisión. Te ayuda a buscar; no es una evaluación técnica.
- Antes de abrir, Meridio muestra una tarjeta con el camino y la revisión. Sólo **Abrir** -Procedimiento, con el tiempo habitual para salvar o desacudir trabajo no salvo. **Cancelar** En ese momento se mantiene tanto el proyecto como la tarjeta.
- **Lista de tareas** Lea el texto, la fecha y el estado del registro local. La creación y la realización siempre se realizan a través de una tarjeta de confirmación. Meridio no realiza tareas por sí mismo.
- El índice se mantiene en su PC. Para las búsquedas que utilizan un modelo de nube, Meridio excluye proyectos reservados de los resultados y reemplaza los nombres, caminos y códigos de trabajo reconocidos con alianzas. Las preguntas sobre los proyectos reservados permanecen en su PC. Cuando usted cambia de un modelo local a la nube o los proveedores de nube o las direcciones de API, su primer mensaje comienza una nueva conversación sin enviar el historial anterior.

<a id="un-modello-locale-in-pochi-passi"></a>
### Un modelo local en unos pasos

Archivo de la etiqueta: Settings > Assistant **Modelos locales en este PC** Encontrar automáticamente los programas de servicio de modelo (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, cualquier servidor compatible con OpenAI). Dice que están en funcionamiento y que sólo están instalados, lista modelos y recomienda un modelo ligero que puede utilizar herramientas: entre los modelos adecuados prefiere uno que se ajusta a la memoria gráfica o deja más RAM libre.
- **Usarlo** Pone el servidor, el modelo y el tipo de servidor en los campos. La elección se aplica y se salva de inmediato.
- **Probar** Pregunta una pregunta corta: debe devolver una llamada de herramientas, como los que Meridio utiliza. La primera vez que el modelo se carga desde el disco; esto puede tomar un minuto.
- **Si no se instala nada**, la página da pasos con comandos para copiar: instalar Ollama (de ollama.com/download, o `winget install Ollama.Ollama`y descargar el modelo adecuado para el PC, por ejemplo `ollama pull qwen3.5:9b` En un PC con 32 GB de RAM y una tarjeta gráfica de 8 GB. Ollama no necesita otra configuración: Meridiana pide el contexto y disminuye la racionalidad.
- Si prefieren llama.cpp: `winget install llama.cpp`Y luego `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (el puerto 9931 es el default de Meridio).
- Si el modelo local no responde mientras usted hace una pregunta, Meridio encuentra otro modelo en el PC y lo ofrece con un clic.

- La recomendación de defecto es **Título: 59B**, una descarga de alrededor de 6.6 GB, estima que se ajusta a una tarjeta gráfica de 8 GB; con poca memoria sugieren el 4B. Se conserva una elección salvo. Los modelos más grandes están disponibles para seleccionar.
- Abriendo Meridio o enfocando el campo de pregunta prepara el modelo local en el fondo si no está ya cargado. **Preparando el modelo…** aparece en el campo: puede escribir y enviar; la pregunta espera para la preparación. Si la memoria libre es insuficiente o no se puede leer, la preparación se desvia y el campo explica por qué; todavía puede enviar una pregunta.
- **Preparar a Meridio al arrancar el programa**En Settings > Assistant, se desprende por defecto. Cuando se activa, el trabajo comienza tres segundos después de que se abra la ventana, en baja prioridad en la cueva de trabajo, con el mismo control de memoria libre.
- Windows comparte el modelo en el mismo servidor. Ollama lo mantiene cargado durante 30 minutos; cerrar Meridiana no lo descarga porque otra ventana puede estar usando.

<a id="installare-e-aggiornare"></a>
## Instalar y actualizar

- **Windows**• El `meridiana-setup-vX.Y.Z-windows-x64.exe` instalar de las publicaciones en GitHub instala el programa sólo para usted, sin derechos de administrador, y abre `.mer` Los datos de Meridiana. El zip portátil es el mismo programa en una carpeta. Los ajustes permanecen en `%APPDATA%\Meridiana`Recuperar copias y cajas en `%LOCALAPPDATA%\Meridiana`La desinstalación no les toca.
- **Linux** · Para Flatpak, verifique el origen del repositorio y la rama estable. Para una instalación nueva desde el repositorio compartido, usa el remoto `neitela` con el descriptor `https://flatpak.neitela.com/neitela.flatpakrepo`. Si ya tienes configurado el remoto `neistar`, sigue utilizándolo sin añadir `neitela`. El identificador de la rama es `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Se utiliza el modelo local para proyectos reservados. Si elige un modelo en la nube, proporciona la clave de API y el consentimiento, Meridio envía la conversación y los datos que lea para responder, como resumen, cheques y resultados, a la dirección de API configurada para proyectos no reservados. Reemplaza los identificadores reconocidos con aliases y pide antes de enviar texto de documento extraído y imágenes anexadas, incluso cuando los transmite en la misma conversación. Las imágenes pueden mostrar nombres o direcciones. Meridio envía este contenido sin cargar el archivo del proyecto.
- **Clientes de MCP.** El [El servidor solo](#server-mcp-in-sola-lettura) permiten a los clientes leer los proyectos listados por mano, bajo la autorización de acceso para los proyectos reservados. El resumen puede incluir el nombre del proyecto, la dirección del sitio y los nombres de edificios. El cliente puede transferir datos a servicios externos, incluidos los servicios en la nube. Los cambios requieren un [La ventana de Meridiana](#sessione-aperta-di-meridiana) con la edición permitida para la sesión. Por defecto, Meridiana le pide que confirme cada acción. Puedes conceder confianza para la sesión dentro de los límites que se describen allí.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Actualizados, documentos y soporte

En Settings > Privacy se puede permitir que los controles de actualización y, en Windows instalado, la instalación automática de las actualizaciones firmadas. Un proyecto con cambios no salvados bloquea la instalación; puede cancelar el descarga o retirar el consentimiento. Las versiones portátiles y de fuente se actualizan manualmente. Flatpak sigue el repositorio configurado y el centro de software del sistema: un nuevo número de versión en GitHub no demuestra que existe un Flatpak instalable.

Desde Ayuda o Fiche > Ayuda puede iniciar la gira guiada y preparar un informe de problemas. Meridio también reconoce "Instarte la gira guiada" y "Raporte un error" sin conectar a un modelo. La gira puede ser despedida, interrumpida y reanuda; no cambia el proyecto. Para probarlo sin el menú: `meridiana --tour 5` Se abre en el quinto paso (el número o nombre del paso); `meridiana --tour nuovo` Simulación de la primera startup. Utilicen configuraciones temporales y no tocan las tuas. El informe de los resultados muestra un proyecto editable, con datos del sistema opcionales, contexto y líneas de diagnóstico seleccionadas. Las máscaras de preview reconocen los caminos y credenciales: siempre lo comproba. El proyecto de Open GitHub abre un formulario público sin enviar el informe. En su lugar, puede copiar o salvar el proyecto en un nuevo archivo.

<a id="server-mcp-in-sola-lettura"></a>
## Servicio MCP

Distinguir la lectura de un archivo autorizado de conectarse a la ventana abierta. Antes de escribir un breve de operaciones, lea el [Manual de agente](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Leer un proyecto salvado

Desde un checkout de fuente, instale las dependencias opcionales con `python -m pip install ".[mcp]"`. Configure al cliente para comenzar `python -B -m meridiana.app.mcp` como un proceso estadio separado. Pasar los caminos absolutos a `--profile` y `--allowlist`. Utilice un perfil existente fuera de los directorios de proyectos autorizados. El servidor lee las preferencias de `quick-profile/config/config.json` En ese perfil.

Prepara una lista JSON privada que pueda leer su cuenta y los administradores del sistema. Listar los archivos individuales para autorizar. Generar cada mano con `python -c "import secrets; print(secrets.token_hex(16))"` y sustituir el valor en el ejemplo de Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux limita las permisiones con `chmod 600`. En Windows, elimina la herencia de ACL en la lista solo, concede acceso a su cuenta y lo mantiene como propietario. El servidor rechaza listas compartidas y listas con permiso inadvertido.

Deja al cliente la mano. `get_active_project` abre la imagen de la pantalla en el disco y devolve su revisión, `headless_read_only` modo, disponibilidad y `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` y `read_pedigree` Require el manejo y la revisión. `search_manual` leer el manual público utilizando el perfil especificado en la solicitud, `it` por Italia, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` por norma o `pl` para Polonia. El perfil determina qué secciones puedes encontrar, independientemente del idioma manual. `read_more` Utilizar el ID de respuesta, número de página y contexto original. Las páginas permanecen dentro de 16 KiB, expiran después de cinco minutos y se pueden leer por el proceso de emisión.

Resultados anuales perdidos y retorno de índice de cálculo `not_computed`. Los cheques de regreso `pending`. La elección está vacía con razón `headless_no_selection`. Los números disponibles conservan sus unidades y las proporciones.

En **Configuraciones > Privacidad > MCP acceso a proyectos reservados**, **Preguntar** Es el default. El cliente debe apoyar la confirmación. El consentimiento se aplica al proceso, manejo y revisión. Si el cliente no tiene soporte, el servidor vuelve `consent_required`. **Bloquear siempre** Denio las lecturas reservadas. **Permitir siempre** Los subvenciones leyen acceso a proyectos reservados en la lista. El aviso explica que el cliente puede transferir datos a servicios externos o a la nube.

El servidor registra cada proyecto leído en `mcp-audit.log` antes de devolver los datos. Los registros de auditoría no son identificadores, herramientas, protocolos y resultados. Si el logging fallan, el servidor denega la lectura. Modificar el archivo, la lista o la política revoca las subvenciones y las páginas. A `stale_context` La respuesta requiere reapertura. El cierre del cliente o stdin termina el proceso.

<a id="sessione-aperta-di-meridiana"></a>
### La ventana abierta de Meridiana

Abre el proyecto en Meridiana y seleccione **Ayuda > Conectar a un asistente ...**. Elige lo que el asistente puede hacer: **Solo lectura**, o **Lectura, navegación y cambios**. Meridiana copia una línea con el código de sesión en el clipboard. La primera vez que se utiliza **Copiar para Claude Code** o **Copiar para Codex**, colgar la línea en un terminal y reiniciar el cliente. En las conexiones posteriores **Copiar el código** Y un reinicio del servidor en el cliente es suficiente. El código sirve a un cliente y se detiene cuando la ventana se desacone. Meridiana nunca escribe en los archivos del cliente.

Desde un checkout de fuente, instale las dependencias opcionales con `python -m pip install ".[mcp]"`. El cliente inicia el lanzador Meridiana mantiene en su paquete de datos: se ejecuta `python -m meridiana --mcp --window clipboard` Con la misma instalación que la ventana. Con el **Flatpaco** El lanzador corre `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` El canal está bajo `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

El cliente lee el proyecto abierto, incluidas las modificaciones no salvas. Por defecto, antes de aplicar una propuesta, derrotar o hacer un paso, Meridiana muestra las operaciones y los valores antes y después en su ventana. Elegir **Sí** para avanzar. **No** Se selecciona por default. Presionar Enter o Esc o dejar pasar 60 segundos sin responder también se cuenta como No.

Para autorizar las ediciones posteriores, tick **Permitir en esta sesión** En la ventana de Meridiana antes de elegir **Sí**. El formulario del cliente sólo acepta Sí o No. Un padlock abierto aparece en la barra de estado mientras la confianza es activa. Clica para revocar la confianza. Meridiana todavía pide confirmación para undo o redo un paso manual. También pide de nuevo después de 30 solicitudes aprobadas automáticamente en 60 segundos o 500 en la sesión.

Para un proyecto reservado, las opciones en **Configuraciones > Privacidad** aplicado . **Bloquear siempre** Evita una conexión. con **Preguntar**Leer el aviso antes de decidir. **Ayuda > Conectar a un asistente ...** También Ofertas **Retirar la confianza** y **Desconectar**. El inicio de otro proyecto desacone el asistente.

| herramientas | Operaciones de ventanas abiertas |
| --- | --- |
| `open_document` | La gestión, revisión y resumen del proyecto abierto. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Leer el proyecto, la selección, los cheques, los resultados y su origen en memoria. |
| `search_manual`, `read_more` | Busca el manual y recupera las páginas de una larga respuesta. |
| `edit`, `fix` | Preview una edición permitida (construcciones, subcampos, exclusiones, energía, consumo, economía) o una ficha directa de un cheque. |
| `propose_group` | Previsiones de un grupo ordenado de `edit` y `fix`. |
| `apply_change` | Aplique la propuesta como un paso y uno después de la confirmación o bajo el crédito concedido para la sesión. |
| `change_status` | Leer el resultado de una propuesta. |
| `undo`, `redo` | Undo o redo un paso bajo las reglas de confirmación de la sesión. |

Si el proyecto cambia entre la previsión y la confirmación, la respuesta es: `stale_context`Leer de nuevo y preparar una nueva previsión. Los cambios de MCP entran en la historia de la ventana. Usar **Guardar**, **Salva como** o **Guardar como nueva revisión** (Ctrl+Shift+R), que escribe un nuevo archivo junto a él con el suffix `_R01`, `_R02`... y dejó el anterior como era. El log técnico `mcp-audit.log`En la pasta de estado del perfil, se registran los cambios y las respuestas sin títulos, caminos o valores del proyecto. Requisitos de hasta 32 KiB, respuestas de hasta 16 KiB. Las fiestas que involucran comandos, cálculos o solicitudes de red permanecen operaciones de ventanas.
