//! Exercise 071 - watch
//!
//! 학습 목표
//! watch 채널로 마지막 값 하나만 유지하고, 구독자들이 Sender가 닫힌 뒤 최신 값을 읽게 한다.
//!
//! 요구사항
//! 1. initial 값으로 watch 채널을 만드시오.
//! 2. readers명의 구독자 태스크를 spawn해 changed()가 Err를 반환할 때까지 기다리게 하시오.
//! 3. updates를 순서대로 send하고 Sender를 drop하시오.
//! 4. 각 구독자가 종료 시점에 본 최신 값을 readers개 담은 Vec<i32>로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::watch;

pub async fn watch_latest(
    updates: Vec<i32>,
    initial: i32,
    readers: usize,
) -> Result<Vec<i32>, String> {
    todo!()
}
