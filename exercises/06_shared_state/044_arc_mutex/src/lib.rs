//! Exercise 044 - Arc<Mutex<T>>
//!
//! 학습 목표
//! 여러 Tokio 태스크가 Arc<Mutex<Vec<usize>>>를 공유해 각자 자신의 worker 번호를 기록하게 한다.
//!
//! 요구사항
//! 1. workers개의 태스크를 spawn하시오.
//! 2. worker 번호 w인 태스크는 per_worker번 자기 번호 w를 공유 Vec에 push하시오.
//! 3. 모든 태스크가 끝난 뒤 Vec을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 공유 Vec을 태스크마다 복제하지 마시오.

use std::sync::{Arc, Mutex};

pub async fn concurrent_append(workers: usize, per_worker: usize) -> Vec<usize> {
    todo!()
}
