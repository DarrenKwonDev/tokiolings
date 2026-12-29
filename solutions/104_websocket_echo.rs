// Reference solution for Exercise 104 - WebSocket 에코 클라이언트
use futures_util::{SinkExt, StreamExt};
use std::net::SocketAddr;
use tokio_tungstenite::tungstenite::Message;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    let url = format!("ws://{addr}");
    let (mut ws, _response) = tokio_tungstenite::connect_async(url)
        .await
        .map_err(|e| e.to_string())?;
    ws.send(Message::Text(payload.to_owned().into()))
        .await
        .map_err(|e| e.to_string())?;
    loop {
        match ws.next().await {
            Some(Ok(Message::Text(text))) => return Ok(text.to_string()),
            Some(Ok(_)) => continue,
            Some(Err(e)) => return Err(e.to_string()),
            None => return Err("connection closed".to_string()),
        }
    }
}
