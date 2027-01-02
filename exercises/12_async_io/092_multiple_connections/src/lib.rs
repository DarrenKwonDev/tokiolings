//! Exercise 092 - Multiple Connections
//!
//! 학습 목표
//! 연결마다 태스크를 spawn해 한 연결이 열려 있어도 다른 클라이언트의 요청을 동시에 처리하는 echo 서버를 구현한다.
//!
//! 요구사항
//! 1. max_connections번 연결을 accept하면서 각 연결을 tokio::spawn으로 처리하시오.
//! 2. 각 연결 태스크는 EOF까지 받은 바이트를 그대로 되돌려주시오.
//! 3. 모든 연결 태스크가 끝날 때까지 기다린 뒤 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 한 연결의 처리 루프가 accept 루프를 막지 않아야 하시오.

use tokio::net::{TcpListener, TcpStream};
use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpListener;

pub async fn serve_echo_concurrent(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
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
