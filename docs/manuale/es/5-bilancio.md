<a id="5-bilancio-ed-economia"></a>
# 5. Balance y economía

En un centro de distribución con barras de carga a la parte oriental y un almacén a la parte occidental, el diseño de alto nivel todavía puede dejar el inicio del transportista de la mañana dependiente de la red. Comienza con una variante sin almacenamiento o un límite de exportación. Computa la producción con el tiempo elegido, vea los cambios en [Consumo](4-consumi.md) y abierto **Balance y economía** con Ctrl+5. Después de cada cambio, seleccione **Calcular** y ver el variante, la fuente y el resumen de la planta calculado antes de comparar los números.

<a id="autoconsumo"></a>
## Autoconsumo

Esta cifra responde a la pregunta de un productor. ¿Cuánto de toda la energía generada llega a las cargas locales, directamente o desde la batería? Sin almacenamiento, una hora con 6 kWh de generación y 2 kWh de demanda da 2 kWh de uso local y 4 kWh de exportación. Si la siguiente hora no tiene sol ni almacenamiento y requiere otro 3 kWh, la red suministra esos 3 kWh. El consumo de la misma en las dos horas es de 2 de los 6, aproximadamente 33%. No tener dos meses de demanda contra la generación ocultaría este intercambio.

En **Balance**Comenzamos con la disminución mensual de la producción. Con el almacenamiento, el segmento de consumo del bar representa el uso directo y **A la batería** Representación de la carga. El porcentaje de la tile cuenta la energía que de hecho se devuelve a las cargas además del uso directo. Añadir tanto la carga como el desembarco como energía útil contaría la misma energía dos veces.

<a id="autosufficienza"></a>
## Autosuficiencia

Desde la perspectiva del usuario, los 2 kWh suministrados en el ejemplo cubren el 40% de la demanda de 5 kWh. En el segundo **Balance** desmantelamiento, añadir suministro directo, descarga de batería y importaciones de red para cada mes. El importe debe corresponder al consumo mensual. Si el consumo de la misma es alto pero la auto-suficiencia baja, examina la expansión a los plazos de techo no utilizados. Si ya exporta pesadamente pero compra energía por la noche, intente un perfil de generación posterior o cambiar la demanda antes de dimensionar el almacenamiento.

En **Año**Cada columna representa un día y cada línea una hora de energía utilizada en el lugar. Leer las áreas de luz y oscuridad contra la escala del gráfico. Para interpretar un fin de semana lull, comparar el mismo período en **Consumo > Año**. Si la demanda de refrigeración continúa pero el suministro solar desaparece, véase el registro horario. Si la demanda también cae, el funcionamiento del sitio es la restricción.

<a id="imporre-un-limite-allo-scambio"></a>
### Establecer límite de exportación

En las propiedades económicas de **Energía vertida**y distinguir **sin límite** Desde el cero en **Limitaciones de exportación**. El cero impide todas las exportaciones. Introduce el límite en kW, recomputa y busca el kWh cortado en los detalles. En las 6 kWh horas anteriores, sin batería y con un límite de 1 kW, se utilizan 2 kWh, 1 exportado y 3 cortado. La producción disponible queda de 6 kWh. Incluye cortar junto a los segmentos de bar para reconciliar el total.

El límite se aplica después del uso directo y la carga. Si un aparcamiento de la canopa proporciona solo carga semanal, inspeccione los domingos de verano separadamente. Una batería ya llena el sábado no puede absorber el exceso indefinidamente. El paso horario apoya una estimación de energía. El comportamiento transitorio y el rendimiento del controlador de exportación requieren datos y verificaciones separados.

<a id="configurare-una-batteria-reale"></a>
### Configurar una batería real

En **Instalación > almacenamiento > Configuración**, usando **Elegir la batería…**. Identificar el sistema completo y su energía usable. Para un retrofit con un convertidor independiente, elija la combinación de AC y una batería especificada para ese uso. Para la combinación de DC, seleccione el inversor híbrido del proyecto en el **Inversor de almacenamiento**. Si la unidad esperada está ausente, verifique primero los inversores instalados en la variante.

Introduce el número de **Sistemas de batería completos en paralelo**. Dos sistemas con 5 kWh usables cada uno proporciona 10 kWh si el paro lo permite. No entre el número de módulos internos en un único sistema. Un convertidor compartido puede limitar la potencia incluso a medida que la capacidad aumenta. La eficiencia debe cubrir un viaje de ciclo completo, ya sea explicitamente especificado en esa base en la hoja de datos o introducido por el diseñador. La eficiencia de descarga solo es insuficiente.

