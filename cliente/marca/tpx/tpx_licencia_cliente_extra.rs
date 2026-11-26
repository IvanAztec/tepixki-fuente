
// Lado TÉCNICO (cliente): arma la licence_key con el secreto incrustado en la compilación.
const TPX_SECRETO: &str = "__TPX_SECRETO__";
pub fn tpx_punch(llave_pub: &str, id_destino: &str) -> String {
    format!("{}{}", llave_pub, tpx_token(TPX_SECRETO, "p", &format!("{}|{}", id_destino, tpx_ventana())))
}
pub fn tpx_relay_hbbs(llave_pub: &str, id_destino: &str, uuid: &str) -> String {
    format!("{}{}", llave_pub, tpx_token(TPX_SECRETO, "r", &format!("{}|{}|{}", id_destino, uuid, tpx_ventana())))
}
pub fn tpx_relay_hbbr(llave_pub: &str, uuid: &str) -> String {
    format!("{}{}", llave_pub, tpx_token(TPX_SECRETO, "b", &format!("{}|{}", uuid, tpx_ventana())))
}
