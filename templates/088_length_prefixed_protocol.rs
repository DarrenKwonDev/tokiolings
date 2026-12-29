//! Exercise 088 - Length-prefixed Protocol
//!
//! 학습 목표
//! 4바이트 big-endian 길이 + payload 형식의 프레임을 쓰고 읽는 write_frame/read_frame을 구현하고, partial read와 잘린 프레임을 처리한다.
//!
//! 요구사항
//! 1. write_frame은 payload 길이를 u32 big-endian 4바이트로 쓴 뒤 payload를 쓰고 flush하시오.
//! 2. read_frame은 첫 바이트를 read로 읽어 0이면 Ok(None)을 반환하시오.
//! 3. 첫 바이트를 읽었다면 나머지 3바이트 헤더와 payload를 read_exact로 읽어 Ok(Some(payload))를 반환하시오.
//! 4. 헤더나 payload가 중간에 끝나면 io::Error(UnexpectedEof)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 길이 인코딩은 big-endian(u32::to_be_bytes)을 사용하시오.

use std::io;
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};

pub async fn write_frame<W: AsyncWrite + Unpin>(writer: &mut W, payload: &[u8]) -> io::Result<()> {
    let _ = (writer, payload);
    todo!()
}

pub async fn read_frame<R: AsyncRead + Unpin>(reader: &mut R) -> io::Result<Option<Vec<u8>>> {
    let _ = reader;
    todo!()
}
