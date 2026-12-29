//! Exercise 030 - 병렬 작업 수집기 구현
//!
//! 학습 목표
//! Job 목록을 JoinSet으로 병렬 실행하고, 결과를 id 순서로 정렬해 결정적으로 반환한다.
//!
//! 요구사항
//! 1. 각 Job마다 delay_ms만큼 sleep한 뒤 (id, value*2)를 반환하는 태스크를 JoinSet에 spawn하시오.
//! 2. 모든 결과를 수집해 id 오름차순으로 정렬하시오.
//! 3. 정렬된 결과와 경과 가상 시간(ms)을 반환하시오.
//! 4. jobs가 비면 (vec![], 0)을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Job 구조체를 변경하지 마시오.

use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Job {
    pub id: u32,
    pub delay_ms: u64,
    pub value: u64,
}

pub async fn collect_jobs(jobs: Vec<Job>) -> (Vec<(u32, u64)>, u64) {
    todo!()
}
