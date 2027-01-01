//! Exercise 086 - Bounded Worker Pool
//!
//! 학습 목표
//! bounded job queue와 고정 worker pool을 구성해 모든 작업을 입력 순서대로 처리한다.
//!
//! 요구사항
//! 1. workers가 0이면 1로, capacity가 0이면 1로 간주하시오.
//! 2. capacity인 job 채널과 결과 채널을 만드시오.
//! 3. workers개의 워커 태스크가 job을 받아 v*3을 계산해 결과 채널로 (index, 결과)를 보내게 하시오.
//! 4. main은 jobs를 index와 함께 모두 전송한 뒤 Sender를 drop하고, 모든 워커가 끝날 때까지 기다리시오.
//! 5. 결과를 index 순서로 정렬해 값만 Vec<u64>로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - job 채널은 capacity로 제한된 mpsc::channel을 사용하시오.

use std::sync::Arc;
use tokio::sync::mpsc;

pub async fn run_pool(jobs: Vec<u64>, workers: usize, capacity: usize) -> Vec<u64> {
    todo!()
}
