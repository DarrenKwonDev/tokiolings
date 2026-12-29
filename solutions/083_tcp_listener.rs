// Reference solution for Exercise 083 - TCP Listener
use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    let listener = TcpListener::bind(("127.0.0.1", 0)).await?;
    let addr = listener.local_addr()?;
    Ok((listener, addr))
}
