// Representative WRONG solution for Exercise 082 - AsyncRead / AsyncWrite
// This file exists only for grader verification; it must fail the tests.
use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    // Wrong: writes everything before reading anything, so input larger than the
    // 64-byte duplex buffer blocks forever. It also reads at most 16 bytes.
    let (mut writer, mut reader) = tokio::io::duplex(64);
    writer.write_all(input).await.unwrap();
    let mut buffer = vec![0u8; 16];
    let n = reader.read(&mut buffer).await.unwrap();
    buffer.truncate(n);
    buffer
}
