// Reference solution for Exercise 087 - Framing과 Partial Read
use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    let mut lines = Vec::new();
    loop {
        let mut line = String::new();
        let bytes_read = reader.read_line(&mut line).await?;
        if bytes_read == 0 {
            break;
        }
        if line.ends_with('\n') {
            line.pop();
            if line.ends_with('\r') {
                line.pop();
            }
        }
        lines.push(line);
    }
    Ok(lines)
}
