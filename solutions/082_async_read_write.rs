// Reference solution for Exercise 082 - AsyncRead / AsyncWrite
use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    let (mut writer, mut reader) = tokio::io::duplex(64);
    let write_half = async {
        writer.write_all(input).await?;
        writer.shutdown().await?;
        Ok::<(), std::io::Error>(())
    };
    let read_half = async {
        let mut buffer = Vec::new();
        reader.read_to_end(&mut buffer).await?;
        Ok::<Vec<u8>, std::io::Error>(buffer)
    };
    let (write_result, read_result) = tokio::join!(write_half, read_half);
    write_result.expect("duplex write failed");
    read_result.expect("duplex read failed")
}
