// Representative WRONG solution for Exercise 104 - WebSocket 에코 클라이언트
// This file exists only for grader verification; it must fail the tests.
use std::net::SocketAddr;

pub async fn echo_once(addr: SocketAddr, payload: &str) -> Result<String, String> {
    // Wrong: never connects to the server; just upper-cases the input.
    let _ = addr;
    Ok(payload.to_uppercase())
}
