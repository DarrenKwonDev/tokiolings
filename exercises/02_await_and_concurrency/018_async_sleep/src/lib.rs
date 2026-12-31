//! Exercise 018 - 비동기 sleep
//!
//! 학습 목표
//! tokio::time::sleep을 await하고, 가상 시간이 실제로 흐르는 것을 관찰한다.
//!
//! 요구사항
//! 1. ms 밀리초 동안 tokio::time::sleep을 await하시오.
//! 2. 잠들고 나서 value를 그대로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - std::thread::sleep을 사용하지 마시오.

use tokio::time::{sleep, Duration};

pub async fn wait_and_return(ms: u64, value: i32) -> i32 {
    sleep(Duration::from_millis(ms)).await;
    value
}
