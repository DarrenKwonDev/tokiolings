// Representative WRONG solution for Exercise 085 - Echo Server
// This file exists only for grader verification; it must fail the tests.
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    // Wrong: reads only one small chunk per connection and then closes it.
    for _ in 0..max_connections {
        let (mut stream, _) = listener.accept().await?;
        let mut buffer = [0u8; 16];
        let n = stream.read(&mut buffer).await?;
        if n > 0 {
            stream.write_all(&buffer[..n]).await?;
        }
        stream.shutdown().await?;
    }
    Ok(())
}
