# Mecánica corporal para el muñeco 3D de Bruno

Basado en guías de animación (Animation Mentor, Body Mechanics de Wavefront, CAVE Academy, Cursa) y ergonomía de levantamiento (INSST, ILO). Aplicado a la prueba de 8 segundos y al motor.

## Fases de un levantamiento (24 fps)

| Fase | Cuadros aprox. | Qué se anima | Qué se vigila |
| --- | --- | --- | --- |
| Evaluar | 4 a 8 | Mirada a la caja, inhalación corta | La caja no se mueve |
| Anticipar | 6 a 12 | Se eleva tantito y luego baja: caderas hacia la caja, rodillas se comprimen, pies separados con uno adelantado | La cadera baja antes de que la caja despegue |
| Contacto escalonado | 4 a 8 | Una mano llega 2 a 4 cuadros antes que la otra; la cabeza baja al final | Manos con cuadros distintos |
| Tomar holgura | 4 a 8 | Brazos y espalda se alargan con la caja todavía en el piso | Caja sin llave de movimiento |
| Intercambio | 6 a 10 | La caja sale del piso mientras la cadera baja o pasa por debajo; la caja responde 3 a 5 cuadros después que las caderas | Caja con retraso |
| Subida | 10 a 16 | Caderas mandan, columna sigue, pecho y cabeza llegan 2 a 4 cuadros tarde | Espaciado apretado en el esfuerzo |
| Asiento | 6 a 12 | El pecho se pasa tantito (overshoot) y regresa; la caja se acomoda | Nada frena en seco |

## Reglas para cualquier acción

- Las caderas dirigen el peso, la columna sigue, la cabeza llega al final.
- Contrarrotación: cadera hacia la carga, hombros al revés.
- Pies clavados mientras aguantan peso, uno adelantado. La rodilla se ve comprimirse y estirarse.
- Pesado: lento para arrancar y para frenar, cuadros apretados en el esfuerzo. Nada pesado va a velocidad constante.
- La carga se inclina hacia el lado que jala primero y sube en arco.
- El truco del baile: el pie recibe primero, la cadera sigue, el torso contrarresta, los brazos solo transmiten.

## Reglas de verificación antes de renderizar (checks)

1. La caja no se mueve hasta que las dos manos la tocan.
2. El primer cuadro de movimiento de la caja va 3 o más cuadros después de que arranca la cadera.
3. Las manos contactan con 2 o más cuadros de diferencia.
4. Los pies no se corren mientras soportan carga.
5. La cadera ya bajó antes de que la caja despegue.
6. La caja se inclina 3 grados o más en algún momento.
7. La plomada del centro de masa cae dentro del polígono de apoyo en todo cuadro.
8. Cabeza y pecho van 2 a 4 cuadros atrasados respecto a la cadera.
9. Hay desaceleración final y asentado (no velocidad constante).

Si una regla falla, no se entrega el render.

## Círculos y líneas

- Cada articulación es un círculo con masa; cada hueso, una línea.
- El centro de gravedad es un círculo con plomada vertical.
- Las trayectorias son arcos.
- Render de depuración con esa capa encima para comparar los arcos contra la referencia.

## Muñeco v0.02 y rig (resumen técnico)

- Altura ~1.95 m con pelo. Cabeza 0.39 x 0.36 x 0.385, centro Z 1.765.
- 19 huesos: root, hips, spine, chest, neck, head, brazos y piernas .L/.R.
- IK de piernas: L1 0.40, L2 0.39, HIPZ 0.90. Brazo: UA 0.30, FA 0.27.
- Colores: piel #D8BF97, pelo #241C16, sudadera #6B4B2A, chaleco #2F3C26, pantalón #25201A, suela #C98F35.
- Caja 0.36 x 0.32 x 0.40 sobre tarima de 0.14.
- Render: EEVEE, view_transform Standard, 24 fps, 540 x 960 en pruebas.
- Cámara de prueba: (1.05, -3.55, 1.45) mirando a (0, -0.22, 0.98), lens 45.