Leer el resultado antes de aplicar. Por **Configuración incompatible**Corregir el conjunto, el modelo o la cantidad. Por **Compatibilidad desconocida**, buscar evidencias que cubren los modelos exactos, incluso dentro de una marca. Un par de documentos puede no tener límites de potencia de tensión, corriente, carga o descarga o la cantidad permitida. Si el cálculo se detiene, proporcionar datos documentados o revertir al caso sin almacenamiento. Reajuste la batería después de reemplazar un inversor híbrido. Usar **Quitar el almacenamiento** para sacar el sistema del diseño de este diálogo.

Elegir **Aplicar la configuración de almacenamiento** y ver el modelo, **Cuántos** y el costo instalado por kWh usable bajo **Balance y economía > almacenamiento**. También puedes abrir el catálogo o elegir **Sin batería** Aquí . Si cambia la cantidad, recuerde los límites en la planta. Después de la computación, comparar la capacidad y la energía suministradas a las cargas en el resumen. La capacidad mide la cantidad que puedes almacenar de una vez. La segunda cifra añade descuentos durante el año.

<a id="controllare-il-ciclo-giornaliero"></a>
### Verificar el ciclo diario

El balance comienza con el almacenamiento vacío. Cabe por el exceso de PV y descuentos contra la demanda residual dentro de los límites de potencia y capacidad. Como un cheque, en un ciclo completo 4 kWh tomado en el 90% de la eficiencia de la ruta redonda puede devolver 3.6 kWh dado suficiente demanda y tiempo. Permite que la energía esté en almacenamiento al final del período. Compare los casos de la misma situación inicial y inspecte las primeras horas activas en el registro.

El programa utiliza la producción de AC y aplica una eficiencia de rodaje equivalente una vez, incluso con el ajuste de DC. No se da crédito para recuperar el inversor clipping. El resultado no representa arbitraje tarial, carga de red de noche o autonomía de backup. Si el almacenamiento contribuye poco, busque primero por horas sobre y luego por la demanda de red posterior. Una escuela cerrada durante semanas puede faltar la segunda condición.

<a id="il-primo-anno"></a>
## El primer año

Abrir **Factura** y comparar las columnas con y sin el sistema mes por mes. El cálculo cubre el componente variable en los precios introducidos. Evitar 100 kWh a €0.25/kWh ahorra €25. Vender 40 kWh a 0,10 €/kWh en ese mismo periodo genera 4 € adicionales. No lo extraer de nuevo de la columna con el sistema. Compara las diferencias mensuales y compare con **Ahorro, primer año**permitiendo la rotación.

<a id="simulare-una-comunità-energetica"></a>
### Modelación de una comunidad energética

Bajo el perfil italiano, mantener una variante de base y permitir **La instalación está en una comunidad (CER)** en el otro. Introduce el porcentaje compartido, el precio de la zona esperado en €/MWh, TRASE en €/kWh y el porcentaje de subvención de capital. Verifique la zona que se encuentra en la dirección o seleccione Norte, Centro o Sur y Islas explicitamente. En **Cómo se calcula**, ver el área, los precios y los incentivos separados de las ventas.

Con 1,000 kWh exportado, una participación del 60% da 600 kWh de energía compartida modelada. La estimación se aplica al porcentaje de las exportaciones anuales sin reconstruir las importaciones horarias de los demás miembros. Un límite de exportación o almacenamiento puede reducir esta base. El modelo aplica la tarifa premium y el componente TRASE a la energía compartida durante los primeros veinte años de la análise. La subvención afecta a la ajuste tarial y no se deducirá automáticamente del investimento. El derecho a la documentación y la base de las suposiciones separadamente.

<a id="valore-attuale-netto"></a>
## Valor actual neto

bajo **Parámetros financieros** Establecer el término, la tasa de descuento, el crecimiento del precio de la energía, el crecimiento de costes y la degradación de módulos. El perfil italiano comienza a los 25 años, con una tasa de descuento del 4% y un crecimiento anual del 2% para ambas series. Minus uno para la degradación requiere el valor de la hoja de datos. En caso de ausencia, el cálculo utiliza 0.4% por año. La degradación reduce la producción a partir del segundo año. Mantenga separado de la degradación inicial inducida por luz.

En el valor presente neto (NPV), el gasto inicial se cuenta en total. A un 4%, un ingreso neto de 104 € un año desde ahora vale 100 € hoy. El programa suma los flujos descontados y deduce el outlay inicial. Un NPV positivo indica un exceso bajo las suposiciones mencionadas. Para probar la dependencia del crecimiento de precios, duplicar el diseño y establecer el crecimiento de precios a cero, dejando todo lo demás inalterado. Verifique la diferencia en NPV junto con la energía en kWh, que debe permanecer inalterado en este test.

<a id="il-rendimento"></a>
## Rentabilidad

