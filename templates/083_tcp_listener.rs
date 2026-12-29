//! Exercise 083 - TCP Listener
//!
//! 학습 목표
//! TcpListener를 127.0.0.1:0에 바인딩하고 실제 할당된 로컬 주소를 반환하며 연결을 수락한다.
//!
//! 요구사항
//! 1. 127.0.0.1:0에 TcpListener를 바인딩하시오.
//! 2. 실제 local_addr을 얻어 (listener, addr)로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 고정 포트를 사용하지 마시오.

use std::net::SocketAddr;
use tokio::net::TcpListener;

pub async fn bind_ephemeral() -> std::io::Result<(TcpListener, SocketAddr)> {
    todo!()
}
