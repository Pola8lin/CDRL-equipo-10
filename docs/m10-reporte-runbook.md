# M10 – Integración CDRL y Ensayo Operativo (Informe y Runbook)

## 1. Objetivo y Alcance
Integrar los componentes del sistema de telemetría (evolución de esquema, paginación indexada, control de acceso basado en roles y recuperación) ejecutando un ensayo operativo reproducible bajo carga controlada, simulación de fallos y auditoría sin exposición de secretos.

## 2. Matriz de Trazabilidad (Requisitos vs. Pruebas)

| Requisito Operativo | Módulo Base | Implementación | Prueba Automatizada | Estado |
| :--- | :--- | :--- | :--- | :--- |
| Evolución compatible v1/v2 y rollback | M07 | Migración idempotente de esquemas | `tests/test_document_evolution.py` | Aprobado |
| Paginación estable bajo inserciones | M08 | Cursor KEYSET + índice compuesto | `tests/test_database_pagination_integration.py` | Aprobado |
| Rendimiento medible (p50 / p95) | M08 | Benchmark reproducible (100 muestras) | `artifacts/m08-benchmark-results.json` | Aprobado |
| Control de acceso por operación | M09 | Roles PostgreSQL (`writer`, `reader`, `operator`) | `tests/test_permissions.py` | Aprobado |
| Auditoría útil sin secretos | M09 | Sanitización de payloads en logs | `tests/test_audit.py` | Aprobado |
| Recuperación de datos ante desastre | M06 | Restauración verificada desde fixtures | `tests/test_recovery.py` | Aprobado |
| Ensayo operativo integrado (E2E) | M10 | Flujo normal, límites y fallo declarado | `tests/test_m10_operational_drill.py` | Aprobado |

## 3. Resultados del Ensayo Operativo (Carga, Fallos y Límites)
- **Rendimiento bajo carga:** En consultas profundas (offset 9,000 sobre 10,000 registros sintéticos, tamaño de página 50), la paginación KEYSET registró una latencia **p50 de 0.4805 ms** y **p95 de 0.8246 ms** (reducción del 50.94 % en p95 frente a OFFSET).
- **Resiliencia y Fallos:** Se probaron escenarios de fallo controlado (cursores corruptos, inserciones fuera de rango, abuso de privilegios `DELETE`/`INSERT` por roles no autorizados). El sistema aborta las transacciones inválidas y registra el evento sin filtrar credenciales.
- **Límites del Sistema (Sin exagerar conclusiones):**
  1. Las métricas p95 corresponden exclusivamente a PostgreSQL 16.15 ejecutándose en entorno local Docker Compose con hardware dedicado y datos sintéticos; no representan latencias de red en producción distribuida multi-región.
  2. La paginación KEYSET evita duplicados ante inserciones recientes antes del cursor, pero no ofrece aislamiento de instantánea (*snapshot isolation*) global frente a eliminaciones concurrentes.
  3. El tamaño de página está estrictamente acotado entre 1 y 100 registros para evitar degradación de memoria.

---

## 4. Runbook Operativo

### 4.1 Diagnóstico Rápido
1. **Verificar estado de contenedores y salud de base de datos:**
   ```bash
   docker compose ps