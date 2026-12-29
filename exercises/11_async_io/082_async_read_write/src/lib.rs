//! Exercise 082 - AsyncRead / AsyncWrite
//!
//! 학습 목표
//! tokio::io::duplex로 양방향 스트림을 만들고 AsyncWriteExt와 AsyncReadExt를 동시에 실행해 데이터를 에코한다.
//!
//! 요구사항
//! 1. duplex(64)로 연결된 두 스트림을 만드시오.
//! 2. 한쪽에 input을 write_all하고 shutdown하시오.
//! 3. 다른 쪽에서 read_to_end로 모두 읽어 Vec<u8>로 반환하시오.
//! 4. 쓰기와 읽기는 동시에 진행되어야 하며 버퍼보다 큰 입력도 처리해야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::io::{AsyncReadExt, AsyncWriteExt};

pub async fn echo_bytes(input: &[u8]) -> Vec<u8> {
    todo!()
}
