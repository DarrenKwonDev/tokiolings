//! Exercise 074 - tokio::select!
//!
//! 학습 목표
//! tokio::select!로 먼저 끝나는 sleep을 고르고, 선택되지 않은 Future가 drop된다는 것을 확인한다.
//!
//! 요구사항
//! 1. a_ms와 b_ms 지연의 sleep을 select!로 동시에 기다리시오.
//! 2. a가 먼저 끝나면 "a", b가 먼저 끝나면 "b"를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 두 sleep을 순차적으로 await하지 마시오.

use tokio::time::{sleep, Duration};

pub async fn first_ready(a_ms: u64, b_ms: u64) -> &'static str {
    todo!()
}
