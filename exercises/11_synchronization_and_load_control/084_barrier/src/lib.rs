//! Exercise 084 - Barrier
//!
//! 학습 목표
//! Barrier를 사용해 서로 다른 지연으로 도착하는 워커들이 모두 모인 뒤에만 카운터를 읽게 한다.
//!
//! 요구사항
//! 1. workers가 0이면 빈 Vec을 반환하시오.
//! 2. Barrier::new(workers)를 만드시오.
//! 3. i번째 워커(i=0..workers)는 (i+1)*10ms sleep 후 arrived를 1 증가시키고 barrier.wait().await 한 뒤 arrived 값을 반환하시오.
//! 4. 각 워커의 반환값을 모아 Vec으로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::Barrier;
use tokio::time::{sleep, Duration};

pub async fn synchronized_arrivals(workers: usize) -> Vec<usize> {
    todo!()
}
