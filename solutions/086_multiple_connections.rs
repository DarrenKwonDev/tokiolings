// Reference solution for Exercise 086 - Multiple Connections
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

async fn echo_connection(mut stream: TcpStream) -> io::Result<()> {
    let mut buffer = [0u8; 1024];
    loop {
        let n = stream.read(&mut buffer).await?;
        if n == 0 {
            break;
        }
        stream.write_all(&buffer[..n]).await?;
    }
    Ok(())
}

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    let mut handles = Vec::with_capacity(max_connections);
    for _ in 0..max_connections {
        let (stream, _peer) = listener.accept().await?;
        handles.push(tokio::spawn(echo_connection(stream)));
    }
    for handle in handles {
        handle
            .await
            .map_err(|e| io::Error::new(io::ErrorKind::Other, e))??;
    }
    Ok(())
}
