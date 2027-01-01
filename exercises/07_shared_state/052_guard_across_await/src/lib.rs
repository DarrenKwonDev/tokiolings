//! Exercise 052 - await를 가로지르는 MutexGuard
//!
//! 학습 목표
//! tokio::sync::Mutex의 guard를 await 너머로 유지하면 다른 태스크가 잠금을 얻지 못한다는 것을 관찰한다.
//!
//! 요구사항
//! 1. mutex.lock().await으로 guard를 얻으시오.
//! 2. guard 안에서 값을 1 증가시키고 gate.notified().await 하시오.
//! 3. 깨어난 뒤 같은 guard로 값을 한 번 더 증가시키고 최종 값을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - gate를 기다리는 동안 guard를 drop하지 마시오.

use std::sync::Arc;
use tokio::sync::{Mutex, Notify};

pub async fn update_across_await(mutex: Arc<Mutex<i32>>, gate: Arc<Notify>) -> i32 {
    todo!()
}
