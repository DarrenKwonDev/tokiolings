//! Exercise 074 - CancellationToken
//!
//! 학습 목표
//! CancellationToken으로 취소할 수 있는 주문 처리 워커를 mpsc 큐와 결과 채널로 구현한다.
//!
//! 요구사항
//! 1. run_execution_worker는 jobs에서 주문을 받아 qty * price를 Execution으로 results에 보내시오.
//! 2. token.is_cancelled()가 이미 true이면 작업을 처리하지 않고 바로 반환하시오.
//! 3. jobs가 닫히면(None) 반환하고, 대기 중 token이 취소되면 결과 채널을 닫고 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Order, Execution 정의를 변경하지 마시오.

use tokio::sync::mpsc;
use tokio_util::sync::CancellationToken;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub qty: u64,
    pub price: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Execution {
    pub id: u64,
    pub notional: u64,
}

pub async fn run_execution_worker(
    mut jobs: mpsc::Receiver<Order>,
    results: mpsc::Sender<Execution>,
    token: CancellationToken,
) {
    todo!()
}
