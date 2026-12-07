//! Authenticated prepared queries on a bounded blocking worker pool.
use axum::{extract::{Extension,Path,rejection::JsonRejection},http::StatusCode,response::{IntoResponse,Response},Json};
use serde_json::{json,Value};
use std::{sync::{Arc,OnceLock},path::PathBuf};
use tokio::sync::Semaphore;
use super::GigiClaims;

pub async fn catalog() -> Json<Value> {
    Json(json!({"schema_version":"voracity-prepared-v1","implementation":"native-qr-delete-v1",
        "endpoints":["/v1/voracity/prepare","/v1/voracity/project","/v1/voracity/query"],
        "bounds":{"rows":4096,"atoms":64,"budget":4,"batch":128,"workers":2},
        "persistence":"immutable content-addressed frames and atomic observation batches",
        "documentation":"docs/VORACITY_RUNTIME.md"}))
}
fn error(code: StatusCode,e: impl ToString) -> Response {(code,Json(json!({"error":e.to_string()}))).into_response()}
pub async fn execute(
    claims: Option<Extension<GigiClaims>>,
    Path(action): Path<String>,
    body: Result<Json<Value>,JsonRejection>,
) -> Response {
    if !["prepare","project","query"].contains(&action.as_str()) {return error(StatusCode::NOT_FOUND,"unknown Voracity operation");}
    let owner=match claims {
        Some(Extension(c)) if !c.owner && c.ns.is_empty()=>return error(StatusCode::FORBIDDEN,"workspace namespace is required"),
        Some(Extension(c)) if !c.owner=>format!("tenant:{}",c.ns),
        _=>"owner".into(),
    };
    let request=match body {Ok(Json(v))=>v,Err(e)=>return error(StatusCode::UNPROCESSABLE_ENTITY,e.body_text())};
    static SLOTS: OnceLock<Arc<Semaphore>>=OnceLock::new();
    let permit=match SLOTS.get_or_init(||Arc::new(Semaphore::new(2))).clone().try_acquire_owned() {
        Ok(p)=>p,Err(_)=>return error(StatusCode::TOO_MANY_REQUESTS,"Voracity workers are busy; retry after an outstanding request completes"),
    };
    let root=PathBuf::from(std::env::var("GIGI_DATA_DIR").unwrap_or_else(|_|"./gigi_data".into()));
    match tokio::task::spawn_blocking(move|| {let _permit=permit;gigi::voracity::execute(&root,&owner,&action,&request)}).await {
        Ok(Ok(v))=>Json(v).into_response(),
        Ok(Err(e))=>error(StatusCode::UNPROCESSABLE_ENTITY,e),
        Err(_)=>error(StatusCode::INTERNAL_SERVER_ERROR,"Voracity worker failed; inspect the request before retrying"),
    }
}
