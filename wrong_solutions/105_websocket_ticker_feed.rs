// Representative WRONG solution for Exercise 105 - 실시간 시세 WebSocket 구독
// This file exists only for grader verification; it must fail the tests.
use futures_util::StreamExt;
use serde::Deserialize;
use std::net::SocketAddr;
use tokio_tungstenite::tungstenite::Message;

#[derive(Debug, Clone, Deserialize, PartialEq)]
pub struct Tick {
    pub symbol: String,
    pub price: f64,
    pub qty: f64,
}

pub async fn collect_ticks(
    addr: SocketAddr,
    symbol: &str,
    count: usize,
) -> Result<Vec<Tick>, String> {
    // Wrong: forgets to filter by the requested symbol.
    let _ = symbol;
    if count == 0 {
        return Ok(Vec::new());
    }
    let (mut ws, _response) = tokio_tungstenite::connect_async(format!("ws://{addr}"))
        .await
        .map_err(|e| e.to_string())?;
    let mut ticks = Vec::with_capacity(count);
    while ticks.len() < count {
        match ws.next().await {
            Some(Ok(Message::Text(text))) => {
                let tick: Tick = serde_json::from_str(text.as_str()).map_err(|e| e.to_string())?;
                ticks.push(tick);
            }
            Some(Ok(Message::Close(_))) | None => {
                return Err("feed closed before enough ticks".to_string());
            }
            Some(Ok(_)) => {}
            Some(Err(e)) => return Err(e.to_string()),
        }
    }
    Ok(ticks)
}
