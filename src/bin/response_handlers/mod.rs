//! Stateless, authenticated phosphorus response calculations.
use axum::{
    extract::rejection::JsonRejection,
    http::StatusCode,
    response::{IntoResponse, Response},
    Json,
};
use gigi::response::{forced_response, response_trace, ForcedRequest, TraceRequest};
use serde_json::{json, Value};
use std::sync::{Arc, OnceLock};
use tokio::sync::Semaphore;

fn error(status: StatusCode, message: String) -> Response {
    (status, Json(json!({"error":message}))).into_response()
}

async fn compute<T: Send + 'static>(
    body: Result<Json<T>, JsonRejection>,
    f: fn(&T) -> Result<Value, String>,
) -> Response {
    let request = match body {
        Ok(Json(request)) => request,
        Err(e) => return error(StatusCode::UNPROCESSABLE_ENTITY, e.body_text()),
    };
    static SLOTS: OnceLock<Arc<Semaphore>> = OnceLock::new();
    let permit = match SLOTS
        .get_or_init(|| Arc::new(Semaphore::new(2)))
        .clone()
        .try_acquire_owned()
    {
        Ok(p) => p,
        Err(_) => {
            return error(
                StatusCode::TOO_MANY_REQUESTS,
                "calculation slots are busy; retry after an outstanding calculation completes"
                    .into(),
            )
        }
    };
    match tokio::task::spawn_blocking(move || {
        let _permit = permit;
        f(&request)
    })
    .await
    {
        Ok(Ok(result)) => Json(result).into_response(),
        Ok(Err(e)) => error(StatusCode::UNPROCESSABLE_ENTITY, e),
        Err(_) => error(
            StatusCode::INTERNAL_SERVER_ERROR,
            "calculation worker failed; no result was produced".into(),
        ),
    }
}

pub async fn forced(body: Result<Json<ForcedRequest>, JsonRejection>) -> Response {
    compute(body, forced_response).await
}
pub async fn trace(body: Result<Json<TraceRequest>, JsonRejection>) -> Response {
    compute(body, response_trace).await
}
pub async fn design(
    body: Result<Json<gigi::experiment_design::DesignRequest>, JsonRejection>,
) -> Response {
    compute(body, gigi::experiment_design::recommend).await
}
pub async fn design_catalog() -> Json<Value> {
    Json(
        json!({"schema_version":"1","scope":"finite-ensemble Bayesian model discrimination; caller-supplied likelihoods and shared parameter states",
        "endpoints":[{"method":"POST","path":"/v1/design/next-measurement","request_schema":"NextMeasurementRequest"}],
        "strategies":["exhaustive_information","voracity"],"voracity":"posterior predictive Hellinger geometry with singleton/pair lookahead",
        "documentation":"docs/specs/NEXT_MEASUREMENT.md","openapi":"/v1/openapi.json","concurrent_calculations":2}),
    )
}
pub async fn catalog() -> Json<Value> {
    Json(
        json!({"schema_version":"1","scope":"declared linear phosphorus compartment models and measured traces; no parameter fitting or chemical validation",
        "endpoints":[
            {"method":"POST","path":"/v1/physics/forced-response","request_schema":"ForcedResponseRequest","description":"Forced piecewise-constant response, real observation clock, independent P input/export ledger"},
            {"method":"POST","path":"/v1/physics/response-trace","request_schema":"ResponseTraceRequest","description":"Compare concentration and flow on a common real-time window; integrate their product without time warping"}],
        "documentation":"docs/FORCED_RESPONSE.md","openapi":"/v1/openapi.json","concurrent_calculations":2}),
    )
}
