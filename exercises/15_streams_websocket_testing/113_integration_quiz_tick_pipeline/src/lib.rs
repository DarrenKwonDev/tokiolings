//! Exercise 113 - Integration Quiz: 시세 수집 루프
//!
//! 학습 목표
//! 시세 채널에서 tick을 모으되 max_gap 동안 끊기면 stale, 채널이 닫히면 closed, max_ticks개를 채우면 full로 종료해 (수집한 tick, 종료 사유)를 반환한다.
//!
//! 요구사항
//! 1. max_ticks == 0이면 기다리지 않고 (Vec::new(), "full")을 반환하시오.
//! 2. tick을 받을 때마다 Vec에 순서대로 push하시오.
//! 3. max_ticks개를 모으면 즉시 (ticks, "full")을 반환하시오.
//! 4. max_ticks개를 모으기 전에 채널이 닫히면 (ticks, "closed"), max_gap 동안 tick이 없으면 (ticks, "stale")을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 종료 사유 문자열은 정확히 "full", "closed", "stale" 중 하나여야 한다.

use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    let _ = (rx, max_gap, max_ticks);
    todo!()
}
