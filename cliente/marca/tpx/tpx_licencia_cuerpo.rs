// ── TEPIXKI · «iniciador autorizado» (AGPL-3.0) ─────────────────────────────────────────────────────────────────
// Token HMAC-SHA256 que demuestra que quien INICIA una conexión conoce el secreto de Aztec, sin mandar el secreto:
//   licence_key = <llave pública del servidor> + hex( HMAC-SHA256( SHA256(secreto), "tpx1|<ctx>|<valor>" ) )
//   ctx "p" = PunchHoleRequest a hbbs   valor = "<id destino>|<ventana>"                (ventana = unix/300; se aceptan ventana-1, ventana, ventana+1)
//   ctx "r" = RequestRelay a hbbs       valor = "<id destino>|<uuid de la conexión>|<ventana>"
//   ctx "b" = RequestRelay a hbbr       valor = "<uuid de la conexión>|<ventana>"        (contexto distinto: un token de hbbs no sirve en hbbr;
//                                                 hbbr además lo acepta UNA sola vez por uuid durante 20 min: un token capturado no se reutiliza)
// Un token capturado en la red solo sirve para ese destino (y uuid) durante ≤15 min, y el de hbbr solo una vez. El secreto jamás viaja ni se escribe en el log.
pub fn tpx_clave(secreto: &str) -> TPX_hmac::Key {
    let h = TPX_sha::hash(secreto.as_bytes());
    TPX_hmac::Key::from_slice(&h.0).expect("sha256 = 32 bytes")
}
pub fn tpx_hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{:02x}", x)).collect()
}
fn tpx_de_hex(s: &str) -> Option<Vec<u8>> {
    if s.len() % 2 != 0 || !s.is_ascii() {
        return None;
    }
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).ok()).collect()
}
pub fn tpx_token(secreto: &str, ctx: &str, valor: &str) -> String {
    tpx_hex(&TPX_hmac::authenticate(format!("tpx1|{}|{}", ctx, valor).as_bytes(), &tpx_clave(secreto)).0)
}
pub fn tpx_ventana() -> u64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs() / 300).unwrap_or(0)
}
/// Verifica `licence` = llave_pub + token(ctx, valor) en tiempo constante.
pub fn tpx_verificar(licence: &str, llave_pub: &str, secreto: &str, ctx: &str, valor: &str) -> bool {
    let Some(resto) = licence.strip_prefix(llave_pub) else { return false };
    let Some(b) = tpx_de_hex(resto) else { return false };
    let Some(tag) = TPX_hmac::Tag::from_slice(&b) else { return false };
    TPX_hmac::verify(&tag, format!("tpx1|{}|{}", ctx, valor).as_bytes(), &tpx_clave(secreto))
}
