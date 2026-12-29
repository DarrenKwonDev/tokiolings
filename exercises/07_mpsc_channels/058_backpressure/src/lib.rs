//! Exercise 058 - Backpressure
//!
//! 학습 목표
//! 소비자가 받지 않으면 생산자가 capacity에서 멈춘다는 backpressure를 AtomicUsize로 관찰한다.
//!
//! 요구사항
//! 1. capacity가 0이면 1로 간주하시오.
//! 2. 생산자 태스크가 0..items를 send().await로 보내며 성공할 때마다 sent 카운터를 1 증가시키시오.
//! 3. main은 yield_now().await 한 번 뒤 sent 값을 읽어 consume 전 진행량으로 기록하시오.
//! 4. 그 후 모두 소비하고 생산자 완료를 기다려 (소비 전 sent 수, 최종 소비 수)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - unbounded_channel을 사용하지 마시오.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn backpressure_probe(capacity: usize, items: usize) -> (usize, usize) {
    todo!()
}
