<a id="6-relazione"></a>
# 6. Informe

Seleccione la variante para entregar antes de preparar los archivos. Para un bien con techo industrial, canopias y varios inversores, verifique los módulos colocados, los módulos conectados, la alocación de la red y la fuente del tiempo en ese orden. Compara el diseño elegido con el [Mesa de variantes](5-bilancio.md#confrontare-due-progetti-realizzabili). El informe cubre la variante activa. Mantenga una copia separada de la comparación que informó su decisión.

Abrir **Informe** con Ctrl+6. Si la previsión está vacía, seleccione **Calcular** y esperar que las páginas aparezcan. Revisa las correcciones destacadas, los artículos a comprobar, las estimaciones y los defectos restantes en el **Comprobaciones**. Si una evaluación del cliente sigue utilizando un precio indicativo, corregirlo en **Balance y economía** y recomputar. Editar un apagado en un documento exportado dejaría los gráficos y los resultados inalterados.

<a id="preparare-la-consegna-per-il-destinatario"></a>
## Preparar un producto accesible para su público

Elegir **Plantilla** en el panel de informes. Ver **Capítulos** y el cambio de previsión. Los templates seleccionan diferentes materiales del mismo proyecto. Mantenga los capítulos que permitan al destinatario rastrear las conclusiones a las entradas relevantes para su decisión.

**Completar** incluye la cubierta, los contenidos y los capítulos técnicos desde el resumen hasta el registro de cálculos, que abarcan el sitio, el diseño, el sistema eléctrico, la producción, el consumo, la economía, los controles, los métodos y los componentes donde esté disponible. Utilice para entregarle a alguien que necesita reconstruir el cálculo. **Compacto** Reunirá la visión general, la energía mensual, los módulos por subcampo, el diseño eléctrico y los parámetros. Utilice para un control inicial contra una cita.

Para una conversación con un operador de hotel elegir **Presentación para el cliente**. Compare la energía y los costes mensuales con la temporada de apertura y mantenga los controles relevantes visibles. Para un ingeniero que revisará las entradas y las conexiones en un techo oriental-oeste, seleccione **Revisión del proyecto eléctrico** y proporcionar el diagrama DXF con el informe. Para que un revizor evalúe una estimación basada en el tiempo de fallback elige **Energía e hipótesis** incluye la serie horaria.

bajo **Capítulos**, desmarque una sección innecesaria y verifique si desaparece de los contenidos. Si una entrada es invalida, sobre ella para leer la razón. Por ejemplo, un diseño eléctrico que no tiene datos de inversor requiere un retorno a **Instalación**. Si el capítulo de Economía está ausente, también ver si el balance está completado. Recomendar después de corregir la causa y revisar la selección. Los cambios en los modelos no pueden proporcionar datos perdidos.

<a id="intestazione-e-revisione"></a>
### Información y revisión de la dirección

Entrar **Cliente** Como debe aparecer en el documento, seleccione si incluir **La dirección del emplazamiento** y llenar en **Revisión**. Véase la cubierta o el título del modelo elegido. El escondimiento de la dirección no anonimizará lo entregable. También inspecciona las coordenadas, los nombres de edificios, las imágenes, los detalles de la firma, los anexos y los header de registro.

Distinguir la etiqueta de revisión impreso de la de ahorrar el proyecto. Usar **Archivo > Salva como nueva revisión** (Ctrl+Shift+R) para mantener un archivo separado junto al anterior con un sufixo secuencial como: `_R01`. Verifique el nombre de archivo real y utilice el mismo identificador en los entregados. Si cambia una cadena después de exportar, regenera al menos las salida que muestran su diseño, datos y resultados. Para las exportaciones anteriores, ver el nombre de los archivos, el tiempo de exportación y el destino. Tratar una copia como obsoleta si el proyecto ha cambiado desde la exportación.

<a id="scegliere-la-firma-e-il-logo"></a>
### Seleccionando el logotipo y la firma

Crea un perfil profesional en **Archivo > Configuraciones > Informe**. Introduce el nombre y título, registro profesional, práctica o empresa, dirección, teléfono, correo electrónico, sitio web y logotipo conforme a lo adecuado para el entregable. Véase el color del acento en la previsión. Encuentra el default en **Para los proyectos que no eligen ninguno**. El primer perfil creado se convierte en el default. Si sólo hay un perfil disponible, el programa lo utiliza para proyectos sin una elección específica.

En **Informe**, usando **Firmado por** Seleccionar un nombre para el proyecto actual. **Predeterminado** Sigue las configuraciones. **Nadie** solo deja el proyecto y la fecha y permanece seleccionada incluso si más tarde añade un perfil. Si un nombre se marca como ausente de las configuraciones, verifique si el perfil ha sido renombrado o eliminado. Esta elección controla los detalles profesionales del documento. Cada firma digital requiere un paso separado.

Los perfiles permanecen en el ordenador. El ahorro también incorpora una copia del perfil activo y el logotipo en el proyecto. En otra estación de trabajo, el control **Tal como se guardó** Verificar los detalles de contacto. Un perfil local con el mismo nombre puede tener precedencia sobre el incorporado. Véase el título real en la previsión antes de enviar el proyecto.

En el **Firma** El grupo en el bar selecciona **Logotipo** y seleccione un PNG, JPEG, GIF, WebP o SVG. Con un perfil activo, la imagen entra en ese perfil. Sin una selección, el programa puede utilizar la opción de default, crear **Mi perfil** Si no existe o te pida que escogas entre varios. **Perfil** abre las configuraciones del firmador y regresa al informe. Los comandos también están disponibles en el menú de archivos.

Si el logotipo está ausente, comparar el nombre de perfil editado con el que se encuentra en el **Firmado por**. Seleccione el perfil previsto y ver la página de nuevo. Se rechaza una imagen inolvidable y el logotipo anterior permanece. Abre la imagen de fuente para comprobarla, luego retire con una copia válida. Revisa el tamaño y el contraste aparentes en la página completa.

<a id="inserire-la-mappa-e-i-documenti-dei-componenti"></a>
### El mapa y los documentos componentes

Para mostrar cómo un encerramiento de planta afecta las líneas cercanas, actualiza el [Mapa del Sol](3-producibilita.md#ombre-e-mappa-di-irraggiamento) en la vista del diseño y esperar por los resultados de los módulos. Permite **Incluir el mapa de soleamiento**. Comienza en el modelo completo. En el modelo completo, ver la figura en el capítulo de rendimiento energético. Si un mensaje dice que el mapa está ausente o obsoleto, vuelve al diseño, lo actualiza y reabre el informe.

La cifra muestra una pérdida anual de radiación debido a obstáculos cercanos en el plano de módulo, relativamente a las condiciones después de la sombra de línea. Incluso si estuvieras mirando las horas solares de diciembre en la pantalla, el documento presenta esta cantidad anual. Si excluye capítulos que pueden contenerlo, restablecer el capítulo de producción o diseño y recaudar los contenidos.

bajo **Adjuntos**, elegir **Añadir archivos PDF…**. Seleccione las fichas de datos que coinciden con los códigos de modelo reales y espera para los controles de página. Dale a cada anexo un título que distingue el modelo y la revisión. Usar **Subir** y **Bajar** para colocar la hoja de datos del optimizador junto a su inversor parado. Usar **Quitar** Descargar la versión supermodificada de la lista. Véase el pedido en los contenidos y abre la primera página después de cada separador.

En el PDF, los anexos siguen el capítulo final. Un documento protegido que se puede leer puede incluirse como imágenes de página. Si se excluye una hoja de datos, lea la razón y obtenga una copia accesible. Salvar el `.mer` El proyecto incorpora los anexos disponibles, que se reconstruyen en el cache cuando se abre. Si un proyecto más antiguo mantiene sólo un camino quebrado, recupera el PDF original, añade de nuevo y salva una revisión.

<a id="navigare-nellanteprima"></a>
## Navegar en la previsión

Abrir **Índice** junto a las páginas. Expande un capítulo con la bala y haga clic en una sección para saltar a la parte superior de su página. Al escurrir, el programa destaca la entrada actual. Cerrar los contenidos con la cruz para obtener ancho y reabrirlos con **Índice**. El programa recuerda la elección entre sesiones.

Lea la página actual y total en la barra fija. Introduce un número entre 1 y el total y presiona Enter. Con el foco en la previsión, use Page Up y Page Down para mover entre páginas, Inicio y Fin para las primeras y últimas páginas, también con Ctrl. Escalando con la rueda o touchpad y zoom con Ctrl+wheel. Si las claves mueven un cursor de texto en un campo, haga clic en la previsión primero.

Para comprobar una tabla larga, vaya a su sección y cambie una opción de composición. Después de la regeneración, el programa busca la misma sección o capítulo en su nueva página. Si lo excluye, la previsión se mantiene alrededor del capítulo o página más cercana. Recueja cualquier referencia de página escrita manualmente antes de exportar.

<a id="copiare-il-testo-di-una-pagina"></a>
## Copiar el texto de una página

En una página, haga clic derecho o presione el Menú o Shift+F10. **Copiar texto de la página** Póngase el texto de toda la página en el clipboard. **Leer el texto de la página…** Abrir un panel selectable sin cambiar el clipboard. Utilice el último para extraer sólo la descripción de la fuente del tiempo, por ejemplo. Espera la extracción de fondo. Si cambia o cierra la previsión, los resultados obsoletos se descuidarán.

En una página de imagen solo la copia puede ser desactivada después de la verificación. El lector no realiza OCR. Para las tablas y fórmulas, comparar el orden de texto con el original y comprobar los signos, suscripciones y unidades. Para el trabajo de la hoja de espalda, utilice el registro. La falta de texto extraible no impide la exportación de informes.

<a id="esportare-la-relazione-e-le-note"></a>
## Exportación del informe y las notas

Elegir **Archivo > Exportación del informe (PDF)** y Ctrl+E. En el diálogo, seleccione un formato y un nuevo nombre de archivo que identifica la variante y la revisión. Si **Números desactualizados** Aparece, escoge **Calcular y luego exportar** para el tema actual. **Exportar con estos números** Conserva los resultados anteriores. Si no puede establecer qué configuración representan, cancelar y rechazar el diseño. Si se está preparando la previsión, espera que el archivo termine escribiendo antes de abrirlo.

Seleccione PDF para conservar el diseño de la página y revisar el texto y los anexos juntos. Para la edición más completa, se utiliza el **OpenDocument, texto editable** Filtros para `.odt` o **Documento de palabras, editable** Para `.docx`. El texto y las tablas son editables, las fórmulas se converten en el formato objetivo y los gráficos y las tarjetas pueden ser imágenes. Los adhesivos se llaman archivos separados. Entregue el documento editable cuando sea necesario.

Reabre el documento en la aplicación de destino. Verificar las brechas de página, los contenidos, las largas fórmulas, las líneas divididas y los modelos de equipos. Las páginas diferentes pueden cambiar números de páginas. Si no existe una dependencia de formato editable, conserva el mensaje y vea la salida disponible de PDF. Las editorias del documento externo no vuelven al proyecto y deben ser contempladas en la próxima revisión.

Usar **Archivo > Copiar las notas para el informe** Copiar los pasajes de las reglas aplicadas por el programa con sus fuentes. Paseos en un proyecto y verifique que las condiciones mencionadas coinciden con la variante que se entrega. Estas notas sirven un propósito diferente del texto extraído de una sola página. Mantenerlos dentro del ámbito del trabajo descrito por el proyecto.

<a id="esportare-le-serie-orarie"></a>
### Serie horaria de exportación

Con la producción calculada, elige **Archivo > Exportación de la serie horaria (CSV)** o **CSV** en el bar de la reportaje. Para proporcionar tanto los datos como el método, se puede **Exportar también el registro de los cálculos** y exportar el informe. Mira al lado de él para los dos archivos que comparten su nombre de base, el registro de cálculos CSV y el PDF “Cómo se computa”. El **Registro de los cálculos** El capítulo controla las páginas dentro del documento. Véase la opción separada para archivos adicionales.

Importa el CSV como texto UTF-8. Mantenga la apertura `#` líneas para documentar el proyecto, variante, fuentes y definiciones de columna. Comienza la mesa en **Hora local**. El separador de campo es un semicolo para commas decimal y un comma para puntos decimal. Si todos los valores permanecen en la primera columna, corregir el delimitor. Si aparecen como texto o se multiplican por mil, verifique el formato de número.

Véase las líneas horarias típicas de 8,760, excluyendo los comentarios y los títulos. El **El UTC** La columna junto al tiempo local da el descuento. Mantenga que se distingue las horas repetidas en otoño. Compare la irradiación horizontal y en plano en W/m², la temperatura del aire y, cuando esté disponible, la temperatura celular en °C. Sumado **Producida** en kWh para comprobar el total anual. Las columnas de inversor individual DC y AC, donde están presentes, rompen el rendimiento. Añadiéndolos a la producción sería doble cuota de energía.

Con un equilibrio disponible, busque **Consumida**, **Autoconsumida**, **Vertida** y **Tomada**. Si las columnas están faltando, verifique que el consumo y el equilibrio se han calculado con éxito. Durante una hora con 5 kWh consumido y 3 auto-consumido, esperar 2 tirados. Con el almacenamiento, el consumo propio incluye descarga útil. El CSV no etiquete todos los flujos de almacenamiento internos y el cortamiento. Si la generación se diferencia de la auto-consumo y las exportaciones, vuelve a la [Equilibrio](5-bilancio.md#autoconsumo).

<a id="preparare-la-pianta-dxf"></a>
## El plan de DXF

Elegir **Archivo > Exporta el plan como DXF...** o **DXF** En el bar. Introduce un nuevo nombre y seleccione **Coordenadas** y **Qué va en la planta**. El dibujo sigue el layout real. Una salida de subcampo vacía no es suficiente para una hoja de diseño de módulos. Para un control eléctrico, primero verifique si se resuelven las conexiones, optimizadores y entradas. El programa todavía puede producir geometría si no puede reconstruir las líneas.

<a id="scegliere-il-riferimento-delle-coordinate"></a>
### Elegir el marco de coordenadas

**Coordenadas locales del proyecto (m)** Pone el punto de lugar en el origen con X Oriente y Y verdadero Norte. Elige esto para un detalle independiente de una canopa recogida en Meridiana. En CAD, mide la distancia entre dos columnas y vea la dirección de la línea relativa al norte.

**Coordenadas UTM del emplazamiento (m)** utiliza WGS 84 en la zona de sitio y cuenta con la convergencia meridiana. Para los edificios que se espalzan a lo largo de un plato, ver la zona, el código EPSG declarado y recibir unidades de encuentro. Si la origen se ajusta pero el final lejano se divide, verifique la rotación entre el norte de la red y el norte verdadero antes de mover los bloques.

**Coordenadas del archivo de donde vinieron los edificios** Utiliza el diseño disponible o el modelo IFC. Elige para sobreplantar el layout en el original. Si la opción está desactivada, lea la razón. Un edificio dibujado directamente puede no tener referencia importada. Verifique la geometría de origen y anchura en la copia correcta del proyecto. El intercambio de coordenadas locales requiere un acuerdo con el destinatario sobre la ubicación.

El modelo es siempre 1:1 en sus propias unidades. Un dibujo de fuente puede usar metros, centímetros o millímetros. Comprobación `$INSUNITS` y la medición entre dos puntos conocidos. Un lado 12 m debe medir las unidades 12,000 en un millimetro de dibujo mientras que la dimensión impreso permanece en metros. Si el error es un factor de mil, comproba las unidades de inserción en ambos dibujos antes de aplicar una escala manual.

<a id="comporre-i-contenuti-del-disegno"></a>
### Seleccion de contenido de dibujo

Todas las siete opciones se inician seleccionadas. Para un CAD sobrelay solo se mantiene el contenido requerido. Para las hojas de instalación, mantenga la geometría, los límites y el cableado juntos. Verifique cada opción en el archivo reabierto.

**Edificios, faldones, cumbreras y petos** Se trata de una referencia arquitectónica. En los techos hippedados, ver las rías, las colinas, las valleas y las direcciones del campo. En una canopy check columnas y beams. Si el destinatario ya tiene el dibujo de base, puede omitir esta parte después de verificar la alineación.

**Obstáculos y zonas libres** Conserva las obstáculos y las zonas reservadas. En un techo con luces de techo y planta de proyección, comprobar las posiciones, los altos obstáculos y las clarancias. Una distancia entre los módulos sin la correspondiente salida puede ser equivocada para el espacio disponible.

**Módulos y subcampos** Exporta el diseño con bloques y atributos. Si un techo lleva módulos de dimensiones similares pero diferentes wattajes, verifique el modelo y la potencia de un bloque por tipo y el calendario cuentan. Una proyección oblique puede utilizar un bloque anónimo con el tipo en su descripción. Un rectángulo proyectado solo no puede identificar el producto.

**Cadenas y optimizadores** Añade los circuitos. Trace un identificador desde el horario al plan. Por ejemplo, `S03` Se corresponde con la capa `FV-S03`. Desactivar para aislar la ruta y ver si los terminales y optimizadores asociados también desaparecen. Revierte y compare el orden de módulo con el diagrama. Con optimizadores pagados también comprobar cualquier dispositivo que sirva sólo un módulo.

**Inversores y sus entradas** Los registros de los dispositivos y las tareas de entrada. Para una planta con varias unidades idénticas, verifique el inversor y los números de entrada así como el modelo. Sin hojas, la lista de entrada acompaña la geometría en el espacio de modelo. Una cadena sin una entrada válida llama a un control de diseño eléctrico antes de emitir instrucciones de conducción.

**Cotas principales** Añade dimensiones en metros. Verifique una dimensión general y una local con herramientas CAD. Las dimensiones nativas y los líderes pueden ser inspeccionados en el dibujo. Después de un cambio de geometría, regenerar los entrevistas del proyecto para actualizar los horarios también.

**Planos A0 con escalas y espacio para el cajetín A4** Crea los layouts impresos. Claro que se entrega sólo el modelo 1:1 no marcado. Seleccione para un plan general, sectores, diagramas y horarios. Elegir **Exportar**, espera para la finalización y inspecciona tanto el espacio de modelo como los layouts solicitados en CAD.

<a id="leggere-e-stampare-le-tavole"></a>
### Leer y imprimir las hojas

Abrir `FV-A` para el plan general. Para un pequeño modelo sin líneas tiradas, esto puede ser la única hoja si la escala general es suficiente. En un lugar con edificios amplios, se encuentra el sector que contiene el techo para inspeccionar y abrir el `FV-B` La serie, por ejemplo `FV-B01`. El gráfico de diseño y conexión sirve para diferentes fines. Leer la escala junto a cada vista. El diagrama es esquemático y un símbolo de brecha abre las líneas largas. Utilice el calendario para la cuota de módulos real.

Si las tablas o los diagramas continúan, siga las referencias a `FV-C` -Las listas para los horarios adicionales y `FV-D` para las conexiones. Verifique la última línea antes de la pausa y la primera después de ella. El número de hoja depende de las extensiones, los productos, los sectores y los circuitos. Las páginas de vista se refieren al mismo modelo. Los módulos que se ven de nuevo en los detalles no se cuentan como unidades adicionales.

Reserva el espacio inferior derecho para un bloque de título de un retrato A4. Imprimir el diseño en A0 al 100% con disminución de la página. Como un cheque, una línea de 10 m en una vista marcada 1:100 debe medir 100 mm en papel. Si las mediciones de modelo son correctas pero la impresión se reduce, verifique el tamaño del papel, la superficie de la trama y la escala de salida antes de editar el dibujo.

<a id="consegnare-il-modello-ifc"></a>
## El modelo IFC

Elegir **Archivo > Exporta el modelo como IFC4...** o **IFC4** En el bar. Seleccione el contenido en el filtro de diálogo antes de introducir un nuevo nombre. Para un edificio modelado directamente y un destinatario sin base arquitectónica, seleccione **IFC4: El modelo completo**. Verifique el lugar, los edificios y las tiendas, los plazos de techo, los parábolos, los obstáculos y los módulos en el espectador. Distinguir la geometría de construcción simplificada del modelo PV de los detalles del arquitecto.

Para que un coordinador mantenga separados los modelos de disciplina, seleccione **IFC4: La planta solo**. El archivo mantiene la referencia espacial para los módulos de sobrecarga, las estructuras de canopy y el sistema eléctrico sin duplicar edificios. Cargue junto al modelo arquitectónico y vea dos rincones lejanos en el plano y la elevación de un módulo por encima del techo en la sección. Un descuento vertical puede escapar de la detección en una vista superior solo.

Para un solo archivo que conserve la arquitectura original, seleccione **IFC, la planta se añade al modelo del arquitecto que vino de**. La fuente IFC y una referencia de importación válida deben estar disponibles. El programa añade entidades a una copia utilizando el esquema de fuente. Utilice un nombre diferente del original. Si el archivo se movió, restablecer el acceso al original en el camino esperado. Si ya contiene la planta, comience con el modelo arquitectónico limpio.

El reparto de edificios puede invalidar el anchor. Si se ha flagrado, reestablecer la referencia en una revisión separada o acordar una entrega independiente y verificar su posicionamiento. Para un modelo rotado, vea el norte y la orientación también. El filtro DXF en el mismo diálogo abre las opciones para un plan de dos dimensiones. IFC y DXF pueden utilizar la geometría disponible incluso antes de un cálculo anual. Si el programa informa que IfcOpenShell para IFC o ezdxf para DXF está ausente, mantenga el proyecto y utilice una estación de trabajo con el componente indicado.

En el archivo IFC4 inspecciona un módulo como un `IfcSolarDevice`, su grupo subcampo, el circuito de la cordilla y el inversor. Verificar las propiedades del producto, así como los objetos cuentan. Una forma puede ser reutilizada en muchos casos. Un inversor eléctrico puede estar presente sin una ubicación física. La instalación requiere un dibujo que define su posición.

En un techo complejo también ver cualquier avión auxiliar. IFC4 los representa como virtuales `IfcAnnotation` Las referencias antes de la colocación. Un avión sin módulos no es un escudo adicional. Para comprobar las cantidades de panel, filtrar los instantes del dispositivo solar y compararlos con los módulos colocados, incluyendo cualquier línea aún fuera. Las propiedades de intercambio no garantizan las familias paramétricas nativas en la solicitud receptora.

<a id="trasferire-la-variante-fotovoltaica-in-json"></a>
### Transferir la variante PV como JSON

Para intercambiar datos para la configuración activa seleccione **Archivo > Exportación de la variante PV (JSON) ...**. especificar una nueva `.json` El archivo . El exportador rechaza un destino existente. Verifique el identificador de variantes, las coordenadas de sitio y la zona horaria, los modelos de módulos, las tablas de montaje, los módulos y las conexiones DC en la aplicación receptora. Si la colocación no puede ser resuelta, verifique el subcampo especificado, las dimensiones de los componentes y la potencia calificada antes de retraer.

El JSON describe una variante. Para una propuesta de retorno, sigue el [Procedimiento de cambio de variante PV](README.md#esportazione-della-variante-fv). Mantenga el proyecto nativo para las otras alternativas, datos de trabajo y trabajos de diseño adicionales. Revise los datos de ubicación incluidos en el archivo antes de compartirlo.

<a id="ambito-del-profilo-normativo"></a>
## El alcance del perfil regulador

El perfil regulador se salva en el proyecto y se separa del perfil profesional que firma el informe. Cambiar el lenguaje o la firma no cambia las calculaciones. Los formatos de proyectos anteriores utilizan Italia. Los controles de firma no seleccionan un perfil regulador.

Con el perfil genérico de la IEC, verifique el aviso de alcance. El documento cubre los cálculos físicos y los datos declarados y deja inestimables las obligaciones locales y el cumplimiento de la normativa. Los controles eléctricos cubren datos físicos conocidos. La falta de información no puede constituir un pasaporte. Se requieren las líneas manuales y los datos de equipos declarados.

Geometría, sol, sombra, simulación, almacenamiento y los cálculos financieros comunes permanecen disponibles. Sin consumo explícito, el perfil utiliza cero. Distribuye los volúmenes declarados uniformemente durante las horas reales y mantiene las lecturas horarias importadas. Se utiliza un solo `ALL` Bandas y defectos a UTC sin una zona horaria explícita. No añade vacaciones nacionales ni distancias de seguridad del fuego.

Los precios y costes no especificados son cero. Introduce los datos de factura y de cita antes de juzgar el investimento. CER, TRASE, subvenciones nacionales y deducciones no se aplican incluso si se almacenan. Las referencias de la IEC son bibliográficas. El informe no confirma la conformidad ni autoriza la construcción. Las obligaciones locales requieren una evaluación separada.
