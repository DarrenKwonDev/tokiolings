// Representative WRONG solution for Exercise 087 - Framing과 Partial Read
// This file exists only for grader verification; it must fail the tests.
use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt, AsyncReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    // Wrong: reads the whole stream and splits on '\n', producing a trailing empty
    // line when the input ends with a newline.
    let mut content = String::new();
    reader.read_to_string(&mut content).await?;
    Ok(content
        .split('\n')
        .map(|line| line.trim_end_matches('\r').to_string())
        .collect())
}
