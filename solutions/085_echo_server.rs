// Reference solution for Exercise 085 - Echo Server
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

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    for _ in 0..max_connections {
        let (stream, _peer) = listener.accept().await?;
        echo_connection(stream).await?;
    }
    Ok(())
}
