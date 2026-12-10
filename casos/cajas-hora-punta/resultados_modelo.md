# Resultados del modelo · caso cajas en hora punta

> Datos simulados con semilla fija para mostrar el método. El efecto del piloto **no se inyecta**: sale de abrir
> cajas con la regla ÷ 20 en la simulación de colas. No representa a ninguna empresa real.

Cadena ficticia: 36 tiendas, 12 semanas por hora (36,288 filas).

## 1. Segmentación (K-means sobre el histórico, semanas 1–8)

Variables (estandarizadas): `indice_fin_de_semana` = Clientes vie–sáb 18–20 ÷ lun–jue 18–20; `pico_laborable` = Clientes lun–jue 18–20 ÷ promedio lun–jue; `ratio_pico_valle` = Hora más alta ÷ hora más baja (promedio); `presion_capacidad` = Clientes por caja instalada, vie–sáb 18–20; `articulos_ticket` = Artículos por ticket; `log_m2` = Tamaño (log m²).
El formato, la ciudad y el autoservicio no entran al modelo: se usan después para describir los segmentos.
k se elige por silueta (el más simple a menos de 0.01 del mejor).

| k | Silueta |
|---:|---:|
| 3 | 0.491 |
| 4 | 0.586 ← elegido |
| 5 | 0.537 |
| 6 | 0.550 |

- Coincidencia con el jerárquico de Ward (índice de Rand ajustado): **0.92** (1 = idénticos).
- El plano de 2 componentes principales explica 72% de la variación (útil para el gráfico de dispersión).

### Perfil de cada segmento

| Segmento | Tiendas | Formatos | Índice fin de semana | Pico laborable | Presión de capacidad | Artículos por ticket |
|---|---:|---|---:|---:|---:|---:|
| Demanda estable | 8 | Express (5), Supermercado (3) | 1.13 | 1.24 | 9.7 | 5.2 |
| Fin de semana intenso | 14 | Supermercado (8), Tienda por departamento (6) | 1.89 | 1.46 | 15.0 | 5.4 |
| Gran canasta | 6 | Hipermercado (6) | 1.50 | 1.40 | 10.6 | 16.3 |
| Salida del trabajo | 8 | Express (5), Supermercado (3) | 0.93 | 1.71 | 7.3 | 5.3 |

## 2. Reglas del árbol de decisión (profundidad 3)

Acierto al reproducir los segmentos: **97%**.

```
|--- indice_fin_de_semana <= 1.64
|   |--- ratio_pico_valle <= 1.85
|   |   |--- class: Demanda estable
|   |--- ratio_pico_valle >  1.85
|   |   |--- pico_laborable <= 1.54
|   |   |   |--- class: Gran canasta
|   |   |--- pico_laborable >  1.54
|   |   |   |--- class: Salida del trabajo
|--- indice_fin_de_semana >  1.64
|   |--- class: Fin de semana intenso
```

## 3. Piloto y tiendas espejo

Dos tiendas piloto por segmento (las de más espera en hora punta) y, para cada una, la tienda más parecida
del mismo segmento antes del piloto (vecino más cercano en espera, clientes, índice de fin de semana y presión).

Tendencias previas (semanas 1–10): la diferencia piloto − espejo cambia -0.05 min por semana (cerca de 0 = paralelas).

| Par | Segmento | Piloto | Espejo | Espera piloto antes → después | Espera espejo antes → después | Impacto neto (DiD) |
|---|---|---|---|---:|---:|---:|
| P1 | Demanda estable | Andina Breña | Andina Lince | 5.8 → 3.8 | 4.5 → 5.7 | -3.2 min |
| P2 | Demanda estable | Andina Chiclayo Centro | Andina La Molina | 5.2 → 4.2 | 5.2 → 6.0 | -1.8 min |
| P3 | Fin de semana intenso | Andina Los Olivos | Andina Jesús María | 11.4 → 5.8 | 10.3 → 12.5 | -7.8 min |
| P4 | Fin de semana intenso | Andina Cercado | Andina Magdalena | 12.7 → 5.0 | 12.3 → 15.2 | -10.6 min |
| P5 | Gran canasta | Andina San Isidro | Andina San Luis | 11.7 → 5.0 | 7.0 → 9.2 | -8.8 min |
| P6 | Gran canasta | Andina Puente Piedra | Andina Trujillo Centro | 7.5 → 4.9 | 7.1 → 9.1 | -4.7 min |
| P7 | Salida del trabajo | Andina Callao | Andina Piura Centro | 3.8 → 4.2 | 3.5 → 4.7 | -0.8 min |
| P8 | Salida del trabajo | Andina Rímac | Andina Chorrillos | 2.9 → 3.0 | 2.2 → 4.7 | -2.4 min |

## 4. Impacto en la hora punta (vie–sáb, 18–20 h)

**Agregado, ponderado por clientes (es lo que calcula el dashboard de Looker):**
- Espera en tiendas piloto: 9.2 → 4.9 min.
- Espera en tiendas espejo: 7.5 → 9.4 min (la campaña navideña y el Black Friday suben la demanda en todas).
- **Impacto neto (diferencias en diferencias): -6.2 min de espera.**

**Promedio de los pares (cada par pesa igual, sin importar el tamaño de la tienda):**
- Piloto 7.6 → 4.5 min; espejo 6.5 → 8.4 min.
- Impacto neto promedio: -5.0 min de espera y -9.7 reclamos por tienda-día en la franja.
- Pares que cumplen la meta de ≤ 5 min después del piloto: 5 de 8.
- Impacto neto promedio por segmento (min): Demanda estable -2.5, Fin de semana intenso -9.2, Gran canasta -6.7, Salida del trabajo -1.6.

Lectura: escalar primero en los segmentos con mayor impacto neto; donde la presión de capacidad supera las cajas
instaladas, la regla no alcanza y hay que evaluar autoservicio o cajas adicionales.
