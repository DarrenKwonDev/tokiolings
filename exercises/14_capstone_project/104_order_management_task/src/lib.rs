//! Exercise 104 - Order Management Task
//!
//! 학습 목표
//! 주문 명령 채널을 소유한 OMS 태스크가 신규 주문을 검증하고, OpenOrders/Cancel 명령을 처리하며 ExecutionReport를 발행한다.
//!
//! 요구사항
//! 1. New(Order): price <= 0이면 Rejected(reason="invalid price"), qty == 0이면 Rejected(reason="invalid qty"), 이미 열린 id이면 Rejected(reason="duplicate id")를 보내시오.
//! 2. 유효한 New는 open 맵에 저장하고 Accepted { order_id }를 보내시오.
//! 3. Cancel { id, reply }: open에 있으면 제거하고 reply.send(true), Cancelled { order_id }를 보내시오. 없으면 reply.send(false)만 하시오.
//! 4. OpenOrders { reply }: open 주문을 id 오름차순 Vec으로 reply.send 하시오.
//! 5. commands가 닫히면 Ok(())를 반환하시오. reports 전송 실패는 Err로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 공개 타입을 변경하지 마시오.
//! - open 주문은 BTreeMap으로 id 순서를 유지하시오.

use std::collections::BTreeMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Buy,
    Sell,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Order {
    pub id: u64,
    pub side: Side,
    pub price: i64,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ExecutionReport {
    Accepted { order_id: u64 },
    Rejected { order_id: u64, reason: String },
    Cancelled { order_id: u64 },
}

pub enum OrderCommand {
    New(Order),
    Cancel { id: u64, reply: oneshot::Sender<bool> },
    OpenOrders { reply: oneshot::Sender<Vec<Order>> },
}

pub async fn run_oms(
    mut commands: mpsc::Receiver<OrderCommand>,
    reports: mpsc::Sender<ExecutionReport>,
) -> Result<(), String> {
    let _ = (&mut commands, &reports);
    let _: Option<BTreeMap<u64, Order>> = None;
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
async fn emit(
    reports: &mpsc::Sender<ExecutionReport>,
    report: ExecutionReport,
) -> Result<(), String> {
    reports
        .send(report)
        .await
        .map_err(|_| "report receiver dropped".to_string())
}
