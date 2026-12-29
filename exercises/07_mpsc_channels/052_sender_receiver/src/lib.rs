//! Exercise 052 - Sender와 Receiver
//!
//! 학습 목표
//! mpsc 채널을 만들고 값을 보낸 뒤 받아 반환한다.
//!
//! 요구사항
//! 1. capacity 1인 mpsc 채널을 만드시오.
//! 2. value * 2를 보낸 뒤 Receiver로 받아 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn roundtrip_value(value: i32) -> i32 {
    todo!()
}
