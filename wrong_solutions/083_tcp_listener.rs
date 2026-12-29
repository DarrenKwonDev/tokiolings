// Representative WRONG solution for Exercise 083 - TCP Listener
// This file exists only for grader verification; it must fail the tests.
use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    // Wrong: binds an ephemeral port but reports port 0 instead of the real local_addr.
    let listener = TcpListener::bind(("127.0.0.1", 0)).await?;
    Ok((listener, SocketAddr::from(([127, 0, 0, 1], 0))))
}
