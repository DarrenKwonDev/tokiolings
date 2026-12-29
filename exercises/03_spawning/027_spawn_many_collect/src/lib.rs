//! Exercise 027 - 여러 태스크 생성 및 결과 수집
//!
//! 학습 목표
//! 값마다 태스크를 spawn하고 JoinHandle을 순서대로 수집해 동시 실행 시간을 확인한다.
//!
//! 요구사항
//! 1. values의 각 v마다 v 밀리초 sleep한 뒤 v*v를 반환하는 태스크를 spawn하시오.
//! 2. 모든 결과를 입력 순서대로 Vec<u64>로 모으시오.
//! 3. 경과한 가상 시간(ms)을 함께 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 각 태스크를 spawn한 직후 바로 await하지 마시오.

use tokio::time::{sleep, Duration, Instant};

pub async fn spawn_all(values: Vec<u64>) -> (Vec<u64>, u64) {
    todo!()
}
