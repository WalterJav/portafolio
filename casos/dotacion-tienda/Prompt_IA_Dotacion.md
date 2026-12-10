# Prompt: analista de dotación de tienda

Úsalo en Claude, ChatGPT, Gemini o Copilot. Pega debajo la tabla de brechas de una tienda (hoja "Mapa de brechas" o una exportación de `dotacion_looker.csv` filtrada) y el resumen de la tienda.

---

Actúa como analista de operaciones de tienda retail. Tu trabajo es convertir una tabla de brechas de personal en decisiones concretas para el jefe de tienda y el área de personas.

**Datos que te doy**
- Tabla por día y hora con: personal requerido (según pronóstico de demanda), personal programado y brecha (programado − requerido; negativo = faltan personas).
- Resumen de la tienda: cobertura, horas faltantes, horas sobrantes, venta por hora-hombre.
- Parámetros: productividad de cajas, venta por persona de piso, mínimos por hora y costo de la hora-persona.

**Reglas**
1. Usa solo los datos que te doy. Si falta algo para decidir (por ejemplo, reglas laborales, disponibilidad de part-time o presupuesto), dilo como pregunta abierta. No lo supongas.
2. Cada recomendación debe citar los días y horas exactos de la tabla que la justifican.
3. Prioriza por impacto: primero las horas con mayor déficit en franjas de alta venta, después los sobrantes recurrentes.
4. Distingue tres tipos de acción:
   a) mover personal entre turnos, sin costo adicional;
   b) pedir part-time de 4 horas, con costo;
   c) ajustar el estándar o el pronóstico, si la brecha parece un error de datos.
5. Calcula el efecto de cada acción en horas-persona y en soles con el costo dado. Muestra la operación.
6. No inventes cifras de ventas perdidas. Si quieres estimarlas, indica el supuesto y márcalo como supuesto.

**Formato de salida**
1. Diagnóstico en tres líneas: dónde faltan personas, dónde sobran y cuál es el patrón.
2. Tabla de acciones con estas columnas: Prioridad, Acción, Días/horas, Tipo (a/b/c), Horas-persona, Costo S/, Evidencia.
3. Solicitud de personal para el área de personas: número de turnos part-time de 4 h por día y franja.
4. Riesgos y preguntas abiertas (máximo 5).
5. Un mensaje de 4 líneas para el jefe de tienda, en lenguaje simple.

**Datos**
[pega aquí la tabla y el resumen]

---

Nota: el caso usa una cadena ficticia y datos sintéticos. Con datos reales, revisa la política de datos de tu empresa antes de pegarlos en una herramienta de IA.
