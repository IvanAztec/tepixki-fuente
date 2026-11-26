# TEPIXKI — código fuente (AGPL-3.0)

TEPIXKI es el soporte remoto de **Aztec Studio Net SA de CV** y está basado en **RustDesk**
(© Purslane Tech Pte. Ltd., licencia **AGPL-3.0**). Este repositorio contiene **todo lo que cambiamos**
respecto al código original, para cumplir con la licencia y para que cualquiera pueda revisarlo o recompilarlo.

No contiene llaves, contraseñas ni instaladores. No incluye historial de desarrollo interno.

## Qué hay aquí

| Carpeta | Qué es | Sobre qué código se aplica |
|---|---|---|
| `cliente/` | Parches y receta de compilación del cliente de Windows | RustDesk **1.5.1** (`github.com/rustdesk/rustdesk`, etiqueta `1.5.1`) |
| `servidor/` | Parche y Dockerfile del servidor de ID (`hbbs`) | rustdesk-server **1.1.16** (`github.com/rustdesk/rustdesk-server`, etiqueta `1.1.16`) |

### Cliente (`cliente/`)

`marca/aplicar_marca.py` aplica, con reemplazos literales y conteo (si algo no coincide, falla), tres grupos de cambios:

1. **Marca** TEPIXKI: nombre, íconos, textos, enlaces, servidor propio incrustado.
2. **Instalación de un clic** (variante `cliente`): al dar doble clic sin argumentos, instala en silencio como servicio.
3. **Solo recibir** (variante `cliente`): fija en compilación el modo nativo `incoming` del motor
   (`libs/hbb_common/src/config.rs`, `is_incoming_only`). La interfaz no muestra la caja para conectarse a otro equipo y el
   núcleo (`src/client.rs`) rechaza cualquier conexión saliente.

La variante `tecnico` (uso interno de Aztec) conserva todas las funciones del cliente y firma sus solicitudes de conexión
con un token HMAC derivado de un secreto que se inyecta en la compilación (`TEPIXKI_INICIADOR`, nunca publicado).

Para compilar: `cliente/.github/workflows/compilar-windows.yml` (GitHub Actions, Windows x64). Requiere tres secretos del
repositorio: `TEPIXKI_HOST`, `TEPIXKI_SERVER_KEY` (llave pública del servidor) y, solo para el técnico, `TEPIXKI_INICIADOR`.

### Servidor (`servidor/`)

`0001-tepixki-iniciador-autorizado.patch` es un parche pequeño (≈100 líneas, `src/common.rs`, `src/rendezvous_server.rs`,
`src/relay_server.rs`) a `hbbs` y `hbbr`. Con el servidor oficial, la «licence key» que se exige es la llave pública, que lleva
todo cliente; por eso cualquiera con un cliente puede iniciar conexiones y emparejar relays. Con el parche, si se define la
variable de entorno `TEPIXKI_INICIADOR`:

- `hbbs` exige que las solicitudes que **inician** una conexión (`PunchHoleRequest` y `RequestRelay`) traigan
  `llave pública + HMAC-SHA256(SHA256(secreto), "tpx1|<contexto>|<valor>")` (el secreto no viaja; el token es válido solo para ese
  destino y unos minutos). Ya no reenvía al receptor lo que presentó el iniciador.
- `hbbr` solo empareja un par de conexiones si al menos una trae el token de iniciador; el receptor entra con la llave pública sola.
- Quien solo **recibe** (`RegisterPeer`/`RegisterPk`) no necesita nada.

Sin la variable el comportamiento es el original. `TEPIXKI_INICIADOR_MODO=permisivo` (solo para transición) acepta además la
regla original.

Para construirlo: `docker build -t localhost/tepixki-rustdesk-server:1.1.16 servidor/` (descarga la etiqueta `1.1.16` oficial, aplica el
parche y produce una imagen que reemplaza únicamente los binarios `hbbs` y `hbbr`).

## Licencia

AGPL-3.0 (ver `LICENSE`). Los íconos y el nombre «TEPIXKI» son marca de Aztec Studio Net SA de CV y no se licencian para
reutilizarse como marca; el código sí.

Contacto: https://tepixki.mx · 844 162-8536
