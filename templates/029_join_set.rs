//! Exercise 029 - JoinSet
//!
//! 학습 목표
//! JoinSet에 태스크를 넣고 join_next로 완료되는 대로 결과를 수집한다.
//!
//! 요구사항
//! 1. delays의 각 d마다 d 밀리초 sleep 후 d*10을 반환하는 태스크를 JoinSet에 spawn하시오.
//! 2. join_next로 모든 결과를 수집하시오.
//! 3. 수집한 값들과 경과 가상 시간(ms)을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 완료 순서는 보장되지 않으므로 정렬은 테스트에서 처리한다.

use tokio::task::JoinSet;
use tokio::time::{sleep, Duration, Instant};

pub async fn join_set_delays(delays: Vec<u64>) -> (Vec<u64>, u64) {
    todo!()
}
