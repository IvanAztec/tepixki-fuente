# TEPIXKI · aplica la marca sobre un checkout de RustDesk (tag fijo) — FASE 2 (FASE 1 + sección 8).
# Uso: TEPIXKI_VARIANTE=cliente|tecnico TEPIXKI_HOST=… TEPIXKI_SERVER_KEY=… [TEPIXKI_INICIADOR=… solo tecnico]
#        python3 -I aplicar_marca.py <checkout-rustdesk> <carpeta-iconos>
# VARIANTES (25-nov, «solo recibir»):
#   cliente = lo que se entrega al público: SOLO RECIBIR (modo nativo `incoming` del motor, fijado en compilación:
#             sin caja de conexión y el núcleo rechaza toda conexión saliente) + instalación de un clic.
#   tecnico = cliente completo (NO público) que además firma sus solicitudes de conexión con el secreto de iniciador,
#             que el servidor (hbbs parcheado) exige cuando se activa. El secreto solo vive en este binario.
# Reemplazos LITERALES (sin regex) y con conteo: si un patrón esperado no aparece, FALLA ruidoso (el motor cambió
# entre versiones y hay que revisar a mano). Nunca imprime la llave del servidor. Sin defaults de secretos (R31c).
import os, shutil, sys
from pathlib import Path

# Consola de Windows en cp1252: forzar UTF-8 para que imprimir «←» no truene (falla de la corrida 43109564345).
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

VARIANTE = os.environ.get("TEPIXKI_VARIANTE", "")
if VARIANTE not in ("cliente", "tecnico"):
    print("ERROR: TEPIXKI_VARIANTE debe ser cliente o tecnico", file=sys.stderr); sys.exit(2)
APP = "TEPIXKI" if VARIANTE == "cliente" else "TEPIXKI-Tecnico"
EMPRESA = "Aztec Studio Net SA de CV"
WEB = "https://soporte.tepixki.mx"

def fallar(msg):
    print("ERROR:", msg, file=sys.stderr); sys.exit(2)

if len(sys.argv) != 3:
    fallar("uso: aplicar_marca.py <checkout-rustdesk> <carpeta-iconos>")
R, ICO = Path(sys.argv[1]), Path(sys.argv[2])
HOST = os.environ.get("TEPIXKI_HOST") or fallar("falta TEPIXKI_HOST en el entorno")
KEY = os.environ.get("TEPIXKI_SERVER_KEY") or fallar("falta TEPIXKI_SERVER_KEY en el entorno")
if len(KEY) != 44 or not KEY.endswith("="):
    fallar("TEPIXKI_SERVER_KEY no parece una llave pública ed25519 en base64 (44 car.)")

hechos = []
def parche(rel, viejo, nuevo, minimo=1):
    p = R / rel
    t = p.read_text(encoding="utf-8")
    n = t.count(viejo)
    if n < minimo:
        fallar(f"{rel}: no encontré el patrón esperado ({viejo[:60]!r}) — revisar a mano")
    p.write_text(t.replace(viejo, nuevo), encoding="utf-8")
    hechos.append((rel, n, viejo if "KEY" not in nuevo and nuevo != KEY else "(llave)"))

# 1) Nombre de la app = nombre del servicio de Windows, carpeta en Program Files, registro de «Agregar o quitar
#    programas», accesos directos y bandeja (todo deriva de get_app_name() → APP_NAME). Y la traducción en tiempo de
#    ejecución sustituye «RustDesk» por APP_NAME en todos los textos (src/lang.rs), salvo powered_by_me.
parche("libs/hbb_common/src/config.rs", 'RwLock::new("RustDesk".to_owned())', f'RwLock::new("{APP}".to_owned())')

# 2) Servidor fijo + llave pública incrustados; sin servidor público de respaldo del motor.
parche("libs/hbb_common/src/config.rs", '&["rs-ny.rustdesk.com"]', f'&["{HOST}"]')
parche("libs/hbb_common/src/config.rs", '"OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="', f'"{KEY}"')
parche("libs/hbb_common/src/config.rs", '"https://rustdesk.com/docs/en/"', f'"{WEB}"')
parche("src/common.rs", '"https://admin.rustdesk.com".to_owned()', f'"https://{HOST}".to_owned()')

