// Representative WRONG solution for Exercise 084 - TCP Client
// This file exists only for grader verification; it must fail the tests.
use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::TcpStream;

pub async fn fetch_banner(addr: SocketAddr) -> std::io::Result<String> {
    // Wrong: reads only the first chunk (at most 4 bytes) instead of until EOF.
    let mut stream = TcpStream::connect(addr).await?;
    let mut buffer = [0u8; 4];
    let n = stream.read(&mut buffer).await?;
    Ok(String::from_utf8_lossy(&buffer[..n]).into_owned())
}