bajo **Inversión y gastos de explotación** elegir entre el costo de la clave de cambio por kWp y una cuotación total. Un total positivo toma precedencia y se supone que incluirá la batería. Sin un total, por ejemplo, tomar 10 kWp a € 1,300/kWp plus 5 kWh usables a € 650/kWh. El **Inversión** La hoja debe mostrar €16,250. Con una cuotación totalmente incluida de €15,000 debe mostrar €15,000. Al eliminar el almacenamiento, actualiza también la cuotación total.

En el perfil italiano, los costes de funcionamiento comienzan a €20/kWp al año. Deficientes de reemplazo inversor hasta el año 12 a €150/kW de potencia AC. Configure el año y el costo de la cita, o use año cero para excluir el evento. Con 8 kW de CA, busca una sustitución de 1.200 € en el año elegido. El opcional **Deducción fiscal a 10 años** divide el porcentaje de inversión en diez instalaciones iguales. Sólo lo introducir como una suposición documentada.

En **Año a año** Buscar un depósito en el flujo de efectivo neto cuando se reemplaza el inversor y para el efecto de las deducciones terminan. En **Flujo de caja**Ver donde el flujo de efectivo cumulativo recupera la inversión. Distinguir el simple retorno de pago de los retorno descontados en los detalles. Si la recuperación cae fuera del período de estudio, informe como tal. La prolongación de la análise cambia la suposición económica.

El **Tasa interna de retorno** Es la tasa que hace que NPV sea cero. Si el programa no puede determinarlo, inspeccione los signos de los flujos de efectivo y utilice NPV a la tasa indicada. **Coste normalizado** divide el valor actual de la inversión, operación y reemplazo por producción discountada. Cubre toda generación, incluida la energía que no desplaza compras. Con exportaciones limitadas, comprobar el cortamiento y los ahorros reales también.

<a id="prezzi"></a>
## Precios

bajo **Energía comprada** introducir los costes variables evitables para F1, F2 y F3, incluidos los impuestos aplicables. - Las tasas fiestas que permanecen incluso sin importaciones. Para un precio fijo, el mismo valor entra tres veces. bajo **Energía vertida** Introduce el valor de venta por kWh. Un precio de €100/MWh es €0.10/kWh. Si las ventas inesperadamente dominan NPV, verifique esta conversión primero.

Los precios iniciales italianos de €0.25/kWh para compras y €0.10/kWh para ventas son indicativos. Revisión de los defectos permanentes en **Cómo se calcula** y **Comprobaciones**. Para un taller con un cambio de noche, cambie sólo F2 y verifique que el cambio en ahorros refleja el kWh realmente suministrado en esa banda. Una descarga de batería por la noche evita las compras a los precios de la hora de descarga.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## De las curvas de tamaño a las variantes

Abrir **Tamaño**. Compare el consumo propio y la auto-suficiencia a medida que los cambios de kWp, luego lee el NPV en la misma posición horizontal. La referencia marca el diseño actual. La escala de la sueca es proporcional a la generación, las potencias y cualquier cita total. Mantenga la configuración de carga y almacenamiento. Un segundo techo de cara al norte con un alto paraguas tendrá un perfil diferente. Antes de adoptar el gráfico máximo, deslizar ese techo en una variante y recomputar la sombra.

bajo **Almacenamiento** Compara la auto-suficiencia y el NPV contra la capacidad en lugar. Estas curvas exploran baterías genericas con una potencia en kW igual a la mitad de su capacidad en kWh, una eficiencia de 90% en el giro y el coste de unidad especificado. Para una cita total, la comparación sustituye la batería original, estimando su costo al mismo precio de la misma unidad. Si las placas de cobertura y NPV caen entre 5 y 10 kWh, verifique el modelo comercial más pequeño y su potencia real.

<a id="confrontare-due-progetti-realizzabili"></a>
### Comparar dos diseños construibles

Elegir **Variantes > Nueva variante de esta una...** El Ctrl+Shift+N). Dale los nombres claros de las opciones como “Bayes del Este sin almacenamiento” y “Bayes del Este con almacenamiento”. Puedes renovar la variante activa desde el menú. Seleccione el que se puede editar en la barra. El sitio, los edificios, los obstáculos y el consumo se comparten. Subcampos, equipos, conexiones, pérdidas y economías distinguen las opciones. Utilice revisiones separadas para comparar diferentes geometrías de edificios o patrones de cambio.

Corrido **Comparar las variantes...** El Ctrl+Shift+C). Espera que cada columna termine la computación. Si un error sustituye valores, vuelva a esa variante y corregirá la causa. Compare la capacidad, el rendimiento y el sombrero primero, luego la cobertura, la inversión, el NPV y el retorno. El mejor valor destacado de cada línea puede pertenecer a un diseño diferente. Copia la tabla y graba el tiempo, el perfil de carga y las fechas de cita. Para eliminar una variante, cambiar primero a otra y verifique el nombre que se quita.