# 3) Metadatos del .exe (Propiedades › Detalles, Administrador de tareas, avisos de UAC).
for rel in ("Cargo.toml", "libs/portable/Cargo.toml"):
    parche(rel, 'ProductName = "RustDesk"', f'ProductName = "{APP}"')
    parche(rel, 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{APP} Soporte Remoto"')
    parche(rel, 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{APP.lower()}.exe"')
    parche(rel, "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved.",
           f"Copyright © 2026 {EMPRESA}")  # el aviso AGPL vive SOLO en Acerca de > Licencias (decisión de Aztec)
parche("flutter/windows/runner/Runner.rc", '"RustDesk Remote Desktop"', f'"{APP} Soporte Remoto"')
parche("flutter/windows/runner/Runner.rc", '"RustDesk" "\\0"', f'"{APP}" "\\0"')
parche("flutter/windows/runner/main.cpp", 'std::wstring app_name = L"RustDesk";', f'std::wstring app_name = L"{APP}";')

# 4) Textos fijos de la interfaz que no pasan por translate().
parche("flutter/lib/desktop/widgets/tabbar_widget.dart", '"RustDesk",\n', f'"{APP}",\n')
parche("src/lang/es.rs", '("powered_by_me", "Con tecnología de RustDesk")', f'("powered_by_me", "{APP} · Aztec Studio")')
parche("src/lang/en.rs", '"powered_by_me"', '"powered_by_me"')  # solo verifica que la llave existe
parche("src/lang/es.rs", "Rustdesk volverá", f"{APP} volverá")  # variante con «d» minúscula, la sustitución no la ve

parche("src/platform/windows.rs", 'let caption = "RustDesk Output"', f'let caption = "{APP}"')  # MessageBox de salidas CLI
parche("src/platform/windows.rs", '.join("RustDesk")\n        .join("RustDeskCustomClientStaging")',
       f'.join("{APP}")\n        .join("{APP}Staging")')  # carpeta en C:\\ProgramData

# 5) Enlaces a la web del motor → web de TEPIXKI.
parche("flutter/lib/desktop/pages/desktop_setting_page.dart", "'https://rustdesk.com/privacy.html'", f"'{WEB}/privacidad'")
parche("flutter/lib/desktop/pages/desktop_setting_page.dart", "launchUrlString('https://rustdesk.com')", f"launchUrlString('{WEB}')")
parche("flutter/lib/desktop/pages/install_page.dart", "'https://rustdesk.com/privacy.html'", f"'{WEB}/privacidad'", minimo=2)
parche("flutter/lib/desktop/pages/desktop_home_page.dart", "'https://rustdesk.com/download'", f"'{WEB}/descargar'")
parche("flutter/lib/common.dart", "launchUrl(Uri.parse('https://rustdesk.com'))", f"launchUrl(Uri.parse('{WEB}'))")

# 6) Acerca de › Licencias: ÚNICO lugar donde queda el motor, a propósito (aviso AGPL-3.0, discreto).
parche("flutter/lib/desktop/pages/desktop_setting_page.dart",
       "'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license'",
       "'Copyright © ${DateTime.now().toString().substring(0, 4)} " + EMPRESA +
       "\\nBasado en RustDesk © Purslane Tech Pte. Ltd. · AGPL-3.0 · código fuente: " + WEB + "/fuente\\n$license'")

# 7) Íconos (ventana, bandeja, .exe, instalador).
for dst, src in {"res/icon.ico": "tepixki.ico", "res/tray-icon.ico": "tepixki.ico",
                 "flutter/windows/runner/resources/app_icon.ico": "tepixki.ico",
                 "res/icon.png": "tepixki-256.png", "res/32x32.png": "tepixki-32.png", "res/64x64.png": "tepixki-64.png",
                 "res/128x128.png": "tepixki-128.png", "res/128x128@2x.png": "tepixki-256.png",
                 "res/logo.svg": "tepixki.svg", "res/scalable.svg": "tepixki.svg"}.items():
    s = ICO / src
    if not s.is_file():
        fallar(f"falta ícono {s}")
    shutil.copyfile(s, R / dst); hechos.append((dst, 1, f"← {src}"))

# 8) FASE 2 (11-nov): huecos detectados al comparar contra la receta de rdgen.
#    - InternalName/OriginalFilename del recurso del runner Flutter (Propiedades > Detalles del .exe).
#    - Icono que pinta la propia interfaz Flutter (barra de titulo, administrador de conexiones):
#      flutter/assets/icon.svg (assets/icon.png no existe en 1.5.1; el codigo cae al .svg).
#    - El nombre del .exe (TEPIXKI.exe) y la carpeta temporal del autoextraible los pone el workflow al empaquetar.
parche("flutter/windows/runner/Runner.rc", 'VALUE "InternalName", "rustdesk" "\\0"', f'VALUE "InternalName", "{APP.lower()}" "\\0"')
parche("flutter/windows/runner/Runner.rc", 'VALUE "OriginalFilename", "rustdesk.exe" "\\0"', f'VALUE "OriginalFilename", "{APP}.exe" "\\0"')
if not (R / "flutter/assets/icon.svg").is_file():
    fallar("flutter/assets/icon.svg no existe: el motor cambio, revisar a mano")
shutil.copyfile(ICO / "tepixki.svg", R / "flutter/assets/icon.svg"); hechos.append(("flutter/assets/icon.svg", 1, "<- tepixki.svg"))

# 9) FASE 3 (11-nov, «un clic»).
#    a) Leyenda inferior «Para una conexión más rápida, configure su propio servidor» (setup_server_tip): se pinta
#       cuando la UI cree que se usa el servidor público del motor. Nuestro servidor va incrustado, así que se apaga
#       en la UI (init + lectura) y su liga de «precios» del motor apunta a la web TEPIXKI. La lógica de red NO se toca.
CP = "flutter/lib/desktop/pages/connection_page.dart"
parche(CP, "final _svcIsUsingPublicServer = true.obs;", "final _svcIsUsingPublicServer = false.obs;")
parche(CP, "_svcIsUsingPublicServer.value = await bind.mainIsUsingPublicServer();", "_svcIsUsingPublicServer.value = false;")
parche(CP, 'const url = "https://rustdesk.com/pricing";', f'const url = "{WEB}";')
#    b) CompanyName / LegalCopyright: ya no «Purslane Tech» en Propiedades › Detalles del .exe y del instalador.
parche("flutter/windows/runner/Runner.rc", 'VALUE "CompanyName", "Purslane Tech Pte. Ltd." "\\0"', f'VALUE "CompanyName", "{EMPRESA}" "\\0"')
parche("flutter/windows/runner/Runner.rc", 'VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved." "\\0"',
       f'VALUE "LegalCopyright", "Copyright © 2026 {EMPRESA}" "\\0"')
for rel in ("Cargo.toml", "libs/portable/Cargo.toml"):
    parche(rel, "[package.metadata.winres]\n", f'[package.metadata.winres]\nCompanyName = "{EMPRESA}"\n')
if VARIANTE == "cliente":
    #    c) UN CLIC. El autoextraíble (libs/portable) ya sabe instalar: con args vacíos Y nombre «*install.exe» lanza
    #       «--install» (asistente con botón). Se cambia a: doble clic sin argumentos = «--silent-install» (instala en
    #       silencio como servicio, accesos directos, arranque con Windows, entrada en «Agregar o quitar programas»),
    #       sin depender del nombre del archivo (los navegadores/WhatsApp lo renombran: «TEPIXKI (1).exe»).
    parche("libs/portable/src/main.rs", 'let click_setup = args.is_empty() && arg_exe.to_lowercase().ends_with("install.exe");',
           "let click_setup = args.is_empty();")
    parche("libs/portable/src/main.rs", 'args = vec!["--install".to_owned()];', 'args = vec!["--silent-install".to_owned()];')
    #       Tras instalar en silencio el motor solo arranca la bandeja; el cliente necesita VER su ID y «Listo», así que
    #       también se abre la ventana (igual que el asistente normal). Solo la llamada de install_me (1 ocurrencia).
    parche("src/platform/windows.rs", "    run_after_run_cmds(silent);\n    Ok(())\n}", "    run_after_run_cmds(false);\n    Ok(())\n}")


# 10) 25-nov «SOLO RECIBIR» (cerrar el uso libre del servidor).
#     El motor 1.5.1 trae un modo nativo `conn-type=incoming` (config::is_incoming_only): la interfaz Flutter oculta la
#     caja «Controlar equipo remoto» y el NÚCLEO (src/client.rs, Client::_start_inner) rechaza toda conexión saliente con
#     «Incoming only mode», incluidas las lanzadas por línea de comandos (--connect). Normalmente ese modo llega en un
#     custom.txt firmado por RustDesk (que no tenemos): aquí se fija en compilación. Solo se permite el «cambio de lado»
#     verificado que hace el propio motor. La variante técnico no lleva este parche.
if VARIANTE == "cliente":
    parche("libs/hbb_common/src/config.rs", '.map_or(false, |x| x == ("incoming"))', '.map_or(true, |x| x == ("incoming"))')
else:
    # TÉCNICO: demuestra que es iniciador autorizado con un token HMAC-SHA256 (no manda el secreto): licence_key = llave pública +
    # HMAC(SHA256(secreto), "tpx1|<ctx>|<valor>"). Tres puntos: PunchHoleRequest (hbbs), RequestRelay (hbbs) y RequestRelay (hbbr).
    # El valor del secreto NUNCA se imprime ni se escribe en el resumen (R31). El módulo es el MISMO código que usa el servidor.
    SEC = os.environ.get("TEPIXKI_INICIADOR") or fallar("falta TEPIXKI_INICIADOR en el entorno (variante tecnico)")
    if len(SEC) < 32 or not all(c.isalnum() or c in "-_" for c in SEC):
        fallar("TEPIXKI_INICIADOR debe tener >= 32 caracteres [A-Za-z0-9_-]")
    AQUI = Path(__file__).resolve().parent / "tpx"
    cuerpo = (AQUI / "tpx_licencia_cuerpo.rs").read_text(encoding="utf-8")
    extra = (AQUI / "tpx_licencia_cliente_extra.rs").read_text(encoding="utf-8")
    if extra.count("__TPX_SECRETO__") != 1:
        fallar("tpx_licencia_cliente_extra.rs: marcador de secreto inesperado")
    modulo = ("#![allow(non_snake_case, dead_code)]\nuse hbb_common::sodiumoxide::crypto::{auth::hmacsha256 as TPX_hmac, hash::sha256 as TPX_sha};\n"
              + cuerpo + extra.replace("__TPX_SECRETO__", SEC))
    (R / "src" / "tpx_licencia.rs").write_text(modulo, encoding="utf-8"); hechos.append(("src/tpx_licencia.rs", 1, "(módulo nuevo; secreto incrustado, no impreso)"))
    parche("src/lib.rs", "mod client;\n", "mod client;\nmod tpx_licencia;\n")
    parche("src/client.rs", "            nat_type: nat_type.into(),\n            licence_key: key.to_owned(),",
           "            nat_type: nat_type.into(),\n            licence_key: crate::tpx_licencia::tpx_punch(&key, &peer),")
    parche("src/client.rs", "                secure,\n                switch_code: switch_code.to_owned(),\n                ..Default::default()",
           "                secure,\n                switch_code: switch_code.to_owned(),\n                licence_key: crate::tpx_licencia::tpx_relay_hbbs(&key, peer, &uuid),\n                ..Default::default()")
    parche("src/client.rs", "            licence_key: key.to_owned(),\n            id: peer.to_owned(),\n            uuid,",
           "            licence_key: crate::tpx_licencia::tpx_relay_hbbr(&key, &uuid),\n            id: peer.to_owned(),\n            uuid,")

for rel, n, que in hechos:
    print(f"OK {rel}  x{n}  {que[:70]}")
print(f"VARIANTE={VARIANTE} APP={APP}")
print(f"PARCHES={len(hechos)}")
