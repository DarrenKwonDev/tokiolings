//! Exercise 058 - Sender와 Receiver
//!
//! 학습 목표
//! mpsc 채널과 워커 태스크를 사용해 주문 메시지를 보내고 처리 결과(OrderAck)를 받는다.
//!
//! 요구사항
//! 1. capacity 1인 mpsc 채널을 만들고, Receiver를 소유한 워커 태스크를 tokio::spawn하시오.
//! 2. 주문을 send한 뒤 워커가 recv한 주문의 qty > 0 여부를 accepted로 담은 OrderAck { id, accepted }를 반환하시오.
//! 3. 워커 태스크의 JoinHandle을 await해 OrderAck를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 OrderMsg, OrderAck 정의를 변경하지 마시오.

use tokio::sync::mpsc;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OrderMsg {
    pub id: u64,
    pub symbol: String,
    pub qty: u64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OrderAck {
    pub id: u64,
    pub accepted: bool,
}

pub async fn submit_order(order: OrderMsg) -> OrderAck {
    todo!()
}
