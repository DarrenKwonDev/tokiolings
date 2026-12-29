//! Exercise 085 - Echo Server
//!
//! 학습 목표
//! TcpListener로 max_connections개의 연결을 순서대로 처리하며 받은 바이트를 그대로 되돌려주는 echo 서버를 구현한다.
//!
//! 요구사항
//! 1. max_connections번 listener.accept().await 하시오.
//! 2. 각 연결에서 read한 바이트를 EOF(0)까지 반복해서 그대로 write_all하시오.
//! 3. 모든 연결을 처리한 뒤 Ok(())를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 연결은 순차적으로 처리하시오(이 문제는 spawn을 사용하지 않는다).

use std::io;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn serve_echo(listener: TcpListener, max_connections: usize) -> io::Result<()> {
    todo!()
}
