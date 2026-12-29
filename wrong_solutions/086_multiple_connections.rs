// Representative WRONG solution for Exercise 086 - Multiple Connections
// This file exists only for grader verification; it must fail the tests.
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    // Wrong: handles connections sequentially, so a client that keeps its
    // connection open blocks every other client.
    for _ in 0..max_connections {
        let (mut stream, _) = listener.accept().await?;
        let mut buffer = [0u8; 1024];
        loop {
            let n = stream.read(&mut buffer).await?;
            if n == 0 {
                break;
            }
            stream.write_all(&buffer[..n]).await?;
        }
    }
    Ok(())
}
