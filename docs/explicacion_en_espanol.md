# Explicación del proyecto en español

Esta guía explica el proyecto paso a paso, sin asumir que sabes programar.

## La idea en una frase

Tres archivos (lista de precios, facturas y pagos) pasan por 14 revisiones automáticas. Todo lo que no cuadra queda en un reporte de excepciones para que una persona lo revise.

## Los tres archivos de datos (carpeta `data/`)

| Archivo | Qué es | Equivalente en Epic |
|---|---|---|
| `fee_schedule.csv` | La lista oficial de precios: código, descripción, departamento, código de revenue, precio y si está activo | El CDM y los fee schedules |
| `invoices.csv` | Lo que se le cobró a cada pagador | Los cargos y el claim |
| `payments.csv` | Lo que el pagador pagó y lo que ajustó | El remittance (pago + ajuste contractual) |

Todos los datos son inventados. El archivo `generate_sample_data.py` los crea y **mete errores a propósito**, para comprobar que las revisiones los encuentran.

## Cómo leer una revisión SQL

Ejemplo real del proyecto (revisión FS-02, código de revenue faltante):

```sql
SELECT
    'FS-02', 'High', charge_code,
    'No revenue code for "' || description || '"'
FROM fee_schedule
WHERE revenue_code IS NULL OR TRIM(revenue_code) = '';
```

Léelo de abajo hacia arriba:

1. `FROM fee_schedule`: busca en la tabla de la lista de precios.
2. `WHERE revenue_code IS NULL OR TRIM(revenue_code) = ''`: quédate solo con las filas donde el código de revenue está vacío. `NULL` significa "no hay nada"; `TRIM(...) = ''` atrapa los que tienen solo espacios.
3. `SELECT ...`: de esas filas, muestra el nombre de la revisión, la gravedad, el código afectado y un mensaje. Los `||` pegan textos.

Todas las revisiones tienen la misma forma: **de dónde** (FROM), **qué condición falla** (WHERE) y **qué mostrar** (SELECT).

## Los tres conceptos que más se repiten

- **JOIN:** une dos tablas por una columna en común. Por ejemplo, une cada factura con su precio oficial usando `charge_code`.
- **LEFT JOIN + `IS NULL`:** sirve para encontrar lo que *no* tiene pareja. Por ejemplo, facturas sin pago (REC-01) o pagos sin factura (REC-05).
- **GROUP BY + HAVING:** agrupa filas y filtra los grupos. Por ejemplo, agrupa por código y quédate con los que aparecen más de una vez (FS-01, duplicados).

## Qué hace `run_checks.py`, paso a paso

1. Crea una base de datos temporal en memoria. No hay que instalar nada.
2. Carga los tres CSV como tablas.
3. Ejecuta cada revisión de la carpeta `sql/`.
4. Escribe tres archivos en `outputs/`:
    - `exception_report.csv`: cada problema encontrado, uno por fila.
    - `audit_log.csv`: cada revisión que corrió, cuándo y cuántos problemas encontró.
    - `reconciliation_summary.csv`: facturado vs. cobrado, por pagador.

Un detalle de control: si una revisión no tiene consulta, el programa se detiene con un error en vez de marcarla como "aprobada". Así nunca pasa en silencio una revisión rota.

## Preguntas que te pueden hacer en una entrevista

**"¿Por qué no comparas precios para el código duplicado (CHG1005)?"**
Porque tiene dos precios. Cualquier factura que use ese código saldría como error contra uno de los dos. El duplicado ya está reportado en FS-01; primero se corrige la lista de precios.

**"La factura INV-20016 aparece como sobrepago y como pago duplicado. ¿Por qué?"**
Porque el mismo pago se registró dos veces. El sobrepago es el síntoma; el pago duplicado es la causa. Por eso las revisiones van en capas.

**"¿Qué harías con el reporte de excepciones?"**
Ordenarlo por gravedad, resolver primero las de la lista de precios (porque causan errores en cadena) y escalar lo que no se puede explicar. Nunca ajustar un número para que cuadre.

**"¿Usaste IA?"**
Sí, como asistente para escribir el código. Las reglas de negocio vienen de mi experiencia en facturación, y cada resultado se comprobó contra los errores sembrados en los datos.
