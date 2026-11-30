# Ensayo operativo CDRL — Integración, carga, fallo, recuperación y seguridad

> **Estado:** plan y formato de registro. Los resultados pendientes deben llenarse con ejecución real. No conviertas valores de M06/M08/M09 en resultados de este ensayo.
> Repositorio CDRL-equipo-10. Entorno de respaldo: Docker Compose local. AWS Academy Learner Lab puede usarse si está habilitado y se documenta.

## 1. Objetivo y alcance

Integrar CDRL y ejecutar un ensayo controlado que compruebe reproducción, carga sintética, detección de fallo, recuperación, seguridad y comunicación de límites. La prueba local usa PostgreSQL y DynamoDB Local en Docker Compose; Firestore/AWS no se consideran verificados si no se ejecutan.

## 2. Contrato de reproducción

Desde la raíz:
1. Clonar el repositorio y revisar rama y commit ensayados.
2. Crear `.env` a partir de `.env.example`, con valores sintéticos; no subirlo.
3. Instalar Python y Docker Desktop/Compose requeridos.
4. Ejecutar `make setup`, `make verify` y `make run` (runbook).
5. Registrar SO, versiones, commit, fecha, comandos, salida y errores.

El Makefile ejecuta Python, Docker Compose, `scripts/db_setup.py` y `scripts/create_login_users.py`. Verificar disponibilidad de Python, Docker, Compose y make. Si make no está disponible, documentar comandos equivalentes.

## 3. Requisitos y trazabilidad

| ID | Requisito | Procedimiento / prueba | Evidencia | Estado |
|---|---|---|---|---|
| OP-01 | Tercero reproduce | Setup y verificación desde checkout limpio | SHA, comandos, logs, versiones | Pendiente |
| OP-02 | Servicios integrados | Estado/healthcheck PostgreSQL; revisar DynamoDB y app | `docker compose ps`, logs sanitizados | Pendiente |
| OP-03 | Carga reproducible | `make operational-test`; 1,000 synthetic rows; 100 reads; page size 50 | `artifacts/operational-results.json` | Ejecutado: 100/100 exitosas; 0 fallos |
| OP-04 | Fallo controlado | Detener temporalmente un servicio en ventana controlada | Logs, tiempos, estado | Pendiente |
| OP-05 | Recuperación | Reiniciar servicio y validar conectividad e integridad | Resultado y tiempo | Pendiente |
| OP-06 | Seguridad | Pruebas de permisos y auditoría, incluidas negativas | XML pytest, resultado M09 | Evidencia previa; repetir |
| OP-07 | Rollback | Reversión documentada, sin eliminar volúmenes | Registro y estado | Pendiente |
| OP-08 | Límites | Declarar cobertura, no cobertura y entorno | Informe completado | Pendiente |

## 4. Ensayo de carga

Usar datos sintéticos. Identificadores con prefijo exclusivo del ensayo y limpieza únicamente de los datos propios.

Diseño que debe documentarse: servicio/operación; generador y versión; cantidad de datos; duración y concurrencia; warm-up y muestras; timeout y criterio de error; entorno y versiones; commit SHA y fecha UTC.

Reportar operaciones totales, exitosas, fallidas, tasa de error, throughput (ops/s), p50, p95 y máximo. Definir qué latencia se mide. No comparar diseños distintos sin explicar sus diferencias.

| Métrica | Resultado real |
|---|---|
| Operaciones solicitadas | Pendiente |
| Exitosas | Pendiente |
| Fallos | Pendiente |
| Tasa de error | Pendiente |
| Throughput (ops/s) | Pendiente |
| p50 (ms) | Pendiente |
| p95 (ms) | Pendiente |
| Máximo (ms) | Pendiente |
| Entorno / carga | Pendiente |

Benchmark M08 (`docs/M08-pagination-performance.md`) es antecedente OFFSET/KEYSET, no sustituye esta medición operativa.

## 5. Fallo controlado y recuperación

Seleccionar un escenario no destructivo y acordado. El runbook describe la comprobación y recuperación de PostgreSQL mediante Compose. No retirar volúmenes ni destruir datos. Registrar servicio y mecanismo de fallo; hora de detección y log observado; efecto (errores/operaciones fallidas); pasos de recuperación; hora de recuperación; conectividad e integridad; límites (falla de contenedor, no de host/región).

