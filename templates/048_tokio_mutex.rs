//! Exercise 048 - tokio::sync::Mutex
//!
//! 학습 목표
//! tokio::sync::Mutex guard를 await 너머로 유지하며 한 라운드에 두 번 증가시키는 작업을 여러 태스크가 수행하게 한다.
//!
//! 요구사항
//! 1. rounds번 반복하면서 매 라운드 mutex.lock().await으로 guard를 얻으시오.
//! 2. guard 안에서 값을 1 증가시키고 yield_now().await 한 뒤 다시 1 증가시키시오.
//! 3. 마지막 라운드에서 guard가 가진 값을 반환하시오. rounds가 0이면 0을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - std::sync::Mutex를 사용하지 마시오.

use std::sync::Arc;
use tokio::sync::Mutex;

pub async fn tokio_mutex_increment(mutex: Arc<Mutex<u64>>, rounds: usize) -> u64 {
    todo!()
}
