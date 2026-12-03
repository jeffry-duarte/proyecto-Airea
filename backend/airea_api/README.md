# Proyecto de grado AIREA

## Integrantes

- Jeffry Duarte
- María Paula Padilla
- Luna Hernández
- Duvan Rodríguez
- Valentina (colaboradora)

## Descripción

API FastAPI del sitio web AIREA para consulta de calidad del aire. La interfaz mantiene los endpoints `/api`; las cuentas, perfiles, sesiones e invitaciones se guardan en Supabase Postgres. Cambio de ejemplo.

## Configurar Supabase

1. Crea un proyecto de Supabase y copia la cadena PostgreSQL desde **Project Settings > Database**.
2. Copia `.env.example` como `.env` junto a este README y configura `SUPABASE_DATABASE_URL`. No pongas la contraseña de la base en variables `VITE_`, no la subas a Git ni la compartas por chat.
3. Genera un valor criptográficamente aleatorio de al menos 32 bytes y guárdalo como `AIREA_JWT_SECRET` en el mismo `.env`. Mantén este secreto privado y estable entre reinicios.
4. Instala dependencias e inicia la API desde la raíz del proyecto. Al arrancar, Alembic aplica las migraciones, actualiza las tablas necesarias y activa Row Level Security sin políticas de acceso público. La conexión a la base ocurre solo en el backend.

Para aplicar manualmente las migraciones de una base de datos que ya tiene el esquema anterior, ejecuta desde la raíz:

```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

`SUPABASE_DATABASE_URL` es obligatoria tanto en desarrollo como en producción; el backend no vuelve silenciosamente a SQLite. SQLite queda disponible solo para la migración única de datos y pruebas explícitamente habilitadas con `AIREA_TEST_MODE=1` y `AIREA_TEST_DATABASE_URL`.

En desarrollo local, el backend acepta los orígenes `127.0.0.1` y `localhost` en los puertos `8000` (backend) y `3000` (frontend). Si usas otro host o puerto, agrega su origen exacto a `AIREA_PUBLIC_ORIGINS`, separado por comas; no configures comodines.

## Configurar el asistente de OpenAI

El endpoint del asistente usa `OPENAI_API_KEY` desde el `.env` del backend. Configúrala en `backend/airea_api/.env` (copiado de `backend/airea_api/.env.example`) y reinicia la API. La clave nunca debe ir en el frontend, en una variable `VITE_` ni en el repositorio. `OPENAI_MODEL` es opcional; por defecto se usa `gpt-4o-mini`.

Si el asistente informa falta de cuota, confirma que la clave corresponda al proyecto que estás revisando, que la facturación de la API esté activa y que el límite de gasto del proyecto no se haya alcanzado. El uso de ChatGPT y el de la API se facturan por separado. Si informa un límite temporal de solicitudes, espera y vuelve a intentarlo; si persiste, revisa los límites del proyecto y del modelo.

## Administracion del sitio

Al iniciar, la API crea las tablas de avisos, ajustes de estaciones y umbrales en Supabase, con RLS habilitado y acceso de escritura solo desde el backend.

Para habilitar el panel:

1. Si la base no tiene una cuenta administradora, configura temporalmente un valor aleatorio y privado en `AIREA_ADMIN_SETUP_TOKEN` en el `.env` del backend.
2. Desde el modal de acceso del sitio, elige **Configurar administrador** e ingresa ese token para crear la primera cuenta. No compartas el token ni lo guardes en el frontend.
3. Borra el token del `.env` después de crear la cuenta. Las siguientes cuentas administrativas se crean desde **Admin > Invitaciones**; el código de un solo uso se debe compartir privadamente y vence en siete días.
4. Inicia sesión con la cuenta administradora y abre **Admin** en la barra superior.

El panel permite consultar y editar perfiles y roles de usuario, revocar invitaciones, redactar avisos públicos, cambiar el nombre/zona/visibilidad de estaciones y ajustar umbrales de avisos. Protege la última cuenta administradora y la última estación activa. Los cambios de estaciones no modifican coordenadas ni mediciones de fuentes externas; los umbrales solo afectan las opciones informativas de alerta y no reemplazan normas sanitarias.

## Migrar datos existentes

Antes de cambiar un despliegue que tenga cuentas, haz una copia de seguridad del archivo SQLite. Configura `SUPABASE_DATABASE_URL` en el `.env` ignorado por Git y ejecuta desde la raíz del workspace:

```powershell
python -m backend.airea_api.db.migrate_sqlite_to_supabase --source data/airea.sqlite
```

La migración copia cuentas (incluidos sus hashes de contraseña), perfiles, sesiones e invitaciones, y solo imprime cantidades de registros. Los roles asociados se crean en la tabla `roles`; los hashes Scrypt antiguos se convierten a Bcrypt al iniciar sesión, sin requerir las contraseñas actuales. Se puede repetir después de una migración exitosa. No borres la copia SQLite hasta verificar el acceso a la base Supabase.

El inicio de sesión usa JWT HS256 en una cookie `HttpOnly`; la sesión sigue siendo revocable en la base de datos y el rol se compara con el valor actual almacenado. Las personas deberán iniciar sesión de nuevo al desplegar el cambio desde los tokens de sesión anteriores.

El inicio de sesión limita a ocho intentos por dirección IP cada 15 minutos. Si se alcanza el límite, la API responde `429` e indica cuánto esperar en la cabecera `Retry-After`.

## Desplegar el backend en Render

El blueprint `render.yaml` está en la raíz del repositorio y configura `backend/` como directorio del servicio. Confirma que todos los archivos de `backend/` estén versionados y publicados en la rama que Render va a desplegar. El backend no debe estar marcado como archivo local sin seguimiento.

Render instalará `requirements.txt` desde `backend/`, iniciará `python run.py --production` y comprobará `GET /api/health`. El blueprint configura el servidor para escuchar externamente y usa el puerto `PORT` que Render inyecta; no fijes `PORT` a `8000` ni `HOST` a `127.0.0.1` en Render.

Al crear el servicio, configura los valores secretos solicitados por el blueprint:

- `SUPABASE_DATABASE_URL`: URL PostgreSQL de producción, con permisos para crear/actualizar el esquema y ejecutar migraciones.
- `AIREA_JWT_SECRET`: Render lo genera automáticamente en el primer despliegue; conserva el valor entre despliegues.
- `AIREA_PUBLIC_ORIGINS`: el blueprint ya permite `https://airea-jeffry-duarte.netlify.app`. Si el sitio también usa un dominio personalizado, agréguelo en Render, separado por comas y sin rutas.

El backend permite credenciales de navegador solo desde los orígenes declarados y requiere HTTPS para las cookies entre sitios. No desactives `AIREA_SECURE_COOKIES` en producción. No agregues contraseñas ni tokens al blueprint ni al repositorio. Después del despliegue, comprueba que `/api/health` responda `{"status":"ok"}` y que los registros no muestren errores de conexión o migración.

Para verificar CORS y cookies localmente, desde la raíz de este proyecto ejecuta `python -m unittest discover -s backend/tests -v`.

## Instalar y ejecutar

Desde la raiz del workspace:

```powershell
Copy-Item backend/airea_api/.env.example backend/airea_api/.env
python -m pip install -r backend/requirements.txt
python backend/run.py
python -m uvicorn backend.airea_api.main:app --reload
```
