# Runbook CDRL — Diagnóstico, recuperación y rollback

**Alcance:** desarrollo/ensayo local Docker Compose. Datos sintéticos. No es runbook de producción ni de AWS. No subir secretos, datos personales, `.env` ni credenciales.

## 1. Antes de iniciar

- Confirmar rama, commit SHA y cambios pendientes.
- Confirmar Docker Desktop y Docker Compose instalados.
- Confirmar Python y dependencias del proyecto.
- Revisar `.env.example`; crear `.env` local con valores sintéticos. Mantenerlo ignorado por Git.
- No usar volúmenes/datos de otros ensayos sin autorización.
- Acordar ventana de prueba: las pruebas de fallo interrumpen servicios locales.

## 2. Levantar el proyecto

Desde la raíz:

```bash
make setup
make verify
make run
```

- `make setup`: prepara carpetas, inicia PostgreSQL esperando disponibilidad, ejecuta migraciones/seed y crea usuarios.
- `make verify`: ejecuta `scripts/verify.py`, que vuelve a invocar setup y luego pytest; produce `artifacts/pytest-results.xml`.
- `make run`: inicia Compose en primer plano.

En otra terminal:

```bash
docker compose ps
docker compose logs --tail=100 postgres
docker compose logs --tail=100 dynamodb
docker compose logs --tail=100 cdrl-app
```

Si make no está disponible, comandos equivalentes documentados: `docker compose up -d --wait postgres`, `python scripts/db_setup.py`, `python scripts/create_login_users.py`, `python scripts/verify.py` y `docker compose up`. Registrar la sustitución y verificar dependencias y variables.

## 3. Diagnóstico inicial

| Síntoma | Diagnóstico | Acción segura |
|---|---|---|
| Docker/Compose no disponible | `docker --version`, `docker compose version` | Iniciar/actualizar Docker Desktop |
| PostgreSQL no healthy | `docker compose ps`, logs, `pg_isready` | Revisar puerto, env sintético y healthcheck; no borrar volumen |
| Puerto 5432 ocupado | Revisar proceso y `POSTGRES_PORT` | Ajustar puerto en .env y confirmar que cliente usa valor |
| Migración falla | Logs setup/SQL; revisar commit | Conservar logs; no improvisar comandos ni alterar migración histórica |
| Pruebas fallan | `artifacts/pytest-results.xml`, salida pytest | Reproducir, guardar SHA/versiones e investigar |
| DynamoDB Local no responde | `docker compose ps`, logs, puerto 8000 | Confirmar contenedor y puerto/configuración |
| Roles no autentican | Variables locales, script de usuarios, logs sanitizados | Revisar variables; no imprimir/subir contraseñas |
| Firestore omitido | Reporte de prueba e instancia | Reportar omitido; no declararlo verificado |

## 4. Validación

```bash
docker compose ps
docker compose logs --tail=100 postgres
docker compose logs --tail=100 dynamodb
docker compose logs --tail=100 cdrl-app
```

PostgreSQL declara healthcheck `pg_isready`. DynamoDB Local y cdrl-app no declaran healthchecks en Compose; estado running no garantiza funcionalidad. Validar la operación requerida y registrar evidencia.

## 5. Ensayo controlado de fallo PostgreSQL

**Solo en entorno aislado, con datos sintéticos y ventana acordada.**

1. Guardar estado inicial y logs sanitizados (`docker compose ps`).
2. Confirmar PostgreSQL responde y pruebas funcionales iniciales aprobadas.
3. Detener solo el contenedor PostgreSQL:
   ```bash
   docker compose stop postgres
   ```
4. Observar el efecto desde cliente/proceso ensayado; registrar detección, fallos y latencia. No ejecutar escritura masiva durante la interrupción.
5. Reiniciar:
   ```bash
   docker compose start postgres
   docker compose ps
   docker compose logs --tail=100 postgres
   ```
6. Esperar healthy. Validar conexión, lectura de datos sintéticos e integridad.
7. Registrar tiempos reales y límites. La falla de contenedor no demuestra caída de host, red cloud o región.

Si no vuelve a healthy, no borrar volúmenes. Revisar logs, puerto, configuración y almacenamiento; escalar al responsable.

## 6. Recuperación y comprobación

- Confirmar healthy y conexión funcional.
- Ejecutar pruebas focalizadas y `make verify` si el entorno está estable.
- Confirmar datos sintéticos esperados e integridad del escenario.
- Comparar con evidencia previa; registrar discrepancias.
- Registrar tiempos observados. No denominar RTO sin definir alcance/objetivo.
- M06 recupera fixture en memoria; no demuestra backup/restore real de DB.

## 7. Rollback de aplicación/configuración

1. Identificar commit/version anterior que se sabe que funciona; registrar SHA.
2. Detener aplicación si el cambio requiere detenerla.
3. Revertir mediante commit revert o checkout del commit/version anterior en entorno de ensayo; no reescribir historia compartida.
4. Restaurar configuración local conocida sin copiar secretos al repositorio.
5. Levantar y verificar.
6. Registrar SHAs, comandos, resultados y fallos.

Compose usa un contenedor cdrl-app Python que permanece activo con `tail -f /dev/null`; no hay artefacto versionado ni rollout automatizado definido. El rollback descrito es de checkout/configuración en ensayo, no rollback de producción.

## 8. Rollback de migración/base de datos

- No borrar volúmenes (`docker compose down -v`) ni recrear base para resolver fallas.
- No ejecutar SQL inverso improvisado.
- No hay rollback probado para todas las migraciones. Rollback de esquema se considera no probado salvo que se cree, revise y ensaye una migración inversa explícita.
- Antes de migración destructiva real: backup verificado, plan de reversión, autorización y ventana de mantenimiento.
- En este ensayo, limitar rollback a aplicación/configuración; reportar rollback de esquema como no probado.

## 9. Seguridad y evidencias

- Fixtures sintéticos.
- No capturar contraseñas, tokens, credenciales, datos personales o cadenas de conexión.
- Revisar logs/capturas antes de subir.
- Pruebas M09 requieren credenciales sintéticas de roles localmente.
- Logger de auditoría emite metadatos; persistencia centralizada no está garantizada en configuración actual.

## 10. Cierre y limpieza

- Guardar resultados y logs sanitizados.
- Confirmar estado final de servicios.
- No eliminar volúmenes persistentes como limpieza normal.
- Limpiar solo datos identificados como propios del ensayo, revisando alcance.
- Documentar SHA, responsable, comandos, incidentes, resultados y limitaciones.
