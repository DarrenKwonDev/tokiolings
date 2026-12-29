//! Exercise 087 - Framing과 Partial Read
//!
//! 학습 목표
//! AsyncBufRead에서 newline-delimited 메시지를 읽어 partial read와 여러 줄이 섞인 청크를 정확히 처리한다.
//!
//! 요구사항
//! 1. read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>>를 구현하시오.
//! 2. EOF까지 read_line으로 한 줄씩 읽으시오.
//! 3. 각 줄 끝의 개행 문자(LF)와 바로 앞의 캐리지 리턴(CR)을 제거하시오.
//! 4. 빈 줄은 빈 문자열로 보존하고, EOF의 개행 없는 마지막 줄도 포함하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::io;
use tokio::io::{AsyncBufRead, AsyncBufReadExt};

pub async fn read_lines<R: AsyncBufRead + Unpin>(mut reader: R) -> io::Result<Vec<String>> {
    todo!()
}
