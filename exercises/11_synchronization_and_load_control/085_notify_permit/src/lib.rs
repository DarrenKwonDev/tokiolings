//! Exercise 085 - Notify
//!
//! 학습 목표
//! notify_one이 대기자가 없을 때도 permit을 저장해 이후 notified().await가 즉시 완료된다는 것을 확인한다.
//!
//! 요구사항
//! 1. Notify를 만드시오.
//! 2. waiter를 기다리기 전에 notify_one()을 호출하시오.
//! 3. notified().await가 10ms timeout 안에 완료되면 true, timeout이면 false를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::Notify;
use tokio::time::{timeout, Duration};

pub async fn notify_before_wait() -> bool {
    todo!()
}