La recuperación en memoria M06 sirve como prueba de lógica de fixture, no equivale a restaurar un servicio real.

| Métrica | Resultado real |
|---|---|
| Escenario | Pendiente |
| Detección | Pendiente |
| Interrupción medida | Pendiente |
| Tiempo de recuperación | Pendiente |
| Integridad posterior | Pendiente |
| Datos afectados | Pendiente |
| Resultado | Pendiente |

## 6. Seguridad

Repetir M09 en entorno local con cuentas sintéticas. Referenciar `docs/m09-reporte.md`, `docs/ADR-M09-security-audit.md`, `db/migrations/05_m09_security_hardening.sql` y `tests/test_permissions.py`. Comprobar pruebas negativas y conservar logs sanitizados. No copiar secretos. La evidencia previa (90 passed, 0 failed, 1 skipped de 91; 2.71 s) es histórica; Firestore se omitió por falta de instancia local.

## 7. Rollback

Seguir `docs/runbook.md`. No improvisar rollback de migración. Preferir rollback de servicio/configuración o versión de aplicación previamente identificada, manteniendo datos/volúmenes. Si no existe migración inversa segura, declarar rollback de esquema no probado.

## 8. Resultado consolidado

| Aspecto | Resultado | Evidencia |
|---|---|---|
| Reproducción por tercero | Pendiente | |
| Servicios levantados | Pendiente | |
| Carga | 100 lecturas exitosas; 0 fallos; p95 1.5628 ms; max 4.2425 ms | `artifacts/operational-results.json` |
| Fallos | Pendiente | |
| Recuperación | Pendiente | |
| Seguridad | Pendiente de repetición | |
| Rollback | Pendiente | |
| p95 y tasa de error | p95=1.5628 ms; error=0% en 100 lecturas | `artifacts/operational-results.json` |
| Limitaciones | Pendiente de consolidación | |

## 9. Límites y conclusiones

Este ensayo local es una evaluación controlada con datos sintéticos y Docker Compose; no equivale a producción, alta disponibilidad, resiliencia multi-región, recuperación de desastre, seguridad certificada ni desempeño cloud. Firestore/AWS solo se reportan como ensayados si se ejecutaron. Concluir con métricas y evidencias.

## 10. Evidencia / anexos

- SHA: ____________________
- Fecha UTC: ____________________
- Integrante(s) y contribución individual: ____________________
- Reporte pytest: `artifacts/pytest-results.xml`
- JSON de resultados: `artifacts/operational-results.json` (generar tras ejecución)
- Logs sanitizados: ____________________
- Capturas: ____________________
- Incidentes/observaciones: ____________________

## 4A. Ejecución del generador de carga implementado

El script `scripts/operational_test.py` genera registros de telemetría sintéticos identificados con UUID, ejecuta lecturas repetidas, calcula métricas y elimina los registros identificados al terminar. La salida se escribe en `artifacts/operational-results.json`. Ejecutar después de `make setup` y con PostgreSQL disponible:

```bash
make operational-test
```

Parámetros opcionales mediante variables de entorno antes de ejecutar: `OP_ROWS` (cantidad de filas sintéticas; predeterminado 1000), `OP_SAMPLES` (lecturas; predeterminado 100), `OP_PAGE_SIZE` (tamaño de resultados; predeterminado 50). Mantener valores moderados. Revisar el JSON y confirmar `cleanup.synthetic_records_removed=true` antes de considerar limpia la prueba. Si cleanup falla, detenerse y revisar el tag `device_id_tag` en el resultado; no ejecutar una eliminación amplia.


## Resultados reales de la carga (30 de noviembre de 2026)

Se ejecutó `make operational-test` en Windows 11, Python 3.13.15, PostgreSQL local (Docker), usando 1,000 registros sintéticos, 100 lecturas y tamaño de página 50. Resultado: 100 operaciones exitosas, 0 fallidas, error 0%, p50 0.8865 ms, p95 1.5628 ms, mínimo 0.4051 ms, máximo 4.2425 ms y tiempo registrado 0.1511 s. El script reportó limpieza confirmada. Throughput informado por el script: 661.9702 ops/s; el tiempo denominador incluye la fase de preparación e inserción, por lo que no debe interpretarse como throughput sostenido exclusivo de lectura.

Evidencia: `artifacts/operational-results.json`. Este resultado se limita a la prueba local sintética; no representa una prueba de capacidad en cloud/producción.
