//! Exercise 090 - TCP Client
//!
//! 학습 목표
//! TcpStream으로 로컬 서버에 접속해 서버가 보낸 데이터를 EOF까지 읽어 문자열로 반환한다.
//!
//! 요구사항
//! 1. addr에 TcpStream::connect로 접속하시오.
//! 2. 서버가 연결을 닫을 때까지 모든 바이트를 읽으시오.
//! 3. UTF-8로 해석한 String을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::TcpStream;

pub async fn fetch_banner(addr: SocketAddr) -> std::io::Result<String> {
    todo!()
}
